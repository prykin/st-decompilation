#!/usr/bin/env python3
"""Retain and replay complete parameter controls in their original input epoch.

This is evidence preservation, not a live promotion or an accepted successor.
The archive contains the actual verifier and its observed inputs, not a new
receipt relabelling old compiler results with current producer identities.
"""
import argparse
import gzip
import io
import json
import os
from pathlib import Path, PurePosixPath
import subprocess
import sys
import tarfile
import shutil
import tempfile

import st_library_parameter_promotion as promotion
from st_library_epoch_chain import NAME as DECLARATION_EPOCH, validated_epoch
from sttool.snapshot import VerificationContext, file_digest
from sttool.producers import dependency_files

SCHEMA = "st-library-parameter-history-v1"
link = promotion.link


class ReadInputs:
    """Observe raw reads as well as the legacy verification-cache API.

    Python audit hooks cannot be removed. Each installed hook is disabled on
    scope exit; re-entrant opens for hashing are ignored, never recursively
    observed. No interpreter/system input outside the repository is copied.
    """
    def __init__(self, repo):
        self.repo = repo.resolve()
        self.files = {}
        self.active = False
        self.hashing = False

    def observe(self, event, args):
        if not self.active or self.hashing or event != "open":
            return
        name, mode, flags = args
        if not isinstance(name, (str, bytes, os.PathLike)):
            return  # An already opened descriptor is not a new path input.
        if (isinstance(mode, str) and "r" not in mode and "+" not in mode) or \
                (mode is None and flags & os.O_ACCMODE == os.O_WRONLY):
            return
        original = Path(os.fsdecode(name)).absolute()
        path = original.parent.resolve() / original.name
        if original.is_relative_to(self.repo) and not path.is_relative_to(self.repo):
            raise link.InventoryError("historical read escaped through a symlink")
        if not path.is_relative_to(self.repo) or not path.is_file():
            return
        if path.is_symlink() or not path.resolve().is_relative_to(self.repo):
            raise link.InventoryError("historical read escaped through a symlink")
        if path not in self.files:
            self.hashing = True
            try:
                self.files[path] = file_digest(path)
            finally:
                self.hashing = False

    def __enter__(self):
        sys.addaudithook(self.observe)
        self.active = True
        return self

    def __exit__(self, *_):
        self.active = False


def safe_name(name):
    path = PurePosixPath(name)
    if (not name or path.is_absolute() or path.as_posix() != name or
            any(p in {"", ".", ".."} for p in name.split("/"))):
        raise link.InventoryError("unsafe historical input path")
    if path.parts[0] in {".git", "bin", "proj", ".env"}:
        raise link.InventoryError("private binary/project/environment is not proof input")
    return name


def inventory(repo, context, promoted, application, reopened):
    files = {promotion.relative(repo, p): h for p, h in context.hashes.items()}
    for row in link.read_tsv(promoted / "files.tsv"):
        files[row["path"]] = row["sha256"]
    for root in (promoted, application, reopened):
        files.update({promotion.relative(repo, root / p): h
                      for p, h in promotion.reference.file_hashes(root).items()})
    directories = set()
    # Import resolution seals the complete source-name inventory, including
    # modules outside the reached dependency graph. Preserve it too; an absent
    # source must not silently resolve differently in the relocated replay.
    for (root, _), entries in context.directories.items():
        directories.add(promotion.relative(repo, root))
        for relative, symlink, directory in entries:
            path = root / relative
            if symlink:
                raise link.InventoryError("symlink in retained input inventory")
            name = promotion.relative(repo, path)
            if directory:
                directories.add(name)
            else:
                files[name] = file_digest(path)
    sources, _ = dependency_files(Path(__file__))
    files.update({promotion.relative(repo, p): file_digest(p) for p in sources})
    for name, digest in files.items():
        safe_name(name)
        if file_digest(repo / name) != digest:
            raise link.InventoryError("historical input changed before capture: " + name)
        directories.update(p.as_posix() for p in PurePosixPath(name).parents if p.as_posix() != ".")
    for name in directories:
        safe_name(name)
    return dict(sorted(files.items())), sorted(directories)


def write_archive(repo, output, manifest):
    if output.exists():
        raise link.InventoryError("retain the existing history; output already exists")
    with output.open("xb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", filename="", mtime=0) as zipped:
        with tarfile.open(fileobj=zipped, mode="w|", format=tarfile.USTAR_FORMAT) as archive:
            metadata = json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode() + b"\n"
            info = tarfile.TarInfo("manifest.json"); info.size = len(metadata); info.mode = 0o644
            archive.addfile(info, io.BytesIO(metadata))
            for name in manifest["directories"]:
                info = tarfile.TarInfo("repository/" + name); info.type = tarfile.DIRTYPE; info.mode = 0o755
                archive.addfile(info)
            for name, digest in manifest["files"].items():
                path = repo / name
                if file_digest(path) != digest:
                    raise link.InventoryError("historical input changed while archiving: " + name)
                info = tarfile.TarInfo("repository/" + name); info.size = path.stat().st_size; info.mode = 0o644
                with path.open("rb") as source:
                    archive.addfile(info, source)


