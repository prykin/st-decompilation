# Windows/x86 cross-build controls

The build host is Linux in Docker; the output target is
`i686-pc-windows-msvc`, not ELF. `config/windows-x86-toolchain.json` pins LLVM
18.1.3 and Ubuntu package revision `1:18.1.3-1ubuntu1`. The Docker image adds
`llvm-18` and `lld-18`; the existing Linux Clang audit driver is unchanged.
The compiler uses Clang's `clang-cl` driver personality explicitly, without
renaming the ordinary Linux compiler or changing its default target.

```sh
docker/run.sh build-image
docker/run.sh windows-toolchain-check --coff-only
```

The probe checks the actual compiler, librarian, linker, disassembler and symbol
reader binaries and their pinned package versions. `llvm-lib` does not support
`--version`; its version comes from the `llvm-ar` personality only after both
paths are proved to be the same executable. Every binary's content hash is
recorded in the ignored result.

## SDK-free control

This is a toolchain prerequisite, **not** Q-066/Q-067 completion or a recovered
library provider. All fixture names start with `st_fixture_`; no fixture
satisfies a symbol from the game or the accepted startup closure.

The control builds the same inputs twice into separate directories and requires
identical `.obj`, `.lib` and PE32 bytes. It checks:

- ordinary i386 COFF headers and complete exact archive-member bytes;
- zero object/archive/PE timestamps and identical emitted member order;
- real cdecl, stdcall, thiscall and fastcall decorated symbols;
- exact `RET` cleanup, ECX receiver and packed member at byte offset one;
- ECX/EDX fastcall arguments and the double fixture's x87 return spelling;
- 32-bit pointer/long, 16-bit wchar, packed extent and narrow source types;
- a PE32 console entry inside actual executable section bytes;
- a negative link without the fixture archive which must fail on all three
  missing providers and emit no executable.
- source-writer convention transport into native declarations and definitions;
  a syntax-valid missing-stdcall variant must fail the decorated-symbol and
  stack-cleanup control. See [source ABI transport](source-abi-transport.md).

The integer and floating objects both exist in the archive. The SDK-free entry
requires only the integer member. The floating member retains its real CRT
dependency; the probe does **not** invent a `__fltused` definition to make it
link. Likewise `/nodefaultlib` and `/GS-` are confined to these header-free
controls, not proposed application build flags. A real `/MT` application needs
the actual Microsoft startup, runtime and security support.

Full output is under ignored `.st-local/windows-x86-toolchain/probe-*/`.
`summary.json` records `complete_toolchain_accepted=false`,
`libraries_accepted=false` and `runtime_tested=false`. A successful fixture link
has not run under Windows or Wine and proves neither VC6 compatibility nor the
semantics of any recovered body.

## Remaining prerequisite

```sh
docker/run.sh windows-toolchain-check
```

Without `--coff-only`, the command deliberately fails until the full configured
Microsoft CRT/STL/Windows SDK profile exists. It must not silently substitute
MinGW, host headers, stub CRT symbols or another runtime. Installation requires
the user's license authorization and sufficient local disk space. Payloads
remain outside Git, with exact package/version/content identities retained by
the future provisioning receipt.

Next add a pinned local v143/SDK sysroot, ordinary C++17 headers, static `/MT`
runtime and Windows API link fixtures. Include allocator/EH/SEH/x87 boundary
controls before accepting actual internal-library objects. Wine is a separate
future runtime layer; this step does not install it or modify the user's
Whisky environment. See the [post-recovery roadmap](post-q059-build-runtime-port-roadmap.md)
for the full provider and behavioral acceptance boundaries.

Primary references: [Clang driver and system-header selection](https://clang.llvm.org/docs/UsersManual.html),
[Ubuntu's pinned LLVM package](https://packages.ubuntu.com/en/noble-updates/llvm-18)
and [LLD package](https://packages.ubuntu.com/en/noble-updates/lld-18).

## Verified prerequisite checkpoint

The native Docker replay passes the two independent COFF/archive/PE32 controls,
including the missing-provider negative link. The full command without
`--coff-only` correctly fails on the absent Microsoft SDK/CRT. All 410 public
tests pass. The rebuilt image still opens the Ghidra project read-only; both
328-TU game compiler controls pass with zero errors and the same 1,477 existing
warnings, with per-address nonincrease against the accepted predecessor.
No Program, game source, corpus or packed checkpoint changed. The remaining
19 SAPP errors and actual internal-library build remain open.
