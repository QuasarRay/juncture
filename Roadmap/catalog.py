"""Build the roadmap index using stdlib ASTs and independently collected pytest IDs."""

import ast
import csv
import io
import json
import re
import subprocess
import warnings
from collections import Counter, defaultdict
from functools import lru_cache

from collect import LIBS, ROOT, SOURCE, VERSIONS
from routing import CORE, CP, HINT, SAVERS, SDK, detected, route

SPEC = "libs/checkpoint-conformance/langgraph/checkpoint/conformance/spec/"
BACKENDS = ("memory", "sqlite", "postgres")
CAPS = {
    "put": 17,
    "put_writes": 10,
    "get_tuple": 11,
    "list": 16,
    "delete_thread": 5,
    "delete_for_runs": 7,
    "copy_thread": 8,
    "prune": 8,
    "delta_channel_history": 10,
    "transcript": 51,
}
PY_FIELDS = ["id", "track", "lib", "node", "versions", "marks", "params"]
OTHER_FIELDS = ["id", "track", "lane", "case", "source", "target", "check"]
DEFS = (ast.FunctionDef, ast.AsyncFunctionDef)
MANUAL = {
    "test_invoke_with_all_valid_types": "Static typing only. Follow M01. Keep the upstream skip.",
    "test_nested_tracing": "Follow M02 in a bounded process with the mock session. Keep the upstream skip.",
    "test_langgraph_cloud_integration": "Follow M03 against the separate local deployment on 8123. Keep the upstream skip.",
    "test_delta_channel_benchmark": "Follow M04 and reconcile every D row. Keep the upstream skip.",
}


def require(ok, message):
    if not ok:
        raise ValueError(message)


def tsv(fields, rows):
    stream = io.StringIO()
    writer = csv.DictWriter(
        stream, fieldnames=fields, delimiter="\t", lineterminator="\n"
    )
    writer.writeheader()
    writer.writerows(
        {k: ("-" if v == "" else v) for k, v in row.items()} for row in rows
    )
    return stream.getvalue()


def read(name):
    with (ROOT / "inventory" / (name + ".tsv")).open(newline="") as f:
        return [
            {k: ("" if v == "-" else v) for k, v in r.items()}
            for r in csv.DictReader(f, delimiter="\t")
        ]


def merge_captures(dest, versions=VERSIONS):
    table = defaultdict(list)
    for py in versions:
        for lib in LIBS:
            raw = json.loads((dest / py / (lib + ".json")).read_text())
            require(raw, f"Empty collection for {py} {lib}")
            for node, func, marks, params in raw:
                require(node.partition("[")[0].endswith("::" + func), node)
                key = (lib, node, ",".join(marks), ",".join(params))
                require(py not in table[key], "Duplicate ID " + node)
                table[key].append(py)
    return {k: ",".join(v) for k, v in table.items()}


def build_cases(dest):
    collected = merge_captures(dest)
    rows = []
    for (lib, node, marks, params), versions in sorted(collected.items()):
        group = node.partition("[")[0]
        track, _ = route(lib, group.split("::")[0], group.split("::")[-1])
        rows.append(
            {
                "id": f"P{len(rows) + 1:04}",
                "track": track,
                "lib": lib,
                "node": node,
                "versions": versions,
                "marks": marks,
                "params": params,
            }
        )
    return rows


def compare(dest, rows):
    versions = [v for v in VERSIONS if (dest / v).is_dir()]
    require(versions, "No version folders to compare")
    captured = merge_captures(dest, versions)
    expected = {
        (r["lib"], r["node"], r["marks"], r["params"]): ",".join(
            v for v in versions if v in r["versions"].split(",")
        )
        for r in rows
        if any(v in r["versions"].split(",") for v in versions)
    }
    missing, extra = (
        set(expected.items()) - set(captured.items()),
        set(captured.items()) - set(expected.items()),
    )
    require(
        not missing and not extra,
        f"Drift. {len(missing)} missing {sorted(missing)[:3]} / {len(extra)} new {sorted(extra)[:3]}",
    )
    print("Identical node IDs, markers and parameter names across", ", ".join(versions))