def capture(repo, scope, promoted, applied, reopened, output):
    promotion.control.control.full.private.local_stage(repo, output.parent)
    with ReadInputs(repo) as reads, VerificationContext(repo) as context:
        result = promotion.verify_applied(repo, scope, promoted, applied, reopened)
        epoch = validated_epoch(repo, scope)
        if epoch is None:
            raise link.InventoryError("parameter history needs the accepted predecessor epoch")
        contract = promotion.pairs(promoted / "promotion.tsv")
        if epoch["candidate_program"] != contract["before_semantic_sha256"]:
            raise link.InventoryError("clone predecessor differs from accepted epoch")
        files, directories = inventory(repo, context, promoted, applied, reopened)
        # Freeze observations before inventory/archiving itself opens files.
        # This includes direct Path.read_text/read_bytes, not only JSON/TSV
        # readers participating in VerificationContext.
        reads.active = False
        for path, digest in reads.files.items():
            name = promotion.relative(repo, path)
            if file_digest(path) != digest:
                raise link.InventoryError("raw proof input changed during capture: " + name)
            files[safe_name(name)] = digest
            directories.extend(p.as_posix() for p in PurePosixPath(name).parents if p.as_posix() != ".")
        # The legacy epoch reader intentionally uses raw file digests here,
        # outside the command-local snapshot cache. These are schema inputs,
        # not optional files inferred from observed cache hits.
        predecessor = scope / DECLARATION_EPOCH if (scope / DECLARATION_EPOCH).is_file() else scope / "accepted_return_epoch.json"
        for path in (repo / "recovery/ST.exe/export_receipt.json", repo / "src/ST.exe/source_manifest.json",
                     repo / "ghidra/ST.exe.snapshot.tsv", predecessor):
            name = promotion.relative(repo, path)
            files[safe_name(name)] = file_digest(path)
            directories.extend(p.as_posix() for p in PurePosixPath(name).parents if p.as_posix() != ".")
        files, directories = dict(sorted(files.items())), sorted(set(directories))
        manifest = dict(schema=SCHEMA, status="retained_not_promoted", result=result,
            scope=promotion.relative(repo, scope), promotion=promotion.relative(repo, promoted),
            applied=promotion.relative(repo, applied), reopened=promotion.relative(repo, reopened),
            predecessor_epoch=promotion.relative(repo, predecessor), predecessor_epoch_sha256=file_digest(predecessor),
            before_semantic_sha256=contract["before_semantic_sha256"],
            candidate_semantic_sha256=contract["candidate_semantic_sha256"],
            files=files, directories=directories)
        write_archive(repo, output, manifest)
    return manifest


def unpack(archive_path, root):
    if root.exists():
        raise link.InventoryError("historical replay needs a fresh directory")
    root.mkdir()
    with tarfile.open(archive_path, "r:gz") as archive:
        first = archive.next()
        if first is None or first.name != "manifest.json" or not first.isfile() or first.size > 32 * 1024 * 1024:
            raise link.InventoryError("missing bounded history manifest")
        manifest = json.loads(archive.extractfile(first).read())
        if manifest.get("schema") != SCHEMA or manifest.get("status") != "retained_not_promoted":
            raise link.InventoryError("not a retained parameter history")
        files = manifest["files"]; directories = manifest["directories"]
        if len(set(directories)) != len(directories) or set(files) & set(directories):
            raise link.InventoryError("duplicate or overlapping history inventory")
        expected = {"repository/" + safe_name(n): (n, False) for n in files}
        expected.update({"repository/" + safe_name(n): (n, True) for n in directories})
        seen = set()
        for member in archive:
            if member.name == "manifest.json" and not seen:
                # TarFile iteration includes the member already returned by next().
                seen.add(member.name)
                continue
            if member.name in seen or member.name not in expected:
                raise link.InventoryError("extra or duplicate historical archive member")
            seen.add(member.name)
            name, directory = expected[member.name]
            path = root / name
            if directory:
                if not member.isdir():
                    raise link.InventoryError("historical directory replaced by a link/file")
                path.mkdir(parents=True, exist_ok=True)
            else:
                if not member.isfile():
                    raise link.InventoryError("historical file replaced by a link")
                path.parent.mkdir(parents=True, exist_ok=True)
                with archive.extractfile(member) as source, path.open("xb") as target:
                    shutil.copyfileobj(source, target)
                if file_digest(path) != files[name]:
                    raise link.InventoryError("changed historical payload: " + name)
        if seen - {"manifest.json"} != set(expected):
            raise link.InventoryError("incomplete historical archive")
    return manifest


