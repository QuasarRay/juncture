"""Plan exact path and API changes, and compare a candidate Git tree without importing it."""

import argparse
import ast
import hashlib
import io
import json
import re
import subprocess
import sys
import tokenize
import tomllib
import warnings
from collections import Counter
from pathlib import Path

from catalog import ROOT, SOURCE, read, require
from collect import PIN, check_source
from routing import CORE, CP, PRE, SAVERS, SDK

START = "6e71ee71d6868d3d3117c3952e7b4c53cee19809"
BINDINGS = re.compile(r"libs/[^/]+/(langgraph(?:_cli|_sdk)?/.+)\.py$")
NATIVE_INDEX_DIGEST = "060f29be1e260a4b472aa4b489714a299b862a1d62de779898dd0d9d85dcef54"
FILES = ("layout", "surface", "native")
DEFS = (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)
RULES = {
    "frozen": "Keep the exact pinned blob and Git mode. Verify the input in the checkout and after staging.",
    "owner": "Match every declaration in this module and its Rust projection. Follow the A rows, including untested declarations. Prove import, type and call behavior in isolation.",
    "manifest": "Match the complete project metadata, version source, extras, scripts, dependencies, lock ownership and packaging rules. Compare installed distributions per track 29.",
    "root": "Match the upstream entry, commands and observable behavior. Keep the existing path and permissions. Review implementation-specific build wiring separately.",
    "notice": "Retain applicable credits and licenses. Check the upstream notice and preserve required attribution for original work. Never relabel another party's code.",
    "retire": "Remove this legacy-only tracked path after migrating its callers and reviewing any data, notices and regression obligations. No replacement path without a reference row.",
    "port": "Migrate only the matching behavior into the named reference owner and its Rust module. Retire this old path and its old imports. Require one positive and one old-path negative probe.",
    "archive": "Keep historical checks and migration evidence in the external control checkout. Port relevant regressions there. Ensure this path is absent at cutover.",
    "control": "Preserve the complete planning checkout outside the final tree. Rehearse this file there, then verify its absence from the candidate at cutover.",
}


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root)


def tree(root, rev):
    items = {}
    for entry in git(root, "ls-tree", "-r", "-z", rev).decode().split("\0")[:-1]:
        fields, path = entry.split("\t", 1)
        mode, kind, oid = fields.split()
        require(kind == "blob" and mode in ("100644", "100755"), path)
        items[path] = (mode, oid)
    return items


def module_name(path):
    match = BINDINGS.fullmatch(path)
    return match[1].removesuffix("/__init__").replace("/", ".") if match else ""


