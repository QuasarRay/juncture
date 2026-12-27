"""Validate the old-path, native-use and pytest crosswalk against pinned ledgers."""

import ast
import csv
import re
import sys
from collections import Counter
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from collect import SOURCE, check_source  # noqa: E402


SOURCE_SCANS = {
    "branch": re.compile(r"add_conditional_edges|BranchSpec|branches|conditional edge", re.I),
    "visualization": re.compile(r"draw_mermaid|draw_ascii|get_graph|xray", re.I),
    "scratchpad": re.compile(r"scratchpad|CONFIG_KEY_SCRATCHPAD", re.I),
    "node-registration": re.compile(
        r"StateNode|NodeSpec|coerce_to_runnable|retry_policy", re.I
    ),
}
EXPECTED_SOURCE_SCANS = {
    "X0201": "branch",
    "X0203": "branch",
    "X0210": "visualization",
    "X0211": "scratchpad",
    "X0216": "node-registration",
    "X0217": "node-registration",
}


def read_tsv(path):
    with path.open(newline="", encoding="utf-8") as stream:
        return list(csv.DictReader(stream, delimiter="\t"))


def expand_ids(value, prefix):
    if value in ("", "-"):
        return set()
    result = set()
    for token in value.split(","):
        match = re.fullmatch(rf"{prefix}(\d+)(?:-{prefix}(\d+))?", token)
        if not match:
            raise ValueError(f"Invalid {prefix} range: {token}")
        first = int(match.group(1))
        last = int(match.group(2) or first)
        result.update(f"{prefix}{number:04d}" for number in range(first, last + 1))
    return result


@lru_cache(maxsize=None)
def test_module(lib, relative_path):
    path = SOURCE / "libs" / lib / relative_path
    data = path.read_text(encoding="utf-8")
    return data, ast.parse(data, filename=str(path))


@lru_cache(maxsize=None)
def test_body(lib, relative_path, scope, function):
    data, tree = test_module(lib, relative_path)
    matches = []

    def visit(block, owner=()):
        for node in block:
            if isinstance(node, ast.ClassDef):
                visit(node.body, owner + (node.name,))
            elif (
                isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef))
                and node.name == function
                and owner == scope
            ):
                matches.append(ast.get_source_segment(data, node) or "")

    visit(tree.body)
    if not matches:
        raise ValueError(
            f"Could not resolve upstream test {relative_path}::{scope}::{function}"
        )
    return "\n".join(matches)


