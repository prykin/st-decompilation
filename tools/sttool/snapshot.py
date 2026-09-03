"""Command-local, content-sealed verification; never a persistent trust cache.

Each observed repository file is rehashed when the outer verification ends.
Parsed values and memoized proof results are copied before use, so downstream
enrichment cannot poison another verifier. Temporary replay outputs outside
the repository are intentionally not retained. No file mtime proves identity.
"""
from __future__ import annotations

from collections import Counter
from contextvars import ContextVar
from copy import deepcopy
from functools import wraps
import hashlib
from pathlib import Path

from .errors import InventoryError

_ACTIVE: ContextVar[VerificationContext | None] = ContextVar("st_verification", default=None)


def file_digest(path):
    digest = hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


class VerificationContext:
    def __init__(self, root):
        self.root = Path(root).resolve()
        self.hashes = {}
        self.parsed = {}
        self.proofs = {}
        self.directories = {}
        self.stats = Counter()

    def owns(self, path):
        return Path(path).resolve().is_relative_to(self.root)

    def digest(self, path):
        path = Path(path).absolute()
        if path not in self.hashes:
            self.hashes[path] = file_digest(path)
            self.stats["files_hashed"] += 1
        else:
            self.stats["hash_hits"] += 1
        return self.hashes[path]

    def decode(self, path, codec, parser):
        path = Path(path).absolute()
        key = (path, codec)
        if key not in self.parsed:
            raw = path.read_bytes()
            digest = hashlib.sha256(raw).hexdigest()
            if path in self.hashes and self.hashes[path] != digest:
                raise InventoryError("artifact changed during verification: " + str(path))
            self.hashes[path] = digest
            self.parsed[key] = parser(raw)
            self.stats["parses"] += 1
            self.stats["parsed_bytes"] += len(raw)
        else:
            self.stats["parse_hits"] += 1
        return self.parsed[key]

    def seal_directory(self, root, paths, pattern="*"):
        root = Path(root).absolute()
        normalized = tuple(Path(path).absolute() for path in paths)
        current = tuple(sorted((p.relative_to(root).as_posix(), p.is_symlink(), p.is_dir())
                               for p in normalized))
        previous = self.directories.setdefault((root, pattern), current)
        if previous != current:
            raise InventoryError("artifact directory changed during verification: " + str(root))

    def validate(self):
        for path, expected in self.hashes.items():
            self.stats["validation_hashes"] += 1
            if not path.is_file() or file_digest(path) != expected:
                raise InventoryError("artifact changed during verification: " + str(path))
        for (root, pattern), expected in self.directories.items():
            current = tuple(sorted((p.relative_to(root).as_posix(), p.is_symlink(), p.is_dir()) for p in root.rglob(pattern)))
            if current != expected:
                raise InventoryError("artifact directory changed during verification: " + str(root))

    def __enter__(self):
        if _ACTIVE.get() is not None:
            raise RuntimeError("nested verification contexts must reuse their caller")
        self.token = _ACTIVE.set(self)
        return self

    def __exit__(self, kind, value, traceback):
        try:
            if kind is None:
                self.validate()
        finally:
            _ACTIVE.reset(self.token)
            # Large parsed inputs must not survive a command, including failure.
            self.parsed.clear()
            self.proofs.clear()


def digest(path):
    context = _ACTIVE.get()
    return context.digest(path) if context and context.owns(path) else file_digest(path)


def decoded(path, codec, parser):
    context = _ACTIVE.get()
    return context.decode(path, codec, parser) if context and context.owns(path) else parser(Path(path).read_bytes())


def artifact_paths(root, pattern="*"):
    paths = sorted(Path(root).rglob(pattern))
    context = _ACTIVE.get()
    if context and context.owns(root):
        context.seal_directory(root, paths, pattern)
    return paths


def _argument(value):
    if isinstance(value, Path):
        return ("path", str(value.absolute()))
    if isinstance(value, (str, int, bool, type(None))):
        return (type(value).__name__, value)
    if isinstance(value, (list, tuple)):
        return tuple(_argument(v) for v in value)
    raise TypeError("not an immutable proof key")


def verified(function):
    """Memoize only completed read-only verifiers, with repo as first argument."""
    @wraps(function)
    def invoke(repo, *args, **kwargs):
        context = _ACTIVE.get()
        if context is None:
            with VerificationContext(repo):
                return invoke(repo, *args, **kwargs)
        if Path(repo).resolve() != context.root:
            raise InventoryError("verification crossed repository roots")
        try:
            key = (function.__module__, function.__qualname__, _argument(args),
                   tuple(sorted((k, _argument(v)) for k, v in kwargs.items())))
        except TypeError:
            return function(repo, *args, **kwargs)
        if key not in context.proofs:
            context.stats["proof_runs"] += 1
            context.proofs[key] = function(repo, *args, **kwargs)
        else:
            context.stats["proof_hits"] += 1
        return deepcopy(context.proofs[key])
    return invoke