def disposition(path):
    """First owner to inspect for legacy files. No presumption of symbol equivalence."""
    if path.startswith("Roadmap/"):
        return "control", ""
    if (
        path.startswith(
            (
                "specs/",
                "design/",
                "scripts/",
                "benchmarks/",
                "docker/",
                "doc/",
                "examples/",
                ".claude/",
            )
        )
        or "/tests/" in path
        or path in ("CLAUDE.md", "Cargo.lock", "Cargo.toml", "deny.toml")
    ):
        return "archive", ""
    if "/src/" not in path:
        return "retire", ""
    crate, leaf = path.split("/src/")
    leaf = leaf.removesuffix(".rs")
    if crate == "crates/juncture-core":
        dest = {
            "checkpoint": CP + "base/__init__.py",
            "client": SDK + "client.py",
            "store": "libs/checkpoint/langgraph/store/base/__init__.py",
            "tools": PRE + "tool_node.py",
            "prebuilt": PRE + "chat_agent_executor.py",
        }.get(leaf)
        mod = {
            "command": "types",
            "send": "types",
            "config": "_internal/_config",
            "state/channel": "channels/base",
            "state/messages": "graph/message",
            "state/mod": "graph/state",
            "state/trait_": "graph/state",
            "graph/builder": "graph/state",
            "graph/compiled": "graph/state",
            "graph/mod": "graph/__init__",
            "graph/topology": "pregel/_draw",
            "graph/remote": "pregel/remote",
            "interrupt/context": "_internal/_scratchpad",
            "interrupt/mod": "types",
            "node/into_node": "_internal/_runnable",
            "node/mod": "graph/_node",
            "node/trait": "graph/_node",
            "edge/mod": "graph/state",
            "edge/types": "graph/_branch",
            "edge/compiled": "graph/_branch",
            "error": "errors",
            "func/mod": "func/__init__",
            "observability": "callbacks",
            "pregel/context": "_internal/_config",
            "pregel/durability": "types",
            "pregel/loop_": "pregel/_loop",
            "pregel/mod": "pregel/__init__",
            "pregel/protocol": "pregel/protocol",
            "pregel/runner": "pregel/_runner",
            "pregel/scheduler": "pregel/_algo",
            "pregel/types": "pregel/types",
            "runtime": "runtime",
            "stream": "stream/run_stream",
            "subgraph": "pregel/main",
        }.get(leaf)
        if mod:
            dest = CORE + mod + ".py"
    elif crate == "crates/juncture-checkpoint":
        dest = {
            "memory": SAVERS["memory"],
            "sqlite": SAVERS["sqlite"],
            "postgres": SAVERS["postgres"],
            "types": CP + "base/__init__.py",
            "cache": "libs/checkpoint/langgraph/cache/base/__init__.py",
            "serde": CP + "serde/jsonplus.py",
            "error": CP + "base/__init__.py",
        }.get(leaf)
    elif crate == "crates/juncture" and leaf.startswith(("prebuilt/", "tools/")):
        dest = {
            "prebuilt/react": PRE + "chat_agent_executor.py",
            "prebuilt/messages_state": CORE + "graph/message.py",
            "prebuilt/mod": PRE + "__init__.py",
            "tools/transformer": PRE + "_tool_call_transformer.py",
            "tools/validation": PRE + "tool_validator.py",
        }.get(leaf)
        if leaf in (
            "tools/node",
            "tools/condition",
            "tools/interceptor",
            "tools/runtime",
            "tools/error",
        ):
            dest = PRE + "tool_node.py"
    elif crate == "crates/juncture-store":
        dest = "libs/checkpoint/langgraph/store/base/__init__.py"
    elif crate == "crates/juncture-tracing" and leaf in (
        "callback",
        "propagation",
        "spans",
    ):
        dest = CORE + "callbacks.py"
    elif crate == "crates/juncture-derive" and leaf in ("task_attr", "entrypoint_attr"):
        dest = CORE + "func/__init__.py"
    else:
        dest = None
    return ("port", dest) if dest else ("retire", "")


def rule(path):
    if path == "LICENSE":
        return "notice"
    if path in ("Makefile", "README.md", ".github/workflows/ci.yml"):
        return "root"
    if re.fullmatch("libs/[^/]+/pyproject[.]toml", path):
        return "manifest"
    if module_name(path) and not path.startswith("libs/checkpoint-conformance/"):
        return "owner"
    return "frozen"


def layout():
    baseline = tree(ROOT.parent, START)
    target = tree(SOURCE, PIN)
    require(
        (len(baseline), len(target), len(baseline.keys() & target.keys()))
        == (459, 714, 5),
        "Recheck paths at both pins",
    )
    rows = []
    for num, path in enumerate(sorted(target), 1):
        mode, oid = target[path]
        rows.append(
            {
                "id": f"F{num:04}",
                "track": "26",
                "path": path,
                "action": "align" if path in baseline else "add",
                "policy": rule(path),
                "mode": mode,
                "blob": oid,
                "owner": module_name(path),
            }
        )
    for num, path in enumerate(sorted(baseline.keys() - target.keys()), 1):
        policy, owner = disposition(path)
        require(not owner or owner in target, (path, owner))
        mode, oid = baseline[path]
        rows.append(
            {
                "id": f"X{num:04}",
                "track": "30",
                "path": path,
                "action": "remove",
                "policy": policy,
                "mode": mode,
                "blob": oid,
                "owner": owner,
            }
        )
    return rows


def srcspan(lines, start, end):
    a, b = start
    c, d = end
    if a == c:
        return lines[a - 1][b:d].decode()
    return b"".join([lines[a - 1][b:], *lines[a : c - 1], lines[c - 1][:d]]).decode()


def start(node):
    if getattr(node, "decorator_list", None):
        first = node.decorator_list[0]
        return (first.lineno, first.col_offset - 1)
    return (node.lineno, node.col_offset)