@lru_cache(maxsize=32)
def tree(path):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", SyntaxWarning)
        return ast.parse((SOURCE / path).read_text(), filename=path)


def functions(module, prefix=""):
    for node in module.body:
        if isinstance(node, ast.ClassDef):
            yield from functions(node, prefix + node.name + "::")
        elif isinstance(node, DEFS):
            yield prefix + node.name, node


def start(fn):
    return min(d.lineno for d in [fn, *fn.decorator_list])


def details(path, name):
    return dict(functions(tree(path)))[name]


def checks(fn):
    """Navigation aids. The complete unchanged function remains the contract."""
    points = []
    context = {
        item.context_expr: stmt.end_lineno
        for stmt in ast.walk(fn)
        if isinstance(stmt, (ast.With, ast.AsyncWith))
        for item in stmt.items
    }
    for n in ast.walk(fn):
        if isinstance(n, ast.Assert):
            points.append((n.lineno, n.end_lineno, "assert " + ast.unparse(n.test)))
        elif (
            isinstance(n, ast.Call)
            and isinstance(n.func, ast.Attribute)
            and (
                n.func.attr in {"raises", "warns", "fail", "deprecated_call"}
                or n.func.attr.startswith("assert_")
            )
        ):
            points.append((n.lineno, context.get(n, n.end_lineno), ast.unparse(n)))
    if not points:
        calls = [
            n for n in ast.walk(fn) if isinstance(n, ast.Call) and n.lineno > fn.lineno
        ]
        if calls:
            last = max(calls, key=lambda n: (n.lineno, -n.col_offset))
            points = [(last.lineno, last.end_lineno, "trace " + ast.unparse(last))]
        else:
            points = [
                (fn.lineno, fn.end_lineno, "inspect " + fn.name + " and its fixtures")
            ]
    return sorted(points)


def compact(s, length=140):
    line = " ".join(s.split())
    return line if len(line) <= length else line[: length - 1] + "…"


def imported(path, fn):
    """Focus on direct LangGraph imports used here, keeping aliases."""
    names = {n.id for n in ast.walk(fn) if isinstance(n, ast.Name)}
    used = []
    for imp in [*tree(path).body, *ast.walk(fn)]:
        if isinstance(imp, ast.ImportFrom) and (imp.module or "").startswith(
            "langgraph"
        ):
            for n in imp.names:
                if (n.asname or n.name) in names:
                    used.append(imp.module + "." + n.name)
    return list(dict.fromkeys(used))


def group_key(r):
    return r["lib"], r["node"].partition("[")[0]


def verify_cases(rows):
    groups, ignored, indexes = set(), [], set()
    for lib in LIBS:
        root = SOURCE / "libs" / lib
        for file in sorted((root / "tests").rglob("*.py")):
            path = str(file.relative_to(root))
            for name, fn in functions(tree(str(file.relative_to(SOURCE)))):
                if not fn.name.startswith("test"):
                    continue
                key = lib, path + "::" + name
                if any(
                    ast.unparse(d).startswith("pytest.fixture")
                    for d in fn.decorator_list
                ):
                    ignored.append(key)
                    continue
                require(key not in groups, f"Shadowed test {key}")
                groups.add(key)
    require(
        set(ignored)
        == {
            ("checkpoint-postgres", "tests/test_" + p + ".py::test_data")
            for p in ("sync", "async")
        },
        f"Unexpected fixtures {ignored}",
    )
    found = {group_key(r) for r in rows}
    require(groups == found, f"Unmapped source or node {groups ^ found}")
    require(len(groups) == 3359 and len(rows) == 8976, "Inventory total changed")
    for num, r in enumerate(rows, 1):
        key = (r["lib"], r["node"])
        require(key not in indexes and r["id"] == f"P{num:04}", str(key))
        indexes.add(key)
        lib, group = group_key(r)
        track, target = route(lib, group.split("::")[0], group.split("::")[-1])
        require(r["track"] == track and track in HINT, r["id"])
        require((SOURCE / target).is_file(), target)
        require(set(r["versions"].split(",")) <= set(VERSIONS), r["id"])
    counts = [sum(v in r["versions"].split(",") for r in rows) for v in VERSIONS]
    require(counts == [8976, 8976, 8976, 8974], counts)
    require(
        {r["node"].split("::")[-1] for r in rows if "skip" in r["marks"].split(",")}
        == MANUAL.keys(),
        "Review manual cases",
    )
    print(
        len(groups),
        "pytest definitions,",
        len(rows),
        "distinct items,",
        counts,
        "by Python version",
    )


