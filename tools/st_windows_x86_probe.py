#!/usr/bin/env python3
"""Bounded Windows/x86 toolchain controls, never application/library providers.

The SDK-free stage proves COFF emission, decoration, selected machine ABI
contracts, deterministic archiving and a genuine fixture PE link. It is not a
Microsoft CRT/SDK acceptance, a runtime test, or a completed internal library.
"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import struct
import tempfile

from sttool.process import run, supervised
from sttool.producers import producer_digest
from sttool.source.conventions import restore_convention


class ProbeError(ValueError):
    pass


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def coff_header(data):
    if len(data) < 20:
        raise ProbeError("truncated COFF header")
    machine, sections, timestamp, symbols, count, optional, flags = struct.unpack_from("<HHIIIHH", data)
    if machine != 0x14c or not sections or optional or timestamp:
        raise ProbeError("not a deterministic ordinary i386 COFF object")
    if 20 + sections * 40 > len(data) or (count and (symbols < 20 or symbols + count * 18 > len(data))):
        raise ProbeError("COFF section/symbol bounds are invalid")
    return dict(machine="I386", sections=sections, symbols=count, timestamp=timestamp)


def archive_members(data):
    if not data.startswith(b"!<arch>\n"):
        raise ProbeError("not a COFF archive")
    offset, result = 8, []
    while offset < len(data):
        if offset + 60 > len(data) or data[offset + 58:offset + 60] != b"`\n":
            raise ProbeError("truncated or malformed archive member")
        header = data[offset:offset + 60]
        try:
            name = header[:16].decode("ascii").strip()
            timestamp = int(header[16:28].decode("ascii").strip() or "0")
            size = int(header[48:58].decode("ascii").strip())
        except (ValueError, UnicodeError) as exc:
            raise ProbeError("invalid archive metadata") from exc
        if timestamp or size < 0 or offset + 60 + size > len(data):
            raise ProbeError("nondeterministic timestamp or invalid archive member bounds")
        body = data[offset + 60:offset + 60 + size]
        if name not in {"/", "//"}:
            if name.startswith("/"):
                raise ProbeError("unexpected indirect archive name in short fixture names")
            result.append((name.removesuffix("/"), body))
        offset += 60 + size + size % 2
    if offset != len(data):
        raise ProbeError("missing archive alignment byte")
    return result


def pe_header(data):
    if len(data) < 64 or data[:2] != b"MZ":
        raise ProbeError("not a PE image")
    start = struct.unpack_from("<I", data, 0x3c)[0]
    if start + 24 > len(data) or data[start:start + 4] != b"PE\0\0":
        raise ProbeError("missing PE signature")
    machine, sections, timestamp, _, _, optional_size, flags = struct.unpack_from("<HHIIIHH", data, start + 4)
    optional = start + 24
    if (machine != 0x14c or timestamp or not flags & 2 or optional_size < 96 or
            optional + optional_size + 40 * sections > len(data) or
            struct.unpack_from("<H", data, optional)[0] != 0x10b):
        raise ProbeError("not a deterministic executable i386 PE32")
    entry = struct.unpack_from("<I", data, optional + 16)[0]
    subsystem = struct.unpack_from("<H", data, optional + 68)[0]
    executable = []
    for index in range(sections):
        at = optional + optional_size + index * 40
        extent, address, raw_size, raw_at = struct.unpack_from("<IIII", data, at + 8)
        characteristics = struct.unpack_from("<I", data, at + 36)[0]
        if raw_size and raw_at + raw_size > len(data):
            raise ProbeError("PE section data lies outside the image")
        if characteristics & 0x20000000 and address <= entry < address + min(extent, raw_size):
            executable.append(index)
    if subsystem != 3 or len(executable) != 1:
        raise ProbeError("fixture entry is not uniquely inside executable bytes")
    return dict(machine="I386", format="PE32", subsystem="console", entry_rva=entry, timestamp=timestamp)


def function_assembly(text):
    functions, name = {}, None
    for line in text.splitlines():
        match = re.fullmatch(r"[0-9a-fA-F]+ <(.+)>:", line.strip())
        if match:
            name = match[1]
            if name in functions:
                raise ProbeError("duplicate disassembled fixture function")
            functions[name] = []
        elif name and re.match(r"\s*[0-9a-fA-F]+:", line):
            functions[name].append(line.split(":", 1)[1].strip().lower())
    return {name: "\n".join(lines) for name, lines in functions.items()}


def abi_controls(integer, floating):
    functions = function_assembly(integer + "\n" + floating)
    required = {"_st_fixture_cdecl": 0, "_st_fixture_stdcall@8": 8,
                "_st_fixture_thiscall": 4, "@st_fixture_fastcall@8": 0,
                "_st_fixture_x87": 0, "_st_fixture_byte": 0, "_st_fixture_word": 0}
    for name, cleanup in required.items():
        body = functions.get(name, "")
        returns = re.findall(r"(?m)^ret(?:\s+(0x[0-9a-f]+|[0-9]+))?\s*$", body)
        if not returns or any(int(n or "0", 0) != cleanup for n in returns):
            raise ProbeError("fixture decoration/RET cleanup mismatch: " + name)
    if not re.search(r"\[ecx\s*\+\s*(?:0x)?1\]", functions["_st_fixture_thiscall"]):
        raise ProbeError("thiscall packed member does not use incoming ECX + 1")
    if not all(re.search(r"\b" + register + r"\b", functions["@st_fixture_fastcall@8"])
               for register in ("ecx", "edx")):
        raise ProbeError("fastcall fixture does not consume ECX and EDX")
    x87 = functions["_st_fixture_x87"]
    if not re.search(r"(?m)^fld\s", x87) or re.search(r"(?m)^fstp\s", x87[x87.rfind("fld"):]):
        raise ProbeError("double fixture does not retain an x87 stack result at RET")
    return dict(decorated_symbols=sorted(required), cdecl_cleanup=0, stdcall_cleanup=8,
                thiscall_cleanup=4, thiscall_receiver="ECX", packed_member_offset=1,
                fastcall_arguments=["ECX", "EDX"], double_return="x87 ST0",
                narrow_returns="byte/word source width retained; no full-EAX narrowing inference")


def invoke(args, cwd, log):
    result = run(list(map(str, args)), cwd=cwd, capture_output=True, text=True, timeout=120)
    text = (result.stdout or "") + (result.stderr or "")
    log.write_text(text, encoding="utf-8")
    if result.returncode:
        raise ProbeError(f"{Path(str(args[0])).name} failed ({result.returncode}); inspect {log.name}")
    return text


def build_control(repo, profile, root):
    root.mkdir()
    fixtures = repo / "config/fixtures/windows-x86"
    compiler = [profile["compiler"], *profile["compiler_driver_arguments"],
                "--target=" + profile["target"], "/nologo", "/std:c++17", "/W4", "/WX",
                "/O1", "/MT", "/GS-", "/Brepro", "/c"]
    for name in ("integer", "floating", "entry"):
        # clang-cl interprets an absolute POSIX /path as a CL option unless the
        # input is explicitly introduced as a C++ filename.
        invoke([*compiler, "/Tp" + str(fixtures / (name + ".cpp")), "/Fo" + name + ".obj"], root, root / (name + ".compile.log"))
        coff_header((root / (name + ".obj")).read_bytes())
    convention_control = build_convention_control(profile, root, compiler)
    invoke([profile["librarian"], "/nologo", "/out:fixtures.lib", "floating.obj", "integer.obj"],
           root, root / "archive.log")
    members = archive_members((root / "fixtures.lib").read_bytes())
    # llvm-lib's member insertion order is not the command-line order. Require
    # exact unique coverage here; byte identity across the two controls proves
    # the actual emitted order is deterministic too.
    if sorted(n for n, _ in members) != ["floating.obj", "integer.obj"]:
        raise ProbeError("archive has missing, extra or duplicate fixture members")
    for name, body in members:
        if body != (root / name).read_bytes():
            raise ProbeError("archiver changed a COFF member")
    # The floating member's real CRT dependency is not satisfied by a fake
    # __fltused definition. Only the integer member is required by this entry.
    invoke([profile["linker"], "/nologo", "/nodefaultlib", "/machine:x86", "/subsystem:console",
            "/entry:st_fixture_entry", "/timestamp:0", "/out:fixture.exe", "entry.obj", "fixtures.lib"],
           root, root / "link.log")
    pe = pe_header((root / "fixture.exe").read_bytes())
    missing = run([profile["linker"], "/nologo", "/nodefaultlib", "/machine:x86", "/subsystem:console",
                   "/entry:st_fixture_entry", "/timestamp:0", "/out:missing-provider.exe", "entry.obj"],
                  cwd=root, capture_output=True, text=True, timeout=120)
    missing_text = (missing.stdout or "") + (missing.stderr or "")
    (root / "missing-provider.log").write_text(missing_text)
    if missing.returncode == 0 or (root / "missing-provider.exe").exists() or not all(
            name in missing_text for name in ("st_fixture_cdecl", "st_fixture_stdcall", "st_fixture_fastcall")):
        raise ProbeError("linker did not reject the missing real fixture providers")
    assemblies = [invoke([profile["disassembler"], "--disassemble", "--no-show-raw-insn", "--x86-asm-syntax=intel", name + ".obj"],
                         root, root / (name + ".asm.log")) for name in ("integer", "floating")]
    controls = abi_controls(*assemblies)
    defined = invoke([profile["symbol_reader"], "--defined-only", "--extern-only", "fixtures.lib"], root, root / "symbols.log")
    for name in controls["decorated_symbols"]:
        if not re.search(r"(?m)\s" + re.escape(name) + r"$", defined):
            raise ProbeError("required decorated symbol missing from archive: " + name)
    return dict(artifacts={name: digest(root / name) for name in
                          ("integer.obj", "floating.obj", "entry.obj", "fixtures.lib", "fixture.exe",
                           "conventions.obj", "missing-convention.obj")},
                abi=controls, pe=pe, archive_members=[name for name, _ in members],
                convention_transport=convention_control,
                missing_provider_negative_control="rejected without an executable")


def convention_transport_source():
    """Synthetic source assembly inputs, not recovered game implementations."""
    bodies = []
    for convention, parameters, expression in (
            ('__cdecl', 'int x, int y', 'x + y'),
            ('__stdcall', 'int x, int y', 'x + y'),
            ('__thiscall', 'int *receiver, int x', '*receiver + x'),
            ('__fastcall', 'int x, int y', 'x + y')):
        symbol = 'st_fixture_transport_' + convention[2:]
        body = f'int {symbol}({parameters}) {{ return {expression}; }}'
        bodies.append(restore_convention(body, symbol, convention))
    declarations = [body.split('{', 1)[0].rstrip() + ';' for body in bodies]
    return 'extern "C" {\n' + '\n'.join(declarations + bodies) + '\n}\n'


def transport_abi_controls(assembly):
    functions = function_assembly(assembly)
    required = {'_st_fixture_transport_cdecl': 0, '_st_fixture_transport_stdcall@8': 8,
                '_st_fixture_transport_thiscall': 4, '@st_fixture_transport_fastcall@8': 0}
    for name, cleanup in required.items():
        body = functions.get(name, '')
        returns = re.findall(r'(?m)^ret(?:\s+(0x[0-9a-f]+|[0-9]+))?\s*$', body)
        if not returns or any(int(value or '0', 0) != cleanup for value in returns):
            raise ProbeError('source convention transport changed symbol/cleanup: ' + name)
    if not re.search(r'\[ecx\]', functions['_st_fixture_transport_thiscall']):
        raise ProbeError('source thiscall transport lost ECX receiver')
    if not all(re.search(r'\b' + register + r'\b', functions['@st_fixture_transport_fastcall@8']) for register in ('ecx', 'edx')):
        raise ProbeError('source fastcall transport lost register arguments')
    return required


def build_convention_control(profile, root, compiler):
    source = convention_transport_source()
    (root / 'conventions.cpp').write_text(source)
    # This deliberately compiles too: syntax success alone cannot detect that
    # removing a default stdcall changed decoration and callee stack cleanup.
    (root / 'missing-convention.cpp').write_text(source.replace('__stdcall ', ''))
    assemblies = {}
    for name in ('conventions', 'missing-convention'):
        invoke([*compiler, '/Tp' + name + '.cpp', '/Fo' + name + '.obj'], root, root / (name + '.compile.log'))
        coff_header((root / (name + '.obj')).read_bytes())
        assemblies[name] = invoke([profile['disassembler'], '--disassemble', '--no-show-raw-insn',
                                  '--x86-asm-syntax=intel', name + '.obj'], root, root / (name + '.asm.log'))
    required = transport_abi_controls(assemblies['conventions'])
    missing = function_assembly(assemblies['missing-convention'])
    if ('_st_fixture_transport_stdcall@8' in missing or
            not re.search(r'(?m)^ret\s*$', missing.get('_st_fixture_transport_stdcall', ''))):
        raise ProbeError('missing-convention control did not reproduce cdecl degradation')
    try:
        transport_abi_controls(assemblies['missing-convention'])
    except ProbeError:
        pass
    else:
        raise ProbeError('source ABI gate accepted missing stdcall')
    return dict(source_sha256=digest(root / 'conventions.cpp'), decorated_cleanup=required,
                missing_convention_control='compiled, but ABI gate rejected cdecl decoration/RET 0')


@supervised
def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument("--coff-only", action="store_true", help="SDK-free control only; never full toolchain acceptance")
    args = parser.parse_args()
    repo = args.repo.resolve()
    profile_path = repo / "config/windows-x86-toolchain.json"
    profile = json.loads(profile_path.read_text())
    parent = repo / ".st-local/windows-x86-toolchain"
    parent.mkdir(parents=True, exist_ok=True)
    # Preserve the exact failed controls for diagnosis; all artifacts are
    # fixture-owned and ignored. There are no wall-clock fields in the report.
    stage = Path(tempfile.mkdtemp(prefix="probe-", dir=parent))
    try:
        if profile["target"] != "i686-pc-windows-msvc" or profile["runtime"] != "MT":
            raise ProbeError("unreviewed target/runtime profile")
        packages = ("clang-18", "llvm-18", "lld-18", "libllvm18", "libclang-cpp18", "libclang-common-18-dev")
        package_text = invoke(["dpkg-query", "-W", "-f=${Package}=${Version}\n", *packages],
                              stage, stage / "packages.log")
        package_versions = {line.split("=", 1)[0]: line.split("=", 1)[1] for line in package_text.splitlines() if "=" in line}
        if package_versions != {name: profile["llvm_package_version"] for name in packages}:
            raise ProbeError("compiler/LLVM resource packages differ from the pinned profile")
        versions = {}
        for key in ("compiler", "librarian", "linker", "disassembler", "symbol_reader"):
            driver = profile[key]
            if key == "librarian":
                # LLVM's lib.exe personality has no --version option. Ask the
                # ar personality only after proving it is the same executable,
                # not an unrelated archiver with a conveniently matching name.
                driver = profile["librarian_version_driver"]
                if not Path(driver).samefile(profile[key]):
                    raise ProbeError("librarian version driver is not the same executable")
            version = invoke([driver, "--version"], stage, stage / (key + ".version.log"))
            if not re.search(r"\b" + re.escape(profile["llvm_version"]) + r"\b", version):
                raise ProbeError("tool version differs from the pinned LLVM profile: " + key)
            versions[key] = dict(version=profile["llvm_version"], sha256=digest(Path(profile[key]).resolve()))
        before, after = (build_control(repo, profile, stage / phase) for phase in ("before", "after"))
        if before != after:
            raise ProbeError("COFF/archive/PE controls are not byte-for-byte repeatable")
        summary = dict(schema="st-windows-x86-probe-v1", status="coff_fixture_passed",
                       complete_toolchain_accepted=False, libraries_accepted=False, runtime_tested=False,
                       target=profile["target"], profile_sha256=digest(profile_path),
                       producer_sha256=producer_digest(Path(__file__)), tools=versions, packages=package_versions,
                       fixtures={p.name: digest(p) for p in sorted((repo / "config/fixtures/windows-x86").glob("*.cpp"))},
                       controls=before, remaining=["licensed pinned Microsoft CRT/STL/Windows SDK", "ordinary C++/MT CRT and SDK fixture link",
                                                   "runtime/differential ABI controls", "accepted library member/provider closure"])
        (stage / "summary.json").write_text(json.dumps(summary, indent=2, sort_keys=True) + "\n")
        print("Windows/x86 COFF fixture passed; deterministic .obj/.lib/PE32, no SDK or library acceptance")
        print("Controls:", stage)
        if not args.coff_only:
            raise ProbeError("full /MT toolchain remains unconfigured: Microsoft CRT/STL/SDK is not yet provisioned")
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Windows/x86 toolchain check failed: {exc}; controls: {stage}\n")


if __name__ == "__main__":
    main()
