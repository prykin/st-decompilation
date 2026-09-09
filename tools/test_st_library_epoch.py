from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

import st_library_epoch as epoch
import st_library_epoch_guard as guard
import st_link_surface as link
from sttool.producers import dependency_files
from sttool.snapshot import file_digest


class EpochTests(unittest.TestCase):
    def test_corresponding_word_view_retains_exact_diagnostic_and_source_context(self):
        address, anchor = "00002000", "00002010"
        body = "Ns::consume(&owner->cell);"
        replacement = "STLibraryWordAlias<int>(&owner->cell)"
        proof = dict(address=address, anchor=anchor, id="alias", line=1, kind="word_alias_argument",
                     status="apply", width=4, original="&owner->cell", replacement=replacement,
                     reason="from=/undefined4 to=/int;")
        diagnostic = dict(address=address, severity="error", kind="call_argument_type", line="1",
            message="cannot initialize a parameter of type 'int *' with an rvalue of type 'undefined4 *' (aka 'unsigned int *')")
        tokens = {(address, 1): [dict(kind="ClangFuncNameToken", opcode="CALL", text="consume", anchor=anchor)]}
        machine = {(address, anchor): dict(mnemonic="CALL", instruction="CALL 0x00003000", targets="00003000")}
        source = body.replace("Ns::consume", "st::fn_00003000").replace("&owner->cell", replacement)
        def compare(ps=None, cpp=None, calls=None, ts=None, prior=None, current=None):
            return epoch.compare_compiler_control(prior if prior is not None else [diagnostic], current or [],
                ps if ps is not None else [proof], ts if ts is not None else tokens, tokens,
                {address: body}, {address: body}, {address: source if cpp is None else cpp}, machine if calls is None else calls)
        self.assertEqual(compare()[0]["kind"], "word_alias_argument")
        for kwargs in (dict(ps=[]), dict(ps=[proof, proof]), dict(ts={}), dict(calls={}), dict(cpp=source+source),
                       dict(cpp=source.replace("00003000", "00003001")), dict(cpp=source.replace("cell", "other")),
                       dict(cpp=source.replace("STLibraryWordAlias<int>", "reinterpret_cast<int *>")),
                       dict(prior=[diagnostic, diagnostic]), dict(ps=[dict(proof, width=2)]),
                       dict(ps=[dict(proof, status="review")]), dict(ps=[dict(proof, reason="from=/float to=/int;")]),
                       dict(prior=[dict(diagnostic, message=diagnostic["message"].replace("int *'", "int **'"))]),
                       dict(current=[dict(diagnostic, message="new unrelated error")])):
            with self.subTest(kwargs=kwargs), self.assertRaises(link.InventoryError):
                compare(**kwargs)

    def test_corresponding_word_assignment_cannot_hide_an_unrelated_local_error(self):
        address, anchor = "00002000", "00002010"
        body = "local = &owner->cell;"
        replacement = "STLibraryWordAlias<int>(&owner->cell)"
        proof = dict(address=address, anchor=anchor, id="alias", line=1, kind="word_alias_assignment",
                     status="apply", width=4, original="&owner->cell", replacement=replacement,
                     reason="from=/undefined4 to=/int;")
        diagnostic = dict(address=address, severity="error", kind="assignment_type", line="1",
            message="assigning to 'int *' from 'undefined4 *' (aka 'unsigned int *') converts between pointers to integer types with different sign")
        tokens = {(address, 1): [dict(opcode="PTRSUB", anchor=anchor)]}
        machine = {(address, anchor): dict(mnemonic="LEA")}
        source = body.replace("&owner->cell", replacement)
        def compare(cpp, ms=machine):
            return epoch.compare_compiler_control([diagnostic], [], [proof], tokens, tokens,
                {address: body}, {address: body}, {address: cpp}, ms)
        self.assertEqual(compare(source)[0]["kind"], "word_alias_assignment")
        for cpp, ms in ((source.replace("local =", "other ="), machine), (source, {}), (source, {(address, anchor): dict(mnemonic="MOV")})):
            with self.assertRaises(link.InventoryError):
                compare(cpp, ms)

    def test_stack_word_argument_transition_keeps_exact_call_and_frozen_error(self):
        address, anchor = "00002000", "00002010"
        body = "undefined4 buffer[4];\nresult = Ns::consume(buffer);"
        replacement = "STLibraryStackAddressWord<undefined4>(buffer)"
        proof = dict(address=address, anchor=anchor, id="argument", line=2, kind="stack_address_word_argument",
                     status="apply", width=4, storage="buffer", original="buffer", replacement=replacement)
        span = dict(address=address, kind="stack_span_declaration", status="apply", storage="buffer", original="undefined4 buffer[4];")
        diagnostic = dict(address=address, severity="error", kind="call_argument_type", line="2",
            message="cannot initialize a parameter of type 'undefined4' (aka 'unsigned int') with an lvalue of type 'undefined4[4]' (aka 'unsigned int[4]')")
        token = dict(kind="ClangFuncNameToken", opcode="CALL", text="consume", anchor=anchor)
        tokens = {(address, 2): [token]}
        machine = {(address, anchor): dict(mnemonic="CALL", flow="UNCONDITIONAL_CALL", instruction="CALL 0x00003000", targets="00003000")}
        source = body.replace("buffer[4]", "buffer[8]").replace("Ns::consume", "st::fn_00003000").replace("(buffer)", "(" + replacement + ")")
        def compare(ps=None, cpp=None, calls=None, ts=None, prior=None, current=None):
            return epoch.compare_compiler_control(prior if prior is not None else [diagnostic], current or [],
                ps if ps is not None else [proof, span], ts if ts is not None else tokens, tokens,
                {address: body}, {address: body}, {address: source if cpp is None else cpp}, machine if calls is None else calls)
        self.assertEqual(compare()[0]["kind"], "stack_address_word_argument")
        for kwargs in (dict(ps=[]), dict(ps=[proof]), dict(ps=[proof, proof, span]), dict(ts={}), dict(calls={}), dict(cpp=source+source),
                       dict(cpp=source.replace("00003000", "00003001")), dict(cpp=source.replace("buffer", "other")),
                       dict(prior=[diagnostic, diagnostic]), dict(ps=[dict(proof, width=2)]),
                       dict(ps=[dict(proof, status="review"), span]),
                       dict(prior=[dict(diagnostic, message=diagnostic["message"].replace("[4]", "[5]"))]),
                       dict(current=[dict(diagnostic, message="new unrelated error")])):
            with self.subTest(kwargs=kwargs), self.assertRaises(link.InventoryError):
                compare(**kwargs)

    def test_terminal_output_transition_keeps_exact_target_error_and_helper(self):
        address, anchor = "00003000", "00003010"
        original = "Ns::lookup(&value)"
        replacement = "STLibraryWordOutput<undefined4>(&value, [&](undefined4 *word) { return Ns::lookup(word); })"
        source = replacement.replace("Ns::lookup", "st::fn_00004000")
        proof = dict(address=address, anchor=anchor, id="output", line=1, kind="terminal_word_output",
                     status="apply", width=4, storage="value", original=original, replacement=replacement)
        diagnostic = dict(address=address, severity="error", kind="call_argument_type", line="1",
            message="cannot initialize a parameter of type 'undefined4 *' (aka 'unsigned int *') with an rvalue of type 'undefined4 **' (aka 'unsigned int **')")
        token = dict(kind="ClangFuncNameToken", opcode="CALL", text="lookup", anchor=anchor)
        tokens = {(address, 1): [token]}
        bodies = {address: "result = " + original + ";"}
        machine = {(address, anchor): dict(mnemonic="CALL", flow="UNCONDITIONAL_CALL", instruction="CALL 0x00004000", targets="00004000")}
        def compare(prior=None, current=None, ps=None, cpp=None, calls=None, old_tokens=None):
            return epoch.compare_compiler_control(prior if prior is not None else [diagnostic], current or [],
                ps if ps is not None else [proof], old_tokens if old_tokens is not None else tokens, tokens,
                bodies, bodies, {address: source if cpp is None else cpp}, machine if calls is None else calls)
        self.assertEqual(compare()[0]["kind"], "terminal_word_output")
        for kwargs in (dict(ps=[]), dict(ps=[proof,proof]), dict(cpp=source+source), dict(cpp=source.replace("00004000","00005000")),
                       dict(calls={}), dict(cpp=source.replace("&value", "&other")), dict(ps=[dict(proof,width=2)]),
                       dict(old_tokens={}), dict(prior=[diagnostic,diagnostic]),
                       dict(prior=[dict(diagnostic,message="unrelated removed error")]),
                       dict(current=[dict(diagnostic,message="new error")])):
            with self.subTest(kwargs=kwargs), self.assertRaises(link.InventoryError):
                compare(**kwargs)

    def test_resolved_store_requires_exact_historical_error_and_replayed_projection(self):
        address, anchor = '00001000', '00001020'
        body = '  object->field_0010 = value;'
        replacement = '  STLibraryStoreWord<0x10>(*object,value);'
        proof = dict(address=address, anchor=anchor, id='exact', line=1, kind='pointer_word_store',
                     status='apply', width=4, offset=16, original=body, replacement=replacement)
        old = dict(address=address, severity='error', kind='assignment_type', line='1',
                   message="incompatible pointer to integer conversion assigning to 'undefined4' (aka 'unsigned int') from 'Record *'")
        tokens = {(address, 1): [dict(text='=', opcode='STORE', anchor=anchor)]}
        bodies, projected = {address: body}, {address: replacement}
        def compare(prior=[old], current=[], proofs=[proof], before=tokens, after=tokens, source=projected):
            return epoch.compare_compiler_control(prior, current, proofs, before, after, bodies, bodies, source)
        result = compare()
        self.assertEqual(result[0]['status'], 'resolved_in_projection_only')
        self.assertEqual(result[0]['anchor'], anchor)
        self.assertEqual(old['message'], result[0]['before_message'])
        for kwargs in (
            dict(proofs=[]), dict(proofs=[proof, proof]), dict(source={}),
            dict(source={address: replacement + '\n' + replacement}),
            dict(source={address: replacement.replace('0x10', '0x14')}),
            dict(proofs=[dict(proof, width=2)]), dict(proofs=[dict(proof, line=2)]),
            dict(proofs=[dict(proof, status='review')]),
            dict(before={(address, 1): [dict(text='=', opcode='STORE', anchor='00001021')]}),
            dict(prior=[dict(old, message='unrelated compiler error')]),
            dict(prior=[old, old]),
            dict(current=[dict(old, message='new compiler error')]),
        ):
            with self.subTest(kwargs=kwargs), self.assertRaises(link.InventoryError):
                compare(**kwargs)

    def test_same_message_at_surviving_store_is_not_a_resolved_store(self):
        address = '00001000'
        body = '  p->field = value;'
        old = dict(address=address, severity='error', kind='assignment_type', line='1',
                   message="incompatible pointer to integer conversion assigning to 'undefined4' (aka 'unsigned int') from 'Record *'")
        proof = dict(address=address, anchor='00001010', id='x', line=1, kind='pointer_word_store',
                     status='apply', width=4, offset=0, original=body,
                     replacement='  STLibraryStoreWord<0x0>(*p,value);')
        tokens = {(address, 1): [dict(text='=', opcode='STORE', anchor='00001010')]}
        with self.assertRaises(link.InventoryError):
            epoch.compare_compiler_control([old, dict(old, line='2')], [old], [proof], tokens, tokens,
                {address: body}, {address: body}, {address: proof['replacement']})

    def test_historical_views_allow_new_unapplied_discovery_not_changed_old_proof(self):
        old = dict(edits=[dict(id="one", anchor="00001000", status="apply", replacement="exact")], declarations={})
        now = dict(edits=[*old["edits"], dict(id="two", anchor="00002000", status="apply", replacement="new")], declarations={})
        self.assertEqual(epoch.replay_historical_adapters(old, now), old)
        self.assertEqual(len(old["edits"]), 1)
        for bad in (dict(now, edits=now["edits"] * 2), dict(now, declarations={"new": {}}),
                    dict(now, edits=now["edits"][1:]),
                    dict(now, edits=[dict(old["edits"][0], replacement="other"), now["edits"][1]])):
            with self.assertRaises(link.InventoryError):
                epoch.replay_historical_adapters(old, bad)

    def test_historical_view_must_equal_sealed_trial_not_merely_same_program_label(self):
        with tempfile.TemporaryDirectory() as tmp:
            sealed, current = Path(tmp) / 'sealed', Path(tmp) / 'current'
            row = dict(address='00001000', name='f', listing_signature='int f()', signature_source='ANALYSIS')
            facts = [dict(function='00001000', anchor='00001001', value='exact'),
                     dict(function='00001000', anchor='00001002', value='also exact')]
            for root in (sealed, current):
                (root / 'functions/00001000').mkdir(parents=True)
                (root / 'functions/00001000/decomp.c').write_text('int f() { return 1; }')
                for name in ('tokens.tsv', 'high_ops.tsv', 'blocks.tsv', 'breakpoints.tsv', 'image_spans.tsv'):
                    link.write_tsv(root / name, list(facts[0]), facts if root == sealed else list(reversed(facts)))
                f = row if root == sealed else dict(row, family='LIBRARY_TEST', trust='reference_only')
                link.write_tsv(root / 'functions.tsv', list(f), [f])
            families = {'00001000': 'LIBRARY_TEST'}
            epoch.same_candidate_view_machine(sealed, current, families)
            with self.assertRaises(link.InventoryError):
                epoch.same_candidate_view_machine(sealed, current, {'00001000': 'LIBRARY_OTHER'})
            path = current / 'functions/00001000/decomp.c'
            path.write_text('int f() { return 2; }')
            with self.assertRaises(link.InventoryError):
                epoch.same_candidate_view_machine(sealed, current, families)
            path.write_text('int f() { return 1; }')
            link.write_tsv(current / 'tokens.tsv', list(facts[0]), facts + [facts[0]])
            with self.assertRaises(link.InventoryError):
                epoch.same_candidate_view_machine(sealed, current, families)

    def test_compiler_control_extent_requires_exact_proof_and_keeps_all_debt(self):
        from test_st_library_diagnostic_views import CarrierDiagnosticTests
        old, new, proofs, tokens, bodies = CarrierDiagnosticTests().fixture()
        result = epoch.compare_compiler_control([old], [new], proofs, tokens, tokens, bodies, bodies)
        self.assertEqual(len(result), 1)
        self.assertEqual(result[0]['before_count'], 4)
        self.assertEqual(result[0]['after_count'], 8)
        for prior, current, evidence in (([old], [new], []), ([old], [], proofs),
                                         ([old], [new, new], proofs),
                                         ([old], [dict(new, message='new unrelated error')], proofs)):
            with self.assertRaises(link.InventoryError):
                epoch.compare_compiler_control(prior, current, evidence, tokens, tokens, bodies, bodies)

    def test_replay_changes_only_exact_accepted_return_in_memory(self):
        before = dict(function="00001000", name="f", prototype="void f(int x)", signature_source="ANALYSIS",
                      return_type="/void", return_source="ANALYSIS", return_storage="<VOID>")
        after = dict(before, prototype="uint f(int x)", return_type="/uint", return_storage="EAX:4")
        f = dict(address="00001000", name="f", prototype=after["prototype"], signature_source="ANALYSIS", other="keep")
        ret = dict(function="00001000", kind="return", type="/uint", source="ANALYSIS", storage="EAX:4")
        local = dict(function="00001000", kind="local", type="/int")
        proposal = dict(function="00001000", expected_name="f", expected_prototype=before["prototype"],
                        expected_source="ANALYSIS", expected_return_type="/void", expected_return_source="ANALYSIS",
                        expected_return_storage="<VOID>")
        functions, slots = epoch.predecessor_declarations([f], [ret, local], [before], [after], [proposal])
        self.assertEqual(functions[0]["prototype"], before["prototype"])
        self.assertEqual(slots[0]["type"], "/void")
        self.assertEqual(slots[1], local)
        self.assertEqual(f["prototype"], after["prototype"])
        self.assertEqual(ret["type"], "/uint")
        for changed in (dict(ret, storage="AX:2"), dict(ret, type="/float")):
            with self.assertRaises(link.InventoryError):
                epoch.predecessor_declarations([f], [changed, local], [before], [after], [proposal])
        with self.assertRaises(link.InventoryError):
            epoch.predecessor_declarations([dict(f, prototype="uint f(float x)")], [ret, local], [before], [after], [proposal])

    def test_signature_control_never_changes_debt_or_unrelated_fields(self):
        with tempfile.TemporaryDirectory() as tmp:
            repo = Path(tmp)
            scope = repo / "recovery/ST.exe/libraries/OURLIB/TEST"
            old = dict(listing_signature="void f()", decompiler_signature="void f()", signature_source="ANALYSIS")
            new = dict(old, listing_signature="uint f()", decompiler_signature="uint f()")
            data = dict(frozen_controls={"source_views": {}}, returns=[dict(function="00001000")],
                        signature_transitions={"00001000": dict(before=old, after=new)})
            member = dict(address="00001000", errors="19", warnings="64", **old)
            with patch.object(guard, "validated_epoch", return_value=data), \
                    patch.object(guard, "check_files"), \
                    patch.object(guard, "read_tsv", return_value=[dict(address="00001000", **new)]):
                result = epoch.signature_control(scope, "source_views", [member], repo)
                self.assertEqual(result[0], dict(member, **new))
                self.assertEqual(member["listing_signature"], old["listing_signature"])
                data["signature_transitions"]["00001000"]["after"] = dict(new, errors="0")
                with self.assertRaises(link.InventoryError):
                    epoch.signature_control(scope, "source_views", [member], repo)

    def test_source_writer_does_not_depend_on_trial_orchestration(self):
        repo = Path(__file__).resolve().parents[1]
        files, _ = dependency_files(repo / "tools/st_source_tree.py")
        names = {p.name for p in files}
        self.assertIn("st_library_epoch_guard.py", names)
        self.assertIn("st_library_epoch_chain.py", names)
        self.assertTrue({"st_library_epoch.py", "st_library_return_trial.py", "st_library_boundary.py"}.isdisjoint(names))
        guards, _ = dependency_files(repo / "tools/st_library_epoch_guard.py")
        self.assertTrue({"st_source_tree.py", "st_library_views.py", "st_library_reference.py", "st_library_epoch.py",
                         "st_library_word_stores.py", "st_library_scope.py"}.isdisjoint({p.name for p in guards}))

    def test_retention_uses_complete_frozen_payload_not_intermediate_metadata(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            baseline, raw = root / "baseline", root / "raw"
            baseline.mkdir()
            raw.mkdir()
            (baseline / "members.tsv").write_text("original signatures and all debt counts\n")
            hashes = {"members.tsv": file_digest(baseline / "members.tsv")}
            data = dict(candidate_program="candidate", frozen_controls={"source_views": hashes})
            link.write_json(raw / "reference_manifest.json", dict(binding=dict(program_semantic_sha256="candidate")))
            with patch.object(guard, "validated_epoch", return_value=data):
                self.assertTrue(guard.retain_frozen_baseline(root, root, "source_views", "old-producer-report",
                                                          baseline, raw, "previous-capsule-metadata"))
                link.write_json(raw / "reference_manifest.json", dict(binding=dict(program_semantic_sha256="different")))
                with self.assertRaises(link.InventoryError):
                    guard.retain_frozen_baseline(root, root, "source_views", "old", baseline, raw)
                link.write_json(raw / "reference_manifest.json", dict(binding=dict(program_semantic_sha256="candidate")))
                (baseline / "members.tsv").write_text("reduced debt counts\n")
                with self.assertRaises(link.InventoryError):
                    guard.retain_frozen_baseline(root, root, "source_views", "old", baseline, raw)

    def test_application_must_match_every_trial_artifact(self):
        with tempfile.TemporaryDirectory() as tmp:
            before, after = Path(tmp) / "trial", Path(tmp) / "applied"
            for root in (before, after):
                (root / "before").mkdir(parents=True)
                (root / "before/abi.tsv").write_text("unchanged ABI evidence\n")
            values = dict(schema="st-library-return-trial-v1", rollback_verified="true", persistent_application="false",
                datatype_definitions_unchanged="true", candidate_semantic_sha256="candidate",
                **{"before/abi.tsv": file_digest(before / "before/abi.tsv")})
            def publish(root, rows):
                link.write_tsv(root / "manifest.tsv", ["key", "value"],
                               [dict(key=k, value=v) for k, v in sorted(rows.items())])
            publish(before, values)
            publish(after, dict(values, rollback_verified="false", persistent_application="true"))
            self.assertEqual(epoch.application_matches(before, after), "candidate")
            (after / "before/abi.tsv").write_text("other ABI evidence\n")
            with self.assertRaises(link.InventoryError):
                epoch.application_matches(before, after)

    def summary(self, errors=0, warnings=1):
        return dict(configuration={"warnings_included": True, "error_limit": 0}, compiler="same",
                    statistics=dict(translation_units=2, errors=errors, warnings=warnings))

    def issue(self, address="00001000", message="existing warning", severity="warning"):
        return dict(address=address, translation_unit="unit.cpp", severity=severity,
                    kind="other", message=message, option="[-Wexample]")

    def test_existing_warnings_remain_visible_but_no_growth_is_permitted(self):
        epoch.compile_nonincrease(self.summary(), self.summary(), [self.issue()], [self.issue()])
        epoch.compile_nonincrease(self.summary(), self.summary(warnings=0), [self.issue()], [])
        with self.assertRaises(link.InventoryError):
            epoch.compile_nonincrease(self.summary(), self.summary(), [self.issue()],
                                      [self.issue(address="00002000")])
        with self.assertRaises(link.InventoryError):
            epoch.compile_nonincrease(self.summary(), self.summary(), [self.issue()],
                                      [self.issue(message="different warning")])

    def test_diagnostic_totals_and_warning_configuration_are_checked(self):
        with self.assertRaises(link.InventoryError):
            epoch.compile_nonincrease(self.summary(), self.summary(warnings=0), [self.issue()], [self.issue()])
        changed = self.summary()
        changed["configuration"]["warnings_included"] = False
        with self.assertRaises(link.InventoryError):
            epoch.compile_nonincrease(self.summary(), changed, [self.issue()], [self.issue()])

    def test_no_capsule_means_no_baseline_permission(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp)
            self.assertFalse(epoch.retain_frozen_baseline(p, p, "source_views", "old", p, p))
            rows = [dict(address="00001000", errors="4")]
            self.assertEqual(epoch.signature_control(p, "source_views", rows), rows)


if __name__ == "__main__":
    unittest.main()