def conform():
    cases = []
    validate = tree(SPEC + "../validate.py")
    runners = next(
        n.value
        for n in validate.body
        if isinstance(n, ast.Assign) and n.targets[0].id == "_RUNNERS"
    )
    require([k.attr.lower() for k in runners.keys] == list(CAPS), "Runner list changed")
    require(
        [v.id for v in runners.values] == ["run_" + c + "_tests" for c in CAPS],
        "Runner bindings changed",
    )
    for cap, expected in CAPS.items():
        path = SPEC + "test_" + cap + ".py"
        module = tree(path)
        tests = {name: fn for name, fn in functions(module) if name.startswith("test_")}
        registry = next(
            n.value
            for n in module.body
            if isinstance(n, ast.Assign)
            and ast.unparse(n.targets[0]) == "ALL_" + cap.upper() + "_TESTS"
        )
        listed = [i.id for i in registry.elts if isinstance(i, ast.Name)]
        require(set(listed) == set(tests) and len(listed) == len(tests), path)
        items = []
        if cap == "transcript":
            file = SPEC + "transcript_cases.json"
            data = (SOURCE / file).read_text()
            require(
                "_case_test(case) for case in CASES" in ast.unparse(registry),
                "Generator changed",
            )
            for case in json.loads(data):
                line = (
                    data[: data.index('"name": "' + case["name"] + '"')].count("\n") + 1
                )
                last = case["steps"][-1]
                outcome = {k: v for k, v in last.items() if k.startswith("expect")}
                items.append(
                    (
                        "test_" + case["name"],
                        f"{file}:{line}",
                        f"Replay all {len(case['steps'])} steps with fresh IDs. Final expectations {json.dumps(outcome)}",
                    )
                )
        for name in listed:
            fn = tests[name]
            obs = checks(fn)
            items.append(
                (
                    name,
                    f"{path}:{start(fn)}-{fn.end_lineno}",
                    compact(ast.get_docstring(fn) or name)
                    + " | "
                    + compact(obs[-1][2], 180),
                )
            )
        require(len(items) == expected and len({t[0] for t in items}) == expected, cap)
        for name, loc, text in items:
            for saver in BACKENDS:
                cases.append(
                    {
                        "id": f"C{len(cases) + 1:03}",
                        "track": "07",
                        "lane": saver,
                        "case": cap + "::" + name,
                        "source": loc,
                        "target": SAVERS[saver],
                        "check": (
                            "Product callback. "
                            if detected(saver, cap)
                            else "Product must leave this capability undetected. Check inherited behavior, then run this case only in the isolated extended harness. "
                        )
                        + text,
                    }
                )
    return cases


def snapshots(rows):
    lookup = {(r["lib"], r["node"]): r["id"] for r in rows}
    out = []
    for f in sorted((SOURCE / "libs").glob("*/tests/__snapshots__/*.ambr")):
        lib = f.parents[2].name
        for i, line in enumerate(f.read_text().splitlines(), 1):
            if line.startswith("# name: "):
                name = line[8:]
                node = "tests/" + f.stem + ".py::" + re.sub(r"\.\d+$", "", name)
                out.append(
                    {
                        "id": lookup[lib, node],
                        "snapshot": f"{f.relative_to(SOURCE)}:{i}",
                        "name": name,
                    }
                )
    require(
        len(out) == 74 and len({r["id"] for r in out}) == 45,
        "Snapshot inventory changed",
    )
    return out