def verify_tree(repo, manifest):
    actual = {p.relative_to(repo).as_posix(): file_digest(p) for p in repo.rglob("*") if p.is_file()}
    if actual != manifest["files"] or any(p.is_symlink() for p in repo.rglob("*")):
        raise link.InventoryError("historical verifier/input payload is not exact")
    scope = repo / manifest["scope"]
    predecessor = repo / manifest.get("predecessor_epoch", manifest["scope"] + "/accepted_return_epoch.json")
    if promotion.relative(repo, predecessor.parent) != manifest["scope"] or predecessor.name not in {
            "accepted_return_epoch.json", DECLARATION_EPOCH} or file_digest(predecessor) != manifest["predecessor_epoch_sha256"]:
        raise link.InventoryError("changed predecessor acceptance capsule")
    result = promotion.verify_applied(repo, scope, repo / manifest["promotion"],
                                     repo / manifest["applied"], repo / manifest["reopened"])
    epoch = validated_epoch(repo, scope)
    if (result != manifest["result"] or epoch["candidate_program"] != manifest["before_semantic_sha256"] or
            result["candidate_semantic_sha256"] != manifest["candidate_semantic_sha256"]):
        raise link.InventoryError("historical proofs no longer reproduce the saved candidate")
    final = {p.relative_to(repo).as_posix(): file_digest(p) for p in repo.rglob("*") if p.is_file()}
    if final != manifest["files"] or any(p.is_symlink() for p in repo.rglob("*")):
        raise link.InventoryError("historical verifier changed the retained input inventory")
    return result


def replay(repo, archive, output, *, keep_tree=False):
    promotion.control.control.full.private.local_stage(repo, output)
    if output.exists():
        raise link.InventoryError("historical replay output already exists")
    output.mkdir()
    # The retained archive/report stay in ignored repository storage. Repeated
    # proof reads use container-local temporary storage, avoiding thousands of
    # unnecessary host bind-mount round trips and a retained expanded duplicate.
    temporary = None if keep_tree else Path(tempfile.mkdtemp(prefix="st-parameter-history-"))
    tree = (temporary or output) / "repository"
    try:
        manifest = unpack(archive, tree)
        metadata = output / "manifest.json"
        link.write_json(metadata, manifest)
        child = tree / "tools/st_library_parameter_history.py"
        # Use the retained interpreter inputs and proof code, not today's readers
        # against yesterday's receipts. No headless/compile process is launched.
        with (output / "verify.log").open("w") as log:
            subprocess.run([sys.executable, "-B", str(child), "verify-tree", "--repo", str(tree),
                            "--manifest", str(metadata)], check=True, stdout=log, stderr=subprocess.STDOUT,
                           env=dict(os.environ, PYTHONDONTWRITEBYTECODE="1"), timeout=900)
    finally:
        # Only this newly created disposable tree is removed. The compressed
        # inputs, exact inventory, failure log and any result remain retained.
        if temporary is not None:
            shutil.rmtree(temporary)
    result = dict(status="historical_saved_clone_verified", archive_sha256=file_digest(archive),
                  predecessor_epoch_sha256=manifest["predecessor_epoch_sha256"],
                  before_semantic_sha256=manifest["before_semantic_sha256"],
                  candidate_semantic_sha256=manifest["candidate_semantic_sha256"],
                  live_application=False, successor_accepted=False)
    link.write_json(output / "replay.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("capture", "replay", "verify-tree"))
    parser.add_argument("--repo", type=Path, default=Path(__file__).resolve().parents[1])
    for name in ("scope", "promotion", "applied", "reopened", "archive", "output", "manifest"):
        parser.add_argument("--" + name, type=Path)
    parser.add_argument("--keep-tree", action="store_true", help="retain the disposable replay checkout for inspection")
    args = parser.parse_args()
    try:
        repo = args.repo.resolve()
        required = {"capture": ("scope", "promotion", "applied", "reopened", "archive"),
                    "replay": ("archive", "output"), "verify-tree": ("manifest",)}[args.mode]
        if any(getattr(args, name) is None for name in required):
            raise ValueError("missing " + "/".join(required))
        if args.mode == "capture":
            result = capture(repo, args.scope.resolve(), args.promotion.resolve(), args.applied.resolve(),
                             args.reopened.resolve(), args.archive.resolve())
        elif args.mode == "replay":
            result = replay(repo, args.archive.resolve(), args.output.resolve(), keep_tree=args.keep_tree)
        else:
            result = verify_tree(repo, link.read_json(args.manifest))
        print("Parameter history:", result["status"])
    except (link.InventoryError, OSError, ValueError, KeyError, RuntimeError, subprocess.SubprocessError, tarfile.TarError) as exc:
        parser.exit(1, f"Parameter history rejected: {exc}\n")


if __name__ == "__main__":
    main()
