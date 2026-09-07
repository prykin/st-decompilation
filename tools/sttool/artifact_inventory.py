"""Complete byte inventories, independent of recovery and source producers."""
from pathlib import Path

from .errors import InventoryError
from .snapshot import artifact_paths, digest


def file_hashes(root, exclude=(), hasher=digest):
    result = {}
    for path in artifact_paths(root):
        if path.is_symlink():
            raise InventoryError("symlinks are not reference artifacts")
        if path.is_file() and path.relative_to(root).as_posix() not in exclude:
            result[path.relative_to(root).as_posix()] = hasher(path)
    return result


def check_files(root, expected, exclude=(), hasher=digest):
    if any(Path(p).is_absolute() or ".." in Path(p).parts for p in expected):
        raise InventoryError("unsafe manifest path")
    if file_hashes(root, exclude, hasher) != expected:
        raise InventoryError("reference file inventory/hash mismatch")