def declarations(path, data):
    """All class and module scope bindings, including guards, overloads and explicit imports."""
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        module = ast.parse(data, filename=path)
    lines = data.splitlines(keepends=True)

    def segment(node):
        return srcspan(lines, start(node), (node.end_lineno, node.end_col_offset))

    def visit(block, owner, guard):
        for node in block:
            kind = type(node).__name__
            if isinstance(node, DEFS):
                name = node.name
                header = srcspan(lines, start(node), start(node.body[0])).rstrip()
            elif isinstance(node, (ast.Assign, ast.AnnAssign, ast.AugAssign)):
                names = node.targets if isinstance(node, ast.Assign) else [node.target]
                name = ", ".join(segment(t) for t in names)
                header = segment(node)
            elif isinstance(node, (ast.Import, ast.ImportFrom)):
                prefix = (
                    "from " + "." * node.level + (node.module or "") + " import "
                    if isinstance(node, ast.ImportFrom)
                    else "import "
                )
                for item in node.names:
                    bound = item.asname or (
                        item.name.split(".")[0]
                        if isinstance(node, ast.Import)
                        else item.name
                    )
                    yield (
                        item.lineno,
                        owner + bound,
                        kind,
                        guard,
                        prefix + segment(item),
                    )
                continue
            elif isinstance(node, ast.Delete):
                name = ", ".join(segment(t) for t in node.targets)
                header = segment(node)
            elif isinstance(
                node,
                (
                    ast.If,
                    ast.Try,
                    ast.With,
                    ast.AsyncWith,
                    ast.For,
                    ast.While,
                    ast.TryStar,
                    ast.AsyncFor,
                ),
            ):
                context = (
                    guard
                    + srcspan(lines, start(node), start(node.body[0])).strip()
                    + " "
                )
                yield from visit(node.body, owner, context)
                for handler in getattr(node, "handlers", ()):
                    condition = srcspan(
                        lines, start(handler), start(handler.body[0])
                    ).strip()
                    yield from visit(handler.body, owner, context + condition + " ")
                yield from visit(getattr(node, "orelse", ()), owner, context + "else ")
                yield from visit(
                    getattr(node, "finalbody", ()), owner, context + "finally "
                )
                continue
            elif isinstance(node, ast.Match):
                for case in node.cases:
                    expr = segment(case.pattern) + (
                        f" if {segment(case.guard)}" if case.guard else ""
                    )
                    yield from visit(
                        case.body,
                        owner,
                        guard + f"match {segment(node.subject)} case {expr} ",
                    )
                continue
            elif kind == "TypeAlias":
                name = segment(node.name)
                header = segment(node)
            elif isinstance(
                node,
                (ast.Pass, ast.Expr, ast.Raise, ast.Assert, ast.Break, ast.Continue),
            ):
                continue
            else:
                raise ValueError(f"Unclassified {path}:{node.lineno} {kind}")
            yield start(node)[0], owner + name, kind, guard, header
            if isinstance(node, ast.ClassDef):
                yield from visit(node.body, owner + node.name + ".", guard)

    for line, name, kind, guard, header in visit(module.body, "", ""):
        yield {
            "path": path,
            "line": str(line),
            "module": module_name(path),
            "name": name,
            "kind": kind,
            "guard": json.dumps(guard.strip(), ensure_ascii=False)[1:-1],
            "contract": json.dumps(header, ensure_ascii=False)[1:-1],
        }


def surface(paths):
    rows = []
    modules = set()
    for f in paths:
        path = f["path"]
        if f["action"] == "remove" or not module_name(path):
            continue
        require(f["owner"] not in modules, f)
        modules.add(f["owner"])
        for decl in declarations(path, (SOURCE / path).read_bytes()):
            rows.append(
                dict(id=f"A{len(rows) + 1:05}", track="27", file_id=f["id"], **decl)
            )
    require(len(modules) == 208 and len(rows) == 8766, "Review module ownership")
    return rows


def records():
    paths = layout()
    api = surface(paths)
    native = (ROOT / "inventory/native.tsv").read_bytes()
    require(
        hashlib.sha256(native).hexdigest() == NATIVE_INDEX_DIGEST,
        "Reconcile native baseline via rust_inventory.py",
    )
    old = read("native")
    archived = {r["path"] for r in paths if r["action"] == "remove"}
    for i, r in enumerate(old, 1):
        require(r["id"] == f"N{i:04}" and r["path"] in archived, r)
    require(
        len(old) == 3401 and len({r["crate"] for r in old}) == 8,
        "Native declarations changed",
    )
    print(
        f"{len(paths)} path decisions, {len(api)} Python declarations and imports, {len(old)} Rust declarations"
    )
    return {"layout": paths, "surface": api, "native": old}