def supplement():
    result = []
    counts = Counter()

    def add(prefix, track, lane, name, loc, target, check):
        counts[prefix] += 1
        result.append(
            {
                "id": f"{prefix}{counts[prefix]:03}",
                "track": track,
                "lane": lane,
                "case": name,
                "source": loc,
                "target": target,
                "check": check,
            }
        )

    for f in sorted((SOURCE / "libs/sdk-py/integration/scripts").glob("test_*.py")):
        path = str(f.relative_to(SOURCE))
        main = details(path, "main")
        for action in ("run_async", "run_sync"):
            fn = details(path, action)
            require(action + "()" in ast.unparse(main), path)
            add(
                "S",
                "24",
                "program",
                f.stem + "::" + action,
                f"{path}:{fn.lineno}-{fn.end_lineno}",
                SDK + "stream/__init__.py",
                "Run the entire script. Verify this half and its cleanup. "
                + compact(checks(fn)[-1][2]),
            )
    js_tests = subprocess.check_output(
        ["git", "ls-files", "libs/*.test.ts"], cwd=SOURCE, text=True
    )
    for path in sorted(js_tests.splitlines()):
        f = SOURCE / path
        data = f.read_text()
        for m in re.finditer(r'\bit\("([^"]+)"', data):
            lane = "jest-int" if ".int." in f.name else "jest"
            check = (
                "Expect an object with a nonempty messages array and last content containing hi in lowercase."
                if lane == "jest-int"
                else "Expect route({ messages: [] }) to return callModel. This is a pure fixture check."
            )
            add(
                "J",
                "24",
                lane,
                m[1],
                str(f.relative_to(SOURCE))
                + ":"
                + str(data.count("\n", 0, m.start()) + 1),
                "libs/cli/js-examples/src/agent/graph.ts",
                check,
            )
    wf = ".github/workflows/_integration_test.yml"
    text = (SOURCE / wf).read_text()
    examples = dict(
        a="examples",
        b="examples/graphs",
        c="examples/graphs_reqs_a",
        d="examples/graphs_reqs_b",
        e="js-examples",
        f="js-monorepo-example",
        g="python-monorepo-example",
        h="examples/graph_prerelease_reqs",
        i="examples/graph_prerelease_reqs_fail",
        **{
            "uv-simple": "uv-examples/simple",
            "uv-monorepo": "uv-examples/monorepo/apps/agent",
        },
    )
    require(
        set(re.findall(r"langgraph-test-([a-z-]+)", text)) == set(examples),
        "CLI matrix changed",
    )
    for py in ("3.11", "3.14"):
        for example, cwd in examples.items():
            tag = "langgraph-test-" + example
            location = wf + ":" + str(text[: text.index(tag)].count("\n") + 1)
            config = " -c apps/agent/langgraph.json" if example in ("f", "g") else ""
            args = (
                ' --build-command "yarn run turbo build" --install-command "yarn install"'
                if example == "f"
                else ""
            )
            check = "Exit 0. Verify the fresh tag and candidate CLI identity."
            if example == "i":
                check = "Retain exit code. CI accepts 0 or 1. Diagnose the intended prerelease resolution failure and reject unrelated errors."
            add(
                "W",
                "24",
                "build-" + py,
                tag,
                location,
                "libs/cli/" + cwd,
                "langgraph build -t " + tag + config + args + " | " + check,
            )
            if example not in ("e", "f", "i"):
                add(
                    "W",
                    "24",
                    "service-" + py,
                    tag,
                    ".github/scripts/run_langgraph_cli_test.py:19",
                    "libs/cli/" + cwd,
                    'timeout --kill-after=30 300 python "$UP/.github/scripts/run_langgraph_cli_test.py" -t '
                    + tag
                    + config
                    + " | Require HTTP 200 on /ok and teardown."
                    + (
                        " Check each exact dependency pin in the image."
                        if example == "h"
                        else ""
                    ),
                )
    path = "libs/langgraph/bench/__main__.py"
    objects = {
        n.targets[0].id: n.value for n in tree(path).body if isinstance(n, ast.Assign)
    }
    for expr in objects["benchmarks"].elts:
        for suffix in ("", "_sync"):
            if (
                suffix
                and isinstance(expr.elts[2], ast.Constant)
                and expr.elts[2].value is None
            ):
                continue
            add(
                "B",
                "25",
                "pyperf",
                expr.elts[0].value + suffix,
                path + ":" + str(expr.lineno),
                CORE + "pregel/_loop.py",
                "Check one named result, correct graph size and sync or async path. Record samples.",
            )
    for expr in objects["compilation_benchmarks"].elts:
        add(
            "B",
            "25",
            "pyperf",
            expr.elts[0].value + "_compilation",
            path + ":" + str(expr.lineno),
            CORE + "graph/state.py",
            "Require the named compile measurement on the declared builder.",
        )
    for node in tree(path).body:
        if (
            isinstance(node, ast.Expr)
            and isinstance(node.value, ast.Call)
            and ast.unparse(node.value.func) == "r.bench_func"
        ):
            add(
                "B",
                "25",
                "pyperf",
                node.value.args[0].value,
                path + ":" + str(node.lineno),
                CP + "serde/jsonplus.py",
                "Check one allowlist result and deterministic membership before timing.",
            )
    for name in ast.literal_eval(objects["GRAPHS_FOR_1st_EVENT_LATENCY"]):
        for suffix in ("", "_sync"):
            add(
                "L",
                "25",
                "supplemental",
                name + "_first_event_latency" + suffix,
                path + ":478",
                CORE + "stream/run_stream.py",
                "Check registry first. If absent, time the named helper separately and record early close.",
            )
    path = "libs/langgraph/tests/test_delta_channel_benchmark.py"
    module = tree(path)
    scenarios = next(
        n.value
        for n in module.body
        if isinstance(n, ast.AnnAssign) and n.target.id == "SCENARIOS"
    )
    turns = next(
        n.value
        for n in module.body
        if isinstance(n, ast.Assign) and n.targets[0].id == "TURN_COUNTS"
    )
    for saver in ("InMemory", "Postgres"):
        for scenario in scenarios.elts:
            for count in ast.literal_eval(turns):
                add(
                    "D",
                    "12",
                    saver,
                    scenario.elts[0].value + f" / {count} turns",
                    path + ":" + str(scenario.lineno),
                    SAVERS["memory"]
                    if saver == "InMemory"
                    else SAVERS["postgres"].replace("aio.py", "__init__.py"),
                    "M04. Verify write/read time, storage and heap for frequencies "
                    + ast.unparse(scenario.elts[1])
                    + ".",
                )
    for lib in LIBS:
        add(
            "R",
            "25",
            "wheel",
            lib,
            ".github/workflows/release.yml:142",
            "libs/" + lib,
            "Use a fresh 3.11 wheel environment. Check imports before and after test dependencies and rerun this library.",
        )
    for file in sorted((SOURCE / "libs").glob("*/langgraph/**/*.py")):
        data = file.read_text()
        if ">>>" not in data:
            continue
        path = str(file.relative_to(SOURCE))
        for node in ast.walk(tree(path)):
            if isinstance(node, (*DEFS, ast.ClassDef, ast.Module)) and ">>>" in (
                ast.get_docstring(node) or ""
            ):
                value = node.body[0]
                add(
                    "E",
                    "25",
                    "doc example",
                    getattr(node, "name", "module"),
                    f"{path}:{value.lineno}-{value.end_lineno}",
                    path,
                    "Review one docstring. Reproduce its examples in isolation, logging any transcription fixes separately.",
                )
    require(
        dict(counts)
        == {"J": 2, "S": 24, "W": 38, "B": 61, "L": 4, "D": 20, "R": 8, "E": 11},
        counts,
    )
    print("Supplemental inventory", dict(counts))
    return result