def main():
    check_source()
    inventory = ROOT / "inventory"
    layout = read_tsv(inventory / "layout.tsv")
    native = read_tsv(inventory / "native.tsv")
    pytest_rows = read_tsv(inventory / "pytest.tsv")
    crosswalk = read_tsv(ROOT / "evidence" / "76ba945" / "path-crosswalk.tsv")

    x_rows = {row["id"]: row for row in layout if row["id"].startswith("X")}
    f_rows = {row["id"]: row for row in layout if row["id"].startswith("F")}
    n_rows = {row["id"]: row for row in native}
    p_rows = {row["id"]: row for row in pytest_rows}
    errors = []

    if len(crosswalk) != len(x_rows):
        errors.append(f"Crosswalk has {len(crosswalk)} rows; expected {len(x_rows)}")
    if len({row["x_id"] for row in crosswalk}) != len(crosswalk):
        errors.append("Duplicate X IDs in crosswalk")
    if len({row["old_path"] for row in crosswalk}) != len(crosswalk):
        errors.append("Duplicate old paths in crosswalk")

    native_links = Counter()
    referenced_pytest = set()
    source_scan_rows = {}
    policy_counts = Counter()
    for row in crosswalk:
        x_id = row["x_id"]
        old = x_rows.get(x_id)
        if old is None:
            errors.append(f"Unknown old-path ID {x_id}")
            continue
        if (row["old_path"], row["policy"]) != (old["path"], old["policy"]):
            errors.append(f"{x_id}: path or disposition differs from the X ledger")
        policy_counts[row["policy"]] += 1

        try:
            native_ids = expand_ids(row["native_ids"], "N")
            pytest_ids = expand_ids(row["pytest_ids"], "P")
        except ValueError as error:
            errors.append(f"{x_id}: {error}")
            continue
        for native_id in native_ids:
            if native_id not in n_rows:
                errors.append(f"{x_id}: unknown native ID {native_id}")
            native_links[native_id] += 1

        unknown_tests = pytest_ids - p_rows.keys()
        if unknown_tests:
            errors.append(f"{x_id}: unknown pytest IDs {sorted(unknown_tests)[:3]}")
        referenced_pytest.update(pytest_ids)

        if row["policy"] == "port":
            owner = f_rows.get(row["owner_f_id"])
            if (
                owner is None
                or owner["path"] != row["replacement_owner"]
                or old["owner"] != row["replacement_owner"]
            ):
                errors.append(f"{x_id}: replacement owner does not match the F ledger")
            if not pytest_ids:
                errors.append(f"{x_id}: port row has no linked pytest IDs")
            if row["migration_track"] != "28" or row["status"] != "crosslinked":
                errors.append(f"{x_id}: incorrect port migration status")
            tracks = sorted({p_rows[item]["track"] for item in pytest_ids if item in p_rows})
            declared = sorted(filter(None, row["pytest_tracks"].split(",")))
            if tracks != declared:
                errors.append(f"{x_id}: pytest track list does not match its IDs")
        else:
            if row["owner_f_id"] != "-" or row["replacement_owner"] != "-":
                errors.append(f"{x_id}: non-port row has an unexpected replacement owner")
            if row["pytest_ids"] != "-" or row["pytest_tracks"] != "-" or row["test_basis"] != "-":
                errors.append(f"{x_id}: non-port row claims an upstream pytest mapping")
            expected = {
                "archive": ("30", "archived in control"),
                "control": ("30", "control-only"),
                "retire": ("30", "explicit retirement"),
            }.get(row["policy"])
            if expected is None or (row["migration_track"], row["status"]) != expected:
                errors.append(f"{x_id}: incomplete retirement or archive decision")

        basis = row["test_basis"]
        if basis.startswith("router/imports+source-scan:"):
            source_scan_rows[x_id] = basis.partition(":")[2]
        elif row["policy"] == "port" and basis != "router/imports":
            errors.append(f"{x_id}: unrecognized test-link basis {basis}")

    if set(x_rows) != {row["x_id"] for row in crosswalk}:
        errors.append("Crosswalk does not cover every X ledger row exactly once")
    if set(native_links) != set(n_rows):
        missing = sorted(set(n_rows) - set(native_links))
        extra = sorted(set(native_links) - set(n_rows))
        errors.append(f"Native coverage differs: missing={missing[:3]}, extra={extra[:3]}")
    if any(count != 1 for count in native_links.values()):
        errors.append("A native declaration is linked to more than one old path")
    if source_scan_rows != EXPECTED_SOURCE_SCANS:
        errors.append("Manual source-scan rows differ from the reviewed target set")

    for x_id, category in source_scan_rows.items():
        row = next(item for item in crosswalk if item["x_id"] == x_id)
        pattern = SOURCE_SCANS[category]
        for p_id in expand_ids(row["pytest_ids"], "P"):
            p_row = p_rows.get(p_id)
            if p_row is None:
                continue
            parts = p_row["node"].split("::")
            relative_path = parts[0]
            scope = tuple(parts[1:-1])
            function = parts[-1].split("[", 1)[0]
            body = test_body(p_row["lib"], relative_path, scope, function)
            if not pattern.search(body):
                errors.append(f"{x_id}: {p_id} does not match its source-scan category")

    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1

    print(
        "Crosswalk valid: "
        f"{len(layout)} F/X decisions ({len(f_rows)} F, {len(x_rows)} X); "
        f"{len(native_links)} native declarations linked once; "
        f"{len(referenced_pytest)} unique pytest IDs across "
        f"{policy_counts['port']} port paths; "
        f"{len(source_scan_rows)} source-scanned rows; "
        f"{len(pytest_rows)} target pytest IDs remain in the full test ledger."
    )
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (OSError, ValueError, csv.Error) as error:
        print(f"Path crosswalk validation failed: {error}", file=sys.stderr)
        raise SystemExit(1)