def blobs(root, ids):
    """Read immutable blobs in one Git operation. Never follow candidate links or execute its code."""
    unique = list(dict.fromkeys(ids))
    data = io.BytesIO(
        subprocess.check_output(
            ["git", "cat-file", "--batch"],
            cwd=root,
            input="".join(sha + "\n" for sha in unique).encode(),
        )
    )
    result = {}
    for oid in unique:
        tag, kind, size = data.readline().decode().split()
        require(tag == oid and kind == "blob", oid)
        result[oid] = data.read(int(size))
        require(data.read(1) == b"\n", oid)
    return result


def compare_file(path, expected, actual):
    """Return differences detectable without executing either package."""
    policy = rule(path)
    if expected == actual:
        return []
    if policy == "frozen":
        return ["frozen file changed"]
    if policy == "owner" and not any(declarations(path, expected)):
        return ["declaration-free module changed"]
    if policy == "manifest":
        # The same public project, dependencies, scripts and tooling must remain.
        left = tomllib.loads(expected.decode())
        right = tomllib.loads(actual.decode())
        return [
            "manifest table " + k
            for k in sorted(left.keys() | right.keys())
            if left.get(k) != right.get(k)
        ]
    if policy != "owner":
        return [
            f"review changed {policy}"
        ]  # Reviewed separately, never authorize by fingerprint alone.

    def normalized_header(source):
        source = json.loads('"' + source + '"')
        return tokenize.untokenize(
            token
            for token in tokenize.generate_tokens(io.StringIO(source).readline)
            if token.type != tokenize.COMMENT
        ).rstrip()

    def tokens(data):
        return [
            (
                a["name"],
                a["kind"],
                normalized_header(a["guard"]),
                normalized_header(a["contract"]),
            )
            for a in declarations(path, data)
        ]

    left, right = tokens(expected), tokens(actual)
    if left == right:
        return []
    problems = []
    for tag, delta in [
        ("missing", Counter(left) - Counter(right)),
        ("extra", Counter(right) - Counter(left)),
    ]:
        for (name, kind, guard, header), count in delta.items():
            problems.append(f"{tag} x{count} {kind} {name} {guard} {header[:180]}")
    return problems or ["declaration order changed"]


def compare_tree(root, rev="HEAD", only=None):
    require(re.fullmatch("HEAD|[0-9a-f]{40}", rev), "Use HEAD or a full commit ID")
    require(
        root.is_dir()
        and Path(git(root, "rev-parse", "--show-toplevel").decode().strip()).resolve()
        == root.resolve(),
        "Supply the candidate Git root",
    )
    expected = tree(SOURCE, PIN)
    actual = tree(root, rev)
    if only is not None:
        require(
            only in actual or only in expected or only in tree(ROOT.parent, START),
            "Unknown path",
        )
        actual = {k: v for k, v in actual.items() if k == only}
        expected = {k: v for k, v in expected.items() if k == only}
    changes = []
    for path in sorted(expected.keys() - actual.keys()):
        changes.append((path, "missing path"))
    for path in sorted(actual.keys() - expected.keys()):
        changes.append((path, "extra path"))
    common = sorted(actual.keys() & expected.keys())
    changed = [path for path in common if actual[path][1] != expected[path][1]]
    content = blobs(root, [actual[p][1] for p in changed])
    for path in common:
        if actual[path][0] != expected[path][0]:
            changes.append((path, "wrong Git mode, expected " + expected[path][0]))
        if actual[path][1] == expected[path][1]:
            continue
        try:
            issues = compare_file(
                path, (SOURCE / path).read_bytes(), content[actual[path][1]]
            )
        except (SyntaxError, UnicodeError, ValueError) as err:
            issues = [f"cannot compare {err}"]
        changes.extend((path, msg) for msg in issues)
    return changes


def native_paths():
    paths = {"Cargo.toml", "Cargo.lock"}
    for path in tree(SOURCE, PIN):
        if rule(path) == "owner":
            paths.add(path[:-3] + ".rs")
            paths.add("/".join(path.split("/")[:2]) + "/Cargo.toml")
    require(len(paths) == 199, "Review Rust owner projection")
    return paths


def native_input(root, rev="HEAD"):
    """Read only the recorded native parent. A guess from a branch tip is invalid."""
    require(re.fullmatch("HEAD|[0-9a-f]{40}", rev), "Use HEAD or a full commit ID")
    parents = git(root, "show", "-s", "--format=%P", rev).decode().split()
    require(
        len(parents) == 2, "Expected a candidate with an exact second native parent"
    )
    pin = (
        git(root, "show", "-s", "--format=%(trailers:key=Native-Source,valueonly)", rev)
        .decode()
        .split()
    )
    require(
        pin == parents[1:], "Native-Source must name the second parent exactly once"
    )
    return pin[0]