def source_index(rows):
    # Inspect the entire pinned tree, not just files matching pytest's glob.
    tracked = (
        subprocess.check_output(["git", "ls-files", "-z"], cwd=SOURCE)
        .decode()
        .split("\0")[:-1]
    )
    require(len(tracked) == 714, "Re-evaluate tree inventory")
    cases = defaultdict(list)
    for r in rows:
        path = "libs/" + r["lib"] + "/" + r["node"].split("::")[0]
        cases[path].append(r)
    imports = defaultdict(set)
    sources = []
    mods = {}
    for path in tracked:
        if path.startswith("libs/") and path.endswith(".py"):
            sub = path.split("/", 2)[-1]
            if sub.startswith("langgraph"):
                mods[sub[:-3].removesuffix("/__init__").replace("/", ".")] = path
    for path in tracked:
        kind = "other"
        if path in cases:
            kind = "pytest"
        elif path.startswith(SPEC) and ("/test_" in path or path.endswith(".json")):
            kind = "conformance"
        elif "/integration/scripts/test_" in path:
            kind = "program"
        elif path.endswith(".test.ts"):
            kind = "jest"
        elif path.endswith(".ambr"):
            kind = "snapshot"
        elif (
            "/tests/" in path
            or "/integration/" in path
            or "/examples" in path
            or "-example/" in path
        ):
            kind = "fixture"
        elif "/bench/" in path:
            kind = "benchmark"
        elif path.startswith(".github/") or path.endswith(
            ("Makefile", "pyproject.toml", "package.json", "uv.lock")
        ):
            kind = "automation"
        elif path.endswith(".ipynb"):
            kind = "notebook"
        if path.endswith(".py"):
            mod = tree(path)
            names = [name for name, fn in functions(mod) if fn.name.startswith("test")]
            require(
                not names
                or kind in ("pytest", "conformance")
                or path == ".github/scripts/run_langgraph_cli_test.py",
                f"Unclassified test {path} {names}",
            )
            if (
                kind
                in (
                    "pytest",
                    "program",
                    "fixture",
                    "conformance",
                    "benchmark",
                    "automation",
                )
                or "/conformance/" in path
            ):
                for n in ast.walk(mod):
                    if isinstance(n, (ast.Import, ast.ImportFrom)):
                        for alias in n.names:
                            module, symbol = (
                                (n.module or "", alias.name)
                                if isinstance(n, ast.ImportFrom)
                                else (alias.name, "")
                            )
                            if (
                                module.startswith(
                                    ("langgraph.", "langgraph_sdk", "langgraph_cli")
                                )
                                or module == "langgraph"
                            ):
                                imports[(module, symbol)].add(
                                    path + ":" + str(n.lineno)
                                )
        if path.endswith((".js", ".ts", ".tsx", ".jsx")) and kind != "jest":
            require(
                not re.search(
                    r"^\s*(it|test|describe)\s*\(",
                    (SOURCE / path).read_text(),
                    re.MULTILINE,
                ),
                path,
            )
        if path.endswith(".ipynb"):
            for cell in json.loads((SOURCE / path).read_text())["cells"]:
                if cell["cell_type"] == "code":
                    require(
                        not re.search(
                            r"^\s*(?:async )?def test|^\s*class Test|\bpytest\b",
                            "".join(cell["source"]),
                            re.MULTILINE,
                        ),
                        path,
                    )
        items = cases[path]
        sources.append(
            {
                "file": path,
                "role": kind,
                "definitions": len(set(map(group_key, items))),
                "items": len(items),
                "first": items[0]["id"] if items else "",
                "last": items[-1]["id"] if items else "",
            }
        )
    require(
        sum(s["role"] == "pytest" for s in sources) == 182,
        "Unexpected pytest module count",
    )
    api = []
    for (module, symbol), uses in sorted(imports.items()):
        ref = mods.get(module + "." + symbol, mods.get(module))
        if ref is None:
            prefix = module.replace(".", "/") + "/"
            require(
                any(p.split("/", 2)[-1].startswith(prefix) for p in tracked),
                (module, symbol),
            )
            ref = "namespace/" + prefix
        action = (
            "harness"
            if module.startswith("langgraph.checkpoint.conformance")
            else "bind"
        )
        api.append(
            {
                "id": f"I{len(api) + 1:03}",
                "action": action,
                "module": module,
                "symbol": symbol,
                "reference": ref,
                "consumers": " ".join(sorted(uses)),
            }
        )
    require(
        len(api) == 567 and sum(row["action"] == "harness" for row in api) == 27,
        "Review import coverage",
    )
    return sources, api


