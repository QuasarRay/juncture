"""Read or audit the Juncture roadmap. No candidate code or tests are run."""

import argparse
import ast
import hashlib
import io
import json
import re
import sys
from collections import defaultdict
from contextlib import redirect_stdout
from functools import lru_cache
from pathlib import Path

from catalog import (
    MANUAL,
    ROOT,
    SOURCE,
    VERSIONS,
    artifacts,
    build_cases,
    checks,
    compact,
    compare,
    describe,
    details,
    imported,
    read,
    require,
    steps,
)
from collect import check_source
from identity import FILES
from identity_prompts import links, show_declaration, show_file, show_native
from routing import HINT, detected


def load():
    titles, prompts, lines = steps()
    index = {k: {"id": k, "track": k[:2], "case": v} for k, v in prompts.items()}
    for name in ("pytest", "imports", "other", *FILES):
        for row in read(name):
            require(row["id"] not in index, row["id"])
            index[row["id"]] = row
    return titles, lines, index


def label(r):
    if "file_id" in r:
        return (
            r["module"]
            + "."
            + r["name"]
            + " "
            + r["kind"]
            + " "
            + r["path"]
            + ":"
            + r["line"]
        )
    if "crate" in r:
        return r["name"] + " " + r["path"] + ":" + r["line"]
    if "policy" in r:
        return r["action"] + " " + r["path"] + " " + r["policy"] + " " + r["owner"]
    if "node" in r:
        return r["lib"] + "/" + r["node"]
    if "module" in r:
        return r["action"] + " " + r["module"] + " " + r["symbol"]
    return r.get("lane", "") + " " + r["case"]


def surroundings(r):
    """Call out hazards that are easy to miss in a single-test context."""
    node = r["node"]
    lib = r["lib"]
    if lib in ("langgraph", "prebuilt"):
        yield "Set NO_DOCKER=false and LANGGRAPH_TEST_FAST=0 before importing fixtures. Follow the service matrix."
    if lib == "checkpoint-postgres" or "postgres" in node or "prune_postgres" in node:
        yield "Use only the disposable PostgreSQL fixture. Match connection, pool or pipeline and server version."
    if "redis" in node:
        yield "Dedicated disposable Redis only. Some fixtures flush DB 0."
    if lib in ("checkpoint-sqlite", "checkpoint-postgres"):
        yield "Install matching core dependencies. An importorskip outcome leaves this open."
    if "/integration/" in node:
        yield "Use the licensed SDK stack and verify /ok and candidate worker identity first. This lane needs -m integration."
    if lib == "cli":
        yield (
            "Require the real template HEAD response. Record unavailable network as blocked."
            if "/integration_tests/" in node
            else "Keep the provided CLI doubles, isolated cwd and analytics opt-out. Never deploy."
        )
    if "skipif" in r["marks"]:
        yield "Read the skipif condition in the source. Require an actual execution on an applicable interpreter."
    if "test_pregel." in node or "test_pregel_async." in node:
        yield "Also repeat under LANGGRAPH_STRICT_MSGPACK=true on 3.13 for the final gate."


