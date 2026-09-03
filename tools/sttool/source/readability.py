"""Exact source readability rules, extracted without policy changes."""
from __future__ import annotations
import re
from pathlib import Path

from .common import *


class ReadabilityPasses:
    @staticmethod
    def _readability_metrics(body: str) -> dict[str, int]:
        """Count source spellings whose growth is always a readability loss."""
        # Preserve every non-code span as whitespace.  Removing comments and
        # literals by concatenation can manufacture tokens across an exporter
        # marker boundary, e.g. the tail of one expression plus the beginning
        # of the call after ``ST_CALLSITE``.  A readability gate must inspect
        # spellings which actually exist in the generated source.
        code = code_mask(body)
        metrics = {
            "exact_indirect_callee": len(re.findall(
                r"\bst::exact_indirect_callee\s*<", code
            )),
            "raw_code_indirect_call": len(re.findall(
                r"\(\s*\*{1,2}\s*\(\s*code\s*\*+", code
            )),
            "raw_duplicated_vtable_call": len(
                RAW_DUPLICATED_VTABLE_CALL_RE.findall(code)
            ),
            "generic_pointer_tower": len(re.findall(
                r"\b(?:undefined(?:1|2|3|4|5|6|8)?|void|code)\s*\*{3,}"
                r"\s*[A-Za-z_][A-Za-z0-9_]*", code
            )),
            # Count declarations by token boundary rather than rendered line.
            # Ghidra is free to wrap a long parameter list before any one
            # parameter; a line-anchored expression made that harmless layout
            # change look like a newly introduced generic type.
            "generic_undefined_declaration": len(re.findall(
                r"\bundefined(?:1|2|3|4|5|6|8)?\s+\*{0,2}\s*"
                r"[A-Za-z_][A-Za-z0-9_]*\s*(?=[;=,\[\)])", code
            )),
            "unaff_or_extraout": len(set(re.findall(
                r"\b(?:unaff|extraout)_[A-Za-z0-9_]+\b", code
            ))),
            "undefined_static_cast": len(re.findall(
                r"\bstatic_cast\s*<\s*undefined", code
            )),
            "presentation_failure": len(re.findall(
                r"ST_PSEUDO\[[^]\r\n]*failure[^]\r\n]*\]", body
            )),
            "stale_address_member_call": len(
                STALE_ADDRESS_MEMBER_CALL_RE.findall(code)
            ),
            "dangling_qualified_address_prefix": len(
                QUALIFIED_ADDRESS_SYMBOL_RE.findall(code)
            ),
            "machine_word_nullptr": len(re.findall(
                r"\b(?:undefined4|int|uint|dword|long|ulong)\s+"
                r"[A-Za-z_][A-Za-z0-9_]*[^;\n]*(?:==|!=|=)\s*nullptr",
                code,
            )),
            "pointer_boundary_cast": len(re.findall(
                r"\bst::pointer_boundary_cast\s*<", code
            )) + len(re.findall(
                r"\bst::exact_call_result_callee\s*<", code
            )) + len(re.findall(
                r"\(\s*[A-Za-z_][A-Za-z0-9_:<> ]*\s*\*+\s*\)\s*"
                r"(?:st::fn_[0-9A-F]{8}|(?:[A-Za-z_][A-Za-z0-9_]*::)*"
                r"[A-Za-z_][A-Za-z0-9_]*)\s*\(",
                code,
            )),
            "raw_machine_field_projection": len(re.findall(
                r"\bSTField\s*<", code
            )),
            "raw_pointer_field_projection": len(re.findall(
                r"\*\s*\(\s*[A-Za-z_][A-Za-z0-9_:<> ]*\s*\*{1,}\s*\)"
                r"\s*&?\s*(?:\([^\n;]+\)\s*)?[A-Za-z_][A-Za-z0-9_]*"
                r"(?:(?:->|\.)field_(?:0x)?[0-9A-Fa-f]+)?",
                code,
            )),
            "opaque_decompiler_storage": len(
                OPAQUE_DECOMPILER_STORAGE_RE.findall(code)
            ),
        }
        return {kind: count for kind, count in metrics.items() if count}


    @classmethod
    def _readability_from_source_tree(
        cls, root: Path
    ) -> dict[str, dict[str, int]]:
        result: dict[str, dict[str, int]] = {}
        source = root / "source"
        if not source.is_dir():
            return result
        marker = re.compile(r"(?m)^// (?P<address>[0-9A-F]{8})\s+[^\n]*\n")
        for path in sorted(source.rglob("*.cpp")):
            text = path.read_text(encoding="utf-8")
            matches = list(marker.finditer(text))
            for index, match in enumerate(matches):
                end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
                result[match.group("address")] = cls._readability_metrics(
                    text[match.end():end]
                )
        return result


    def _previous_source_readability_by_address(
        self,
    ) -> dict[str, dict[str, int]]:
        report = self.output / "audit" / "readability.json"
        if report.is_file():
            value = read_json(report)
            if (value.get("schema") == "st-source-readability" and
                    int(value.get("schema_version", 0)) == 3 and
                    set(value.get("metric_kinds") or ()) ==
                    READABILITY_METRIC_KINDS and
                    isinstance(value.get("by_address"), dict)):
                return {
                    str(address).upper(): {
                        str(kind): int(count)
                        for kind, count in metrics.items()
                        if int(count) > 0
                    }
                    for address, metrics in value["by_address"].items()
                    if isinstance(metrics, dict)
                }
        # First run, and the first run after adding any new metric, still has a
        # real previous tree.  Scan it under the current policy rather than
        # granting one unprotected baseline generation or treating a formerly
        # untracked metric as historical zero.
        return self._readability_from_source_tree(self.output)


    def _require_nonincreasing_source_readability(self) -> None:
        previous_generic = sum(
            int(metrics.get("generic_undefined_declaration", 0))
            for metrics in self.previous_readability_by_address.values()
        )
        current_generic = sum(
            int(metrics.get("generic_undefined_declaration", 0))
            for metrics in self.readability_by_address.values()
        )
        callable_cast_demand: dict[str, int] = {}
        for address, current in self.readability_by_address.items():
            previous = self.previous_readability_by_address.get(address)
            if previous is None:
                continue
            increase = max(
                0,
                int(current.get("pointer_boundary_cast", 0)) -
                int(previous.get("pointer_boundary_cast", 0)),
            )
            if increase and increase <= self.neutral_callable_boundary_casts[address]:
                callable_cast_demand[address] = increase
        # A callee-side generic pointer which is machine-proven callable can be
        # rendered as neutral ``code *``.  That necessarily moves one explicit
        # boundary into callers which still transport the value as generic data.
        # Accept the trade only as one closed corpus-wide exchange: every new
        # cast must be an exact direct-call argument into such a parameter, and
        # the aggregate cast increase may not exceed the aggregate reduction in
        # generic declarations.  Unrelated casts cannot spend this budget.
        callable_cast_budget = max(0, previous_generic - current_generic)
        callable_cast_exchange_valid = (
            sum(callable_cast_demand.values()) <= callable_cast_budget
        )
        regressions: list[str] = []
        for address, current in sorted(self.readability_by_address.items()):
            previous = self.previous_readability_by_address.get(address)
            if previous is None:
                continue
            for kind in sorted(set(previous) | set(current)):
                before = int(previous.get(kind, 0))
                after = int(current.get(kind, 0))
                # STField is an exact compile-time projection used while a
                # scalar/pointer lifetime is still unresolved.  Its presence is
                # useful debt accounting, but it can legitimately increase when
                # an unbuildable raw dereference becomes expressible.  Use its
                # reduction as a local budget for a new explicit pointer
                # boundary, without treating the projection itself as a hard
                # readability regression.
                if kind == "raw_machine_field_projection":
                    continue
                if kind == "raw_pointer_field_projection":
                    continue
                allowed_after = before
                if kind == "pointer_boundary_cast":
                    # One explicit boundary cast may replace one invalid stale
                    # member call in the same function.  This makes the exact
                    # __thiscall receiver visible without allowing unrelated
                    # casts or cross-function compensation.
                    allowed_after += max(
                        0,
                        int(previous.get("stale_address_member_call", 0)) -
                        int(current.get("stale_address_member_call", 0)),
                    )
                    allowed_after += max(
                        0,
                        int(previous.get("raw_duplicated_vtable_call", 0)) -
                        int(current.get("raw_duplicated_vtable_call", 0)),
                    )
                    allowed_after += max(
                        0,
                        int(previous.get("raw_machine_field_projection", 0)) -
                        int(current.get("raw_machine_field_projection", 0)),
                    )
                    allowed_after += max(
                        0,
                        int(previous.get("raw_pointer_field_projection", 0)) -
                        int(current.get("raw_pointer_field_projection", 0)),
                    )
                    allowed_after += self.exact_call_result_boundary_casts.get(
                        address, 0
                    )
                    allowed_after += self.exact_address_storage_boundary_casts.get(
                        address, 0
                    )
                    allowed_after += self.exact_existing_pointer_view_casts.get(
                        address, 0
                    )
                    allowed_after += self.promoted_slot_boundary_casts.get(
                        address, 0
                    )
                    if callable_cast_exchange_valid:
                        allowed_after += callable_cast_demand.get(address, 0)
                if after > allowed_after:
                    regressions.append(
                        f"{address}:{kind} {before}->{after}"
                    )
        if regressions:
            sample = ", ".join(regressions[:20])
            remainder = len(regressions) - min(len(regressions), 20)
            if remainder:
                sample += f", ... (+{remainder})"
            raise GenerationError(
                "source readability regression; existing functions use a "
                f"per-address nonincreasing policy: {sample}"
            )


    @staticmethod
    def _reject_degraded_duplicated_receiver_calls(
        address: str, body: str
    ) -> None:
        """Never replace an exact member call with duplicated-receiver ABI noise."""
        match = DEGRADED_DUPLICATED_RECEIVER_CALL_RE.search(code_only(body))
        if match is None:
            return
        raise GenerationError(
            f"{address}: exact indirect declaration degraded an unadjusted "
            f"duplicated receiver {match.group('receiver')!r}; generate a "
            "non-virtual member wrapper instead"
        )


    @staticmethod
    def _reject_broken_piece_template_splice(address: str, body: str) -> None:
        """Reject a comparison rewrite accidentally inserted into template syntax."""
        if BROKEN_PIECE_TEMPLATE_SPLICE_RE.search(code_only(body)) is None:
            return
        raise GenerationError(
            f"{address}: storage-boundary rewrite split an STPiece template "
            "from its argument"
        )