def steps():
    text = (ROOT / "STEPS.md").read_text()
    titles, prompts, lines = {}, {}, {}
    for line in text.splitlines():
        if match := re.match(r"^## (\d\d) (.+)", line):
            number, title = match.groups()
            titles[number] = title
        if line.startswith("Requires "):
            lines[number] = line
        if match := re.match(r"^- \[[ xX]\] \*\*(\d\d\.\d+)\*\* (.+)", line):
            key, task = match.groups()
            require(key.startswith(number + ".") and key not in prompts, key)
            prompts[key] = task
    require(
        len(prompts) == 243 and set(lines) == set(titles) and len(lines) == 31,
        "Step mismatch",
    )
    return titles, prompts, lines


def code(text):
    fence = "`" * (1 + max([len(m) for m in re.findall(r"`+", text)] + [0]))
    pad = " " if text.startswith(chr(96)) or text.endswith(chr(96)) else ""
    return fence + pad + text + pad + fence


def describe(row):
    lib, key = group_key(row)
    file, func = key.split("::", 1)
    path = "libs/" + lib + "/" + file
    fn = details(path, func)
    track, target = route(lib, file, fn.name)
    return path, func, fn, track, target


def ranges(rows):
    return rows[0]["id"] if len(rows) == 1 else rows[0]["id"] + "–" + rows[-1]["id"]


