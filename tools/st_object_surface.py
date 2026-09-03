#!/usr/bin/env python3
"""Ignored ELF32 object probe for the linker inventory (not a Windows build).

Use the accepted syntax-audit profile without changing generated source. GNU
symbol spelling is discovery metadata only; it does not select an MSVC provider.
"""
import argparse
import concurrent.futures
import subprocess
from pathlib import Path

from st_compile_audit import CompileAudit
from sttool.process import run as run_bounded, supervised
from st_link_surface import sha, write_json, write_tsv, read_json, tsv_writer_sha256


@supervised
def probe(repo, output, jobs=4):
    output.mkdir(parents=True, exist_ok=True)
    source = repo / "src/ST.exe"
    audit = CompileAudit(source, output, "clang++", jobs, 64, True)
    units = audit.validate()
    marker = output / "manifest.json"
    if marker.exists():
        previous = read_json(marker)
        if (previous.get("source_manifest_sha256") == sha(source / "source_manifest.json") and
            previous.get("generator_sha256") == sha(Path(__file__)) and
            previous.get("tsv_writer_sha256") == tsv_writer_sha256() and
            previous.get("compiler_audit_sha256") == sha(repo / "tools/st_compile_audit.py") and
            previous.get("compiler") == audit.compiler_version and
            all((output / name).exists() and sha(output / name) == digest for name, digest in previous.get("files", {}).items()) and
            previous.get("passed") == len(units)):
            return

    def one(unit):
        relative = unit.relative_to(source).as_posix()
        obj = output / (sha(unit) + ".o")
        cmd = ["-c" if arg == "-fsyntax-only" else arg for arg in audit.command(unit)]
        cmd += ["-O0", "-ffunction-sections", "-fdata-sections", "-fno-pic", "-fno-pie", "-o", str(obj)]
        result = run_bounded(cmd, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
        diagnostic = result.stdout.replace(str(repo), "<repo>")
        if result.returncode:
            return relative, result.returncode, diagnostic, []
        nm = run_bounded(["nm", "-P", "-g", str(obj)], text=True, capture_output=True, check=True)
        symbols = []
        for line in nm.stdout.splitlines():
            parts = line.split()
            if len(parts) >= 2:
                symbols.append((parts[0], parts[1]))
        return relative, 0, diagnostic, symbols

    with concurrent.futures.ThreadPoolExecutor(max_workers=jobs) as pool:
        results = sorted(pool.map(one, units))
    names = sorted({name for _, _, _, symbols in results for name, _ in symbols})
    demangler = run_bounded(["c++filt"], input="\n".join(names) + "\n", capture_output=True, text=True, check=True)
    demangled = dict(zip(names, demangler.stdout.splitlines()))
    rows = [dict(translation_unit=tu, symbol=name, demangled=demangled[name], kind=kind)
            for tu, _, _, symbols in results for name, kind in symbols]
    write_tsv(output / "symbols.tsv", ["translation_unit", "symbol", "demangled", "kind"], rows)
    write_tsv(output / "units.tsv", ["translation_unit", "return_code", "diagnostics"],
              [dict(translation_unit=tu, return_code=code, diagnostics=diag) for tu, code, diag, _ in results])
    result = dict(schema="st-object-surface-v1", source_manifest_sha256=sha(source / "source_manifest.json"),
                  generator_sha256=sha(Path(__file__)), compiler_audit_sha256=sha(repo / "tools/st_compile_audit.py"),
                  tsv_writer_sha256=tsv_writer_sha256(),
                  compiler=audit.compiler_version, target="ELF i386 ILP32 discovery only; not Windows/MSVC ABI acceptance",
                  translation_units=len(results), passed=sum(code == 0 for _, code, _, _ in results),
                  files={name: sha(output / name) for name in ("symbols.tsv", "units.tsv")})
    write_json(output / "manifest.json", result)
    print(f"Object-surface probe: {result['passed']}/{len(results)} TUs; no linking or source changes")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args()
    probe(args.repo, args.output, args.jobs)