def show_pytest(r, py, point, apis, snapshots):
    require(py in r["versions"].split(","), "Available on " + r["versions"])
    path, _, fn, track, target = describe(r)
    key = r["id"]
    print(
        f"\nRead ../langgraph/{path}:{min([fn.lineno] + [d.lineno for d in fn.decorator_list])}-{fn.end_lineno}."
    )
    print(
        f"Use this exact node in staged libs/{r['lib']} on Python {py}\n  {r['node']}"
    )
    if r["params"]:
        print("Fixture and decorator dimensions in collection order —", r["params"])
    args = [a.arg for a in fn.args.args if a.arg not in ("self", "cls")]
    if args:
        print("Read the definitions for", ", ".join(args), "and any autouse fixtures.")
    for msg in surroundings(r):
        print(msg)
    for s in snapshots.get(key, []):
        print("Compare frozen ../langgraph/" + s["snapshot"], s["name"])
    print(
        "\nStart at",
        target,
        "and its exact Rust projection. Check the first differing layer.",
    )
    for symbol in imported(path, fn)[:8]:
        if symbol in apis:
            api = apis[symbol]
            print(" ", api["id"], symbol, "in ../langgraph/" + api["reference"])
    print(HINT[track])
    points = checks(fn)
    if point is not None:
        require(1 <= point <= len(points), f"Choose --point 1 through {len(points)}")
        line, end, _ = points[point - 1]
        print(
            f"\nFocus only on point {point}/{len(points)}, source lines {line}–{end}."
        )
        source = (SOURCE / path).read_text().splitlines()
        for num in range(max(fn.lineno, line - 2), min(end, line + 18) + 1):
            print(f"  {num:5}  {source[num - 1]}")
        if end > line + 18:
            print(f"Continue reading through line {end} in the source.")
    else:
        print(
            "\nObservation index. Choose the first mismatch. Each point can be assigned with --point N."
        )
        for i, (line, _, expr) in enumerate(points, 1):
            print(f"  {i}. L{line}  {compact(expr, 160)}")
    if fn.name in MANUAL:
        companion = [
            line.split("|")[2:4]
            for line in (ROOT / "RUNBOOK.md").read_text().splitlines()
            if line.startswith("| M0") and f" · {key} |" in line
        ]
        require(len(companion) == 1, f"Missing or duplicate manual check for {key}")
        print(
            "\n" + MANUAL[fn.name],
            "Preserve the skipped result and record separate evidence per RUNBOOK.",
        )
        print("Use the staged core environment on Python 3.12.")
        for field in companion[0]:
            print(field.strip())
        return
    print(f"""
1. With the track 00 harness ready, run in the control checkout
   python3 parity/run.py --side oracle --python {py} --id {key}
   python3 parity/run.py --side candidate --python {py} --id {key}
2. If the item already passes with valid provenance, retain evidence and avoid a speculative edit. For one observed mismatch add or reuse a regression named parity_{key.lower()} in the owning Rust test target or parity/tests/test_{key.lower()}.py for binding-only behavior. Show the failing assertion first. Fix just its cause. Rebuild the affected wheel. Keep user code, fixtures, clocks, marks and snapshots intact.
3. Repeat the candidate command, then the same file via --file {r["lib"]}/{r["node"].split("::")[0]} in place of --id {key}. Expect one selected item for the first command. Check setup, call, teardown and candidate provenance. For a partial fix record the next failing line. Only the complete passing item closes this row.""")


def show_import(r):
    statement = (
        f"from {r['module']} import {r['symbol']}"
        if r["symbol"]
        else "import " + r["module"]
    )
    print(
        "\nRead ../langgraph/"
        + r["reference"]
        + " and one consumer at "
        + r["consumers"].split()[0]
        + "."
    )
    if r["action"] == "harness":
        print(
            "Preserve this unchanged conformance import. Verify it resolves inside the pinned runner and that its saver comes from the candidate."
        )
    else:
        print(
            "Use the identical owner path",
            r["reference"],
            links()[0][r["reference"]]["id"],
        )
        print(
            "Implement or expose just this symbol. Check the original module, re-export identity, type, defaults and introspected signature where applicable. Delegate runtime behavior to Rust. Never install a placeholder or import the reference implementation."
        )
    print(
        "In isolated oracle and candidate wheel environments from an empty directory run"
    )
    print(
        f'  python -I -c "{statement}; import {r["module"]} as owner; print(owner.__file__)"'
    )
    print(
        "Compare the exported object with the consumer’s use. Verify expected file origin and a real call or value assertion. Run that consumer after installation. Keep every other unresolved import open."
    )


