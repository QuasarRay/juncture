"""Run each inventoried LangGraph docstring example in an isolated directory."""

from __future__ import annotations

import doctest
import hashlib
import importlib
import inspect
import io
import json
import os
import re
import sys
import tempfile
from pathlib import Path
from typing import Any


PAIR = "c336c8dbd3008e124ef0ccc0fe93d92fce177b7e"
TARGETS = {
    "postgres": {
        "E001": ("langgraph.checkpoint.postgres", "PostgresSaver.list", "langgraph/checkpoint/postgres/__init__.py"),
        "E002": ("langgraph.checkpoint.postgres", "PostgresSaver.get_tuple", "langgraph/checkpoint/postgres/__init__.py"),
        "E003": ("langgraph.checkpoint.postgres", "PostgresSaver.put", "langgraph/checkpoint/postgres/__init__.py"),
        "E004": ("langgraph.checkpoint.postgres.shallow", "ShallowPostgresSaver.get_tuple", "langgraph/checkpoint/postgres/shallow.py"),
        "E005": ("langgraph.checkpoint.postgres.shallow", "ShallowPostgresSaver.put", "langgraph/checkpoint/postgres/shallow.py"),
    },
    "sqlite": {
        "E006": ("langgraph.checkpoint.sqlite", "SqliteSaver", "langgraph/checkpoint/sqlite/__init__.py"),
        "E007": ("langgraph.checkpoint.sqlite", "SqliteSaver.get_tuple", "langgraph/checkpoint/sqlite/__init__.py"),
        "E008": ("langgraph.checkpoint.sqlite", "SqliteSaver.list", "langgraph/checkpoint/sqlite/__init__.py"),
        "E009": ("langgraph.checkpoint.sqlite", "SqliteSaver.put", "langgraph/checkpoint/sqlite/__init__.py"),
        "E010": ("langgraph.checkpoint.sqlite.aio", "AsyncSqliteSaver", "langgraph/checkpoint/sqlite/aio.py"),
    },
    "core": {
        "E011": ("langgraph.graph.message", "MessageGraph", "langgraph/graph/message.py"),
    },
}


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def resolve_object(module: Any, qualified_name: str) -> Any:
    value = module
    for component in qualified_name.split("."):
        value = getattr(value, component)
    return value


def failure_kind(output: str) -> str:
    match = re.search(r"\n\s+([A-Za-z_][A-Za-z0-9_]*(?:Error|Exception)):", output)
    if match:
        return match.group(1).lower()
    return "output-mismatch" if output else "unknown"


def run_one(example_id: str, module_name: str, qualified_name: str, relative_source: str, source_root: Path) -> dict[str, Any]:
    module = importlib.import_module(module_name)
    target = resolve_object(module, qualified_name)
    doc = inspect.getdoc(target) or ""
    module_path = Path(inspect.getsourcefile(target) or module.__file__).resolve()
    reference_path = source_root / relative_source
    if not reference_path.is_file():
        raise FileNotFoundError(reference_path)

    parser = doctest.DocTestParser()
    test = parser.get_doctest(
        doc,
        {},
        example_id,
        str(module_path),
        0,
    )
    output = io.StringIO()
    runner = doctest.DocTestRunner(optionflags=doctest.ELLIPSIS)
    with tempfile.TemporaryDirectory(prefix=f"juncture-{example_id.lower()}-") as temp_dir:
        original_dir = Path.cwd()
        try:
            os.chdir(temp_dir)
            result = runner.run(test, out=output.write)
        finally:
            os.chdir(original_dir)

    log = output.getvalue()
    return {
        "id": example_id,
        "module": module_name,
        "owner": qualified_name,
        "examples": len(test.examples),
        "attempted": result.attempted,
        "failed": result.failed,
        "status": "pass" if result.failed == 0 and result.attempted else "fail",
        "first_failure_kind": failure_kind(log) if result.failed else None,
        "failure_log": log[:5000],
        "installed_source": str(module_path),
        "installed_source_sha256": sha256(module_path),
        "pinned_source": str(reference_path.resolve()),
        "pinned_source_sha256": sha256(reference_path),
        "source_matches_pinned": sha256(module_path) == sha256(reference_path),
    }


def main() -> int:
    side = os.environ["JUNCTURE_E_SIDE"]
    group = os.environ["JUNCTURE_E_GROUP"]
    source_root = Path(os.environ["JUNCTURE_E_SOURCE_ROOT"]).resolve()
    output_path = Path(os.environ["JUNCTURE_E_OUTPUT"]).resolve()
    if side not in {"candidate", "reference"} or group not in TARGETS:
        raise RuntimeError(f"invalid side/group: {side}/{group}")

    records = [
        run_one(example_id, module_name, qualified_name, relative_source, source_root)
        for example_id, (module_name, qualified_name, relative_source) in TARGETS[group].items()
    ]
    receipt = {
        "schema": "juncture-docstring-example-receipt-v1",
        "pair": PAIR,
        "side": side,
        "group": group,
        "python": sys.version,
        "status": "complete",
        "records": records,
        "pass_count": sum(record["status"] == "pass" for record in records),
        "fail_count": sum(record["status"] == "fail" for record in records),
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(receipt, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