def books(rows, other, snaps):
    titles, _, _ = steps()
    by_track = defaultdict(list)
    count = Counter()
    groups = defaultdict(list)
    for r in rows:
        groups[group_key(r)].append(r)
    snap = defaultdict(list)
    for s in snaps:
        snap[s["id"]].append(s["snapshot"].split(":")[-1])
    for block in groups.values():
        r = block[0]
        path, func, fn, track, target = describe(r)
        require(
            int(block[-1]["id"][1:]) - int(r["id"][1:]) + 1 == len(block),
            str(block[:2]),
        )
        obs = checks(fn)
        used = imported(path, fn)
        mark = MANUAL.get(fn.name, "")
        out = by_track[track]
        count[track] += len(block)
        out.append(f"### {ranges(block)} · {code(func)}\n")
        out.append(
            f"Read {code(path + ':' + str(start(fn)) + '-' + str(fn.end_lineno))}. Start in {code(target)}."
        )
        if used:
            out.append("Trace " + ", ".join(code(n) for n in used[:4]) + ".")
        if r["params"]:
            out.append("Vary " + code(r["params"]) + " one ID at a time.")
        if mark:
            out.append(mark)
        shots = [
            x["id"] + " @ " + ",".join(snap[x["id"]]) for x in block if x["id"] in snap
        ]
        if shots:
            out.append("Frozen snapshot lines " + code(" / ".join(shots)) + ".")
        out.append("")
        if len(obs) > 1:
            out.append(
                f"Start at L{obs[0][0]} with {code(compact(obs[0][2], 120))}. "
                f"Check through L{obs[-1][0]} with {code(compact(obs[-1][2], 120))}."
            )
        else:
            out.append(f"Check L{obs[0][0]} with {code(compact(obs[0][2], 170))}.")
        out.append(
            f"{'Open this point with' if len(obs) == 1 else 'Choose from ' + str(len(obs)) + ' points with'} `python3 Roadmap/guide.py show {r['id']} --point 1`.\n"
        )
    for r in other:
        track = r["track"]
        count[track] += 1
        by_track[track].extend(
            [
                f"### {r['id']} · {code(r['case'])} · {r['lane']}\n",
                "Read " + code(r["source"]) + ". Inspect " + code(r["target"]) + ".",
                "Check " + code(r["check"]) + ".\n",
            ]
        )
    links = [
        "# Prompt packs\n",
        (
            "Use the ID column in the [pytest table](inventory/pytest.tsv) or [separate runners](inventory/other.tsv). "
            "Each ID is one assignment. Run `python3 Roadmap/guide.py show ID` from the control checkout. "
            "Start with [the execution order](README.md). See the [foundation prompts](STEPS.md), [identity rules](IDENTITY.md), [path decisions](inventory/layout.tsv), [declarations](inventory/surface.tsv), [Rust migration](inventory/native.tsv) and [imports](inventory/imports.tsv).\n"
        ),
        "| Track | Pytest IDs | Other IDs |",
        "| --- | ---: | ---: |",
    ]
    files = {}
    for t, title in titles.items():
        key = f"packs/{t}.md"
        if t not in by_track:
            continue
        header = [
            f"# {t} · {title}\n",
            "[All packs](../PACKS.md) · [Foundations](../STEPS.md) · [Procedure](../RUNBOOK.md)\n",
            (
                "Use one ID at a time. A range expands into separate prompts, one per exact parameter set. "
                "Copy the full assignment using `python3 Roadmap/guide.py show ID` in the control checkout. Follow [the identity rules](../IDENTITY.md). Match the exact path under libs and its native projection. Treat fixtures as read-only. "
                "An excerpt is a navigation aid. Keep the entire fixture and all assertions unchanged.\n"
            ),
            HINT.get(
                t,
                "Compare one measurement or release artifact against its matched reference.",
            )
            + "\n",
            (
                "For a failing item, reproduce it, isolate one mismatched observation, add a local regression, "
                "change the smallest responsible implementation and rerun the original. Record the binary identity and outcome. "
                "A blocked prerequisite stays open. Do not edit the oracle, marks or snapshots.\n"
            ),
        ]
        files[key] = "\n".join(header + by_track[t])
        n = sum(1 for r in rows if r["track"] == t)
        links.append(f"| [{t} · {title}]({key}) | {n} | {count[t] - n} |")
    files["PACKS.md"] = "\n".join(links) + "\n"
    return files