def show_other(r):
    key, lane = r["id"], r["lane"]
    source = r["source"].split(":")[0]
    print(f"\nRead ../langgraph/{r['source']}. Lane {lane}.")
    print(
        ("Use the staged working directory " if key[0] == "W" else "Inspect ")
        + r["target"]
        + "."
    )
    if key[0] == "W":
        command, check = r["check"].split(" | ", 1)
        print("  " + command)
        print(check)
    else:
        print(r["check"])
    if key[0] == "C":
        cap, case = r["case"].split("::")
        if source.endswith(".json"):
            item = next(
                k
                for k in json.loads((SOURCE / source).read_text())
                if "test_" + k["name"] == case
            )
            for i, step in enumerate(item["steps"], 1):
                print(f"  Step {i}", json.dumps(step, ensure_ascii=False))
        else:
            for n, _, expr in checks(details(source, case)):
                print(f"  L{n}", compact(expr, 160))
        print(
            "Release gate on all four CPython versions. Repeat PostgreSQL rows on 15 and 16."
        )
        live = detected(lane, cap)
        if live:
            print(
                "Exercise the unmodified product saver. Require this callback once, a passing result and a matching detected capability on the oracle."
            )
        else:
            print(
                "The original product leaves this method inherited. Verify equal method ownership, behavior, detected=False, passed=None and zero product callbacks for this capability. Any new override fails identity. Execute the full case separately with the test-only extension from 07.4–07.9. Its results cannot count as product passes."
            )
        profile = "product" if live else "extended"
        print(f"""Use 07.1 with a fresh disposable {lane} saver. Preserve the registry and run in the control checkout
  python3 parity/conformance.py --backend {lane} --profile {profile} --case {cap}::{case}
Add one regression for the earliest mismatch. Fix that operation only in its designated profile. Rerun, then reconcile both reports
  python3 parity/conformance.py --backend {lane} --profile product --all
  python3 parity/conformance.py --backend {lane} --profile extended --all
Require complete per-profile callback multisets and no leakage of test-only code into the product.""")
    elif key[0] == "S":
        print(
            "Use the isolated SDK stack and 3.13 candidate client. From staged libs/sdk-py run"
        )
        print("  python " + source.split("libs/sdk-py/")[-1])
        print(
            "Observe this half in the unchanged program. Require both halves and exit 0 before closing the script."
        )
    elif key[0] == "J":
        print("From staged libs/cli/js-examples run")
        print(
            "  node --experimental-vm-modules node_modules/jest/bin/jest.js --runInBand --runTestsByPath tests/"
            + source.split("/")[-1]
            + " --json"
        )
        print(
            "Require the named test exactly once. Check module resolution in the staged install."
        )
    elif key[0] == "W":
        print(
            "Use the disposable runner on Python "
            + lane.split("-")[-1]
            + ". Check matching build before service. Follow RUNBOOK credentials and teardown rules. Do not publish images."
        )
        print(
            "Prove Juncture CLI identity. Preserve the example dependency pins. Do not credit this image as a Juncture graph execution."
        )
    elif key[0] in "BDL":
        print(
            "Follow RUNBOOK measurements. Use the same input and runner on both sides. Check this named output and log its actual metrics independently."
        )
        if key[0] == "D":
            print("  python tests/test_delta_channel_benchmark.py")
        elif key[0] == "B":
            print("  python -m bench -o out/benchmark.json --fast")
    else:
        print(
            "Follow the wheel or example check in RUNBOOK. Use separate temporary artifacts and report the first difference."
        )


@lru_cache(maxsize=1)
def references():
    apis = {(r["module"] + "." + r["symbol"]).strip("."): r for r in read("imports")}
    snapshots = defaultdict(list)
    for s in read("snapshots"):
        snapshots[s["id"]].append(s)
    return apis, snapshots


def show(row, titles, contexts, point, version):
    key = row["id"]
    track = row.get("track", "01")
    require(point is None or "node" in row, "--point applies to a P ID")
    print(
        f"## {key} · {titles[track]}\n\nWork from the control checkout. Read Roadmap/IDENTITY.md, Roadmap/DESIGN.md and Roadmap/RUNBOOK.md. Take only this assignment. Keep parity/ outside the candidate. Commands under parity/ require their foundation steps. Every product path, name, default and export must match the pinned LangGraph owner. Forbid additional public aliases or alternate behavior modes."
    )
    print("Track", track, "in Roadmap/STEPS.md.", contexts[track])
    if "file_id" in row:
        show_declaration(row, version)
    elif "crate" in row:
        show_native(row)
    elif "policy" in row:
        show_file(row)
    elif "node" in row:
        apis, snapshots = references()
        show_pytest(row, version, point, apis, snapshots)
    elif "module" in row:
        show_import(row)
    elif "lane" in row:
        print("\n" + row["case"])
        show_other(row)
    else:
        print("\n" + row["case"])
        print(
            "Start with the smallest failing check named above. Prove one transition and its nearest failure path. For evidence-only work, compare a known good record to one invalid record. Follow the track’s commands and keep the diff local."
        )
    print(
        f"\nReturn {key}, candidate revision, changed paths, commands, actual and expected observations, proof of origin, outcome and next blocker. Keep the original suite immutable. A missing dependency, skipped case or partial result stays open. Do not hardcode the fixture or delegate to LangGraph."
    )


