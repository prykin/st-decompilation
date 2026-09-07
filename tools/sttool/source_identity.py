"""Mode-bound source identity without dropping shared implementation edges.

The compatibility facade defers its library import behind two exact guards.
Game generation never imports that module. All other local imports (including
deferred imports in shared helpers) retain their complete ordinary closure.
Library projections retain the historical full-facade producer identity.
"""
import ast
import hashlib
from pathlib import Path

from .producers import _imports, _module_files, dependency_files, producer_digest
from .snapshot import artifact_paths, decoded, digest

LIBRARY = "sttool.source.library"
NAME = "LibraryReferenceGenerator"


def _library_guard(tree, node):
    """Only the actual CLI library branch and named compatibility lookup."""
    for function in tree.body:
        if not isinstance(function, ast.FunctionDef):
            continue
        for branch in function.body:
            # main's dispatch is inside its exception-reporting try block.
            branches = branch.body if isinstance(branch, ast.Try) else [branch]
            for conditional in branches:
                if not isinstance(conditional, ast.If) or node not in conditional.body:
                    continue
                expected = ('arguments.library_reference' if function.name == 'main' else
                            'name == "LibraryReferenceGenerator"' if function.name == '__getattr__' else None)
                if expected and ast.dump(conditional.test) == ast.dump(ast.parse(expected, mode='eval').body):
                    return True
    return False


def source_dependency_files(source, mode="game"):
    source = Path(source).absolute()
    if mode == "library":
        return dependency_files(source)
    if mode != "game":
        raise ValueError("unknown source producer mode: " + str(mode))
    root = source.parent
    artifact_paths(root, "*.py")
    text = decoded(source, "source-utf8", lambda raw: raw.decode("utf-8"))
    tree = ast.parse(text)
    imports = []
    for node in ast.walk(tree):
        if isinstance(node, ast.ImportFrom) and node.module == LIBRARY:
            if (node.level or [(a.name, a.asname) for a in node.names] != [(NAME, None)] or
                    not _library_guard(tree, node)):
                raise ValueError("library import is not behind the exact lazy mode guard")
            # Omit this edge from this import list only, never suppress any
            # import encountered in another implementation file.
            continue
        elif isinstance(node, ast.Import) and any(a.name == LIBRARY or a.name.startswith(LIBRARY + '.') for a in node.names):
            raise ValueError("eager/dynamic library import cannot use the game producer profile")
        if isinstance(node, (ast.Import, ast.ImportFrom)):
            imports.append(node)
    modules = _imports(ast.unparse(ast.Module(body=imports, type_ignores=[])), ())
    files = {source}
    for module in modules:
        for imported in _module_files(root, module):
            dependencies, _ = dependency_files(imported)
            files.update(dependencies)
    return tuple(sorted(files)), root.parent


def source_producer_digest(source, mode="game"):
    if mode == "library":
        return producer_digest(source)
    files, root = source_dependency_files(source, mode)
    h = hashlib.sha256(b"st-game-source-producer-v1\n")
    # The profile algorithm itself is executable producer input, even for a
    # minimal facade used by independent verification fixtures.
    h.update((digest(Path(__file__)) + "\n").encode())
    for path in files:
        h.update((path.relative_to(root).as_posix() + "\0" + digest(path) + "\n").encode())
    return h.hexdigest()