def artifacts(rows):
    verify_cases(rows)
    from identity import records as identity_records

    identity_rows = identity_records()
    other = conform() + supplement()
    for r in other:
        require((SOURCE / r["target"]).exists(), r)
    require(
        Counter(
            r["lane"]
            for r in other
            if r["id"].startswith("C") and detected(r["lane"], r["case"].split("::")[0])
        )
        == {"memory": 120, "sqlite": 69, "postgres": 77},
        "Review detected capabilities",
    )
    snaps = snapshots(rows)
    sources, imports = source_index(rows)
    files = books(rows, other, snaps)
    for name, fields, records in [
        ("pytest", PY_FIELDS, rows),
        ("other", OTHER_FIELDS, other),
        ("snapshots", list(snaps[0]), snaps),
        ("sources", list(sources[0]), sources),
        ("imports", list(imports[0]), imports),
    ]:
        files[f"inventory/{name}.tsv"] = tsv(fields, records)
    identity_ids = []
    for name, batch in identity_rows.items():
        identity_ids.extend(r["id"] for r in batch)
        files[f"inventory/{name}.tsv"] = tsv(list(batch[0]), batch)
    ids = {i["id"] for i in rows + other + imports}
    require(len(ids) == len(rows + other + imports), "Duplicate assignment")
    print(
        len(sources),
        "files,",
        len(imports),
        "imports,",
        len(snaps),
        "snapshots,",
        len(other),
        "non-pytest rows",
    )
    todo = identity_ids + list(ids) + list(steps()[1])
    require(len(todo) == len(set(todo)) == 23718, "Assignment coverage changed")
    print(len(todo), "assignable IDs including engineering steps")
    return files