def verify_prompts():
    titles, contexts, index = load()
    require(len(index) == 23717, "Prompt count changed")
    for key, row in index.items():
        out = io.StringIO()
        with redirect_stdout(out):
            show(row, titles, contexts, None, "3.12")
        body = out.getvalue()
        require(f"Return {key}," in body and len(body) > 500, key)
        if "policy" not in row and "crate" not in row:
            require(
                not any(
                    term in body
                    for term in (
                        "compat/python/",
                        "compat/native/",
                        "compat/Cargo.toml",
                        "crates/juncture-",
                        "juncture-sdk",
                        "juncture-cli",
                        "Keep existing CheckpointSaver implementers compiling",
                    )
                ),
                f"Superseded destination in {key}",
            )
        if "path" in row:
            require(row["path"] in body and row.get("name", "") in body, key)
        if "node" in row:
            require(row["node"] in body, key)
        if "reference" in row:
            require((SOURCE / row["reference"]).is_file(), key)
            line = next(s for s in body.splitlines() if "python -I -c" in s)
            ast.parse(line.split('"')[1])
        if "source" in row:
            path, lines = row["source"].split(":")
            require(
                int(lines.split("-")[-1])
                <= len((SOURCE / path).read_text().splitlines()),
                key,
            )
    print("Rendered and checked", len(index), "prompts")


def audit(dest=None, write=False):
    check_source()
    rows = build_cases(dest) if write else read("pytest")
    files = artifacts(rows)
    raw = files["inventory/pytest.tsv"].encode()
    digest = hashlib.sha256(raw).hexdigest()
    files["inventory/pytest.sha256"] = digest + "  pytest.tsv\n"
    if write:
        for name, value in files.items():
            f = ROOT / name
            f.parent.mkdir(exist_ok=True, parents=True)
            f.write_text(value)
        print("Regenerated the inventory and packs. Review changes before accepting.")
        return
    for name, value in files.items():
        require((ROOT / name).read_bytes() == value.encode(), f"Stale or edited {name}")
    for directory in ("packs", "inventory"):
        require(
            {
                f.relative_to(ROOT).as_posix()
                for f in (ROOT / directory).iterdir()
                if f.is_file()
            }
            == {f for f in files if f.startswith(directory + "/")},
            f"Unexpected file in {directory}",
        )
    for page in ROOT.rglob("*.md"):
        for href in re.findall(
            r"\]\(([^) ]+\.md|[^) ]+\.py|[^) ]+\.tsv)\)", page.read_text()
        ):
            require((page.parent / href).is_file(), f"Broken link {page.name} {href}")
    print(
        "Verified source mapping, generated packs, registries, case digest and internal file links."
    )
    print(
        "This checks planning coverage only. See EXECUTION.md for candidate results and open gates."
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="cmd", required=True)
    check = commands.add_parser(
        "check", help="verify roadmap against the pinned sibling checkout"
    )
    check.add_argument(
        "--render", action="store_true", help="also render and check all prompts"
    )
    for cmd in ("compare", "regenerate"):
        sub = commands.add_parser(
            cmd,
            help="compare captures"
            if cmd == "compare"
            else "rewrite only generated packs and tables from all four captures",
        )
        sub.add_argument("captures", type=Path)
    search = commands.add_parser(
        "find", help="match words in IDs, tasks or test selectors"
    )
    search.add_argument("words", nargs="*")
    search.add_argument("--track")
    get = commands.add_parser("show", help="render a single assignment")
    get.add_argument("id")
    get.add_argument("--point", type=int)
    get.add_argument("--python", choices=VERSIONS, default="3.12")
    args = parser.parse_args()
    if args.cmd == "check":
        audit()
        if args.render:
            verify_prompts()
    elif args.cmd == "regenerate":
        audit(args.captures, write=True)
    elif args.cmd == "compare":
        check_source()
        compare(args.captures, read("pytest"))
    else:
        titles, contexts, index = load()
        if args.cmd == "show":
            key = args.id.upper()
            require(key in index, "Unknown assignment " + key)
            show(index[key], titles, contexts, args.point, args.python)
        else:
            for key, row in index.items():
                track = row.get("track", "01")
                text = " ".join((key, track, label(row)))
                if (not args.track or track == args.track) and all(
                    w.lower() in text.lower() for w in args.words
                ):
                    print(text)


if __name__ == "__main__":
    try:
        main()
    except (ValueError, KeyError, OSError) as exc:
        sys.exit(f"Roadmap error — {exc}")