def project_identity(path):
    directory = (SOURCE / path).parent
    data = tomllib.loads((directory / "pyproject.toml").read_text())
    project = data["project"]
    if "version" in project:
        version = project["version"]
    else:
        initializer = directory / data["tool"]["hatch"]["version"]["path"]
        module = ast.parse(initializer.read_bytes())
        version = next(
            ast.literal_eval(stmt.value)
            for stmt in module.body
            if isinstance(stmt, ast.Assign)
            and any(
                isinstance(k, ast.Name) and k.id == "__version__" for k in stmt.targets
            )
        )
    return project["name"], version


def compare_native(root, rev="HEAD"):
    require(re.fullmatch("HEAD|[0-9a-f]{40}", rev), "Use HEAD or a full commit ID")
    actual = tree(root, rev)
    expected = native_paths()
    changes = [
        (path, "missing native path") for path in sorted(expected - actual.keys())
    ]
    changes.extend(
        (path, "extra native path") for path in sorted(actual.keys() - expected)
    )
    common = sorted(actual.keys() & expected)
    files = blobs(root, [actual[p][1] for p in common])
    for path in common:
        mode, oid = actual[path]
        if mode != "100644":
            changes.append((path, "unexpected native Git mode"))
        data = files[oid]
        if not data.strip():
            changes.append((path, "empty source or build input"))
        if path.endswith("Cargo.toml"):
            try:
                doc = tomllib.loads(data.decode())
                if path == "Cargo.toml":
                    desired = sorted(
                        p.removesuffix("/Cargo.toml")
                        for p in expected
                        if p.startswith("libs/") and p.endswith("/Cargo.toml")
                    )
                    if doc["workspace"].get("resolver") != "2":
                        changes.append((path, "wrong Cargo resolver"))
                    if (
                        sorted(doc["workspace"]["members"]) != desired
                        or "package" in doc
                    ):
                        changes.append(
                            (path, "wrong workspace members or extra root package")
                        )
                else:
                    expected_name, version = project_identity(path)
                    package = doc["package"]
                    if package["name"] != expected_name:
                        changes.append(
                            (path, "wrong package name, expected " + expected_name)
                        )
                    if package.get("version") != version:
                        changes.append(
                            (path, "wrong package version, expected " + version)
                        )
                    crate = expected_name.replace("-", "_")
                    if doc.get("lib", {}).get("name", crate) != crate:
                        changes.append((path, "wrong library name, expected " + crate))
                    if doc.get("bin") or doc.get("example"):
                        changes.append((path, "unmatched Cargo entry point"))
            except (ValueError, TypeError, KeyError, UnicodeError) as err:
                changes.append((path, f"invalid Cargo manifest {err}"))
    return changes


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("candidate", type=Path, help="candidate Git repository root")
    parser.add_argument(
        "--rev",
        default="HEAD",
        help="compare an immutable commit, ignoring worktree edits",
    )
    parser.add_argument("--file", help="check a single repository-relative path")
    parser.add_argument(
        "--native",
        action="store_true",
        help="compare the native source revision with the projected file and package names",
    )
    parser.add_argument(
        "--paired",
        action="store_true",
        help="also verify the native input named by the candidate commit and its second parent",
    )
    args = parser.parse_args()
    check_source()
    require(
        not (args.native and args.file), "--native compares the entire paired revision"
    )
    require(
        not (args.paired and (args.native or args.file)),
        "--paired compares both entire revisions",
    )
    if args.native:
        issues = compare_native(args.candidate, args.rev)
    else:
        issues = compare_tree(args.candidate, args.rev, args.file)
    if args.paired:
        sha = native_input(args.candidate, args.rev)
        print(f"Native input {sha}", file=sys.stderr)
        issues.extend(compare_native(args.candidate, sha))
    for path, msg in issues:
        print(path, msg, sep="\t")
    print(
        f"Compared commit {git(args.candidate, 'rev-parse', args.rev).decode().strip()}. {len(issues)} static differences. Build, Rust, runtime and provenance checks still required.",
        file=sys.stderr,
    )
    return 1 if issues else 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError, subprocess.CalledProcessError) as exc:
        sys.exit(f"Identity check failed — {exc}")
