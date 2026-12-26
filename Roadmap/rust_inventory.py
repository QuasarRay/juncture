"""Reconcile the historical Rust declaration inventory with eight rustdoc JSON files."""

import argparse
import hashlib
import json
from pathlib import Path

from catalog import ROOT, require, tsv

CRATES = (
    "juncture",
    "juncture_core",
    "juncture_checkpoint",
    "juncture_derive",
    "juncture_store",
    "juncture_tracing",
    "juncture_mcp",
    "juncture_telemetry",
)


def declarations(file):
    doc = json.loads(file.read_text())
    require(doc["format_version"] == 61, f"Review rustdoc format in {file}")
    index = {int(k): i for k, i in doc["index"].items()}
    require(index[doc["root"]]["name"] == file.stem, file)
    owners = {}
    keep_default = set()
    for key, item in index.items():
        if item["crate_id"]:
            continue
        kind, data = next(iter(item["inner"].items()))
        if kind == "impl":
            typ = data["for"].get("resolved_path", {})
            trait = data.get("trait") or {}
            for child in data["items"]:
                if typ.get("id") in index:
                    owners[child] = (typ["id"], trait.get("path"))
        elif kind in ("trait", "module"):
            for child in data["items"]:
                owners[child] = (key, None)
                if kind == "trait":
                    keep_default.add(child)
        elif kind == "enum":
            for child in data["variants"]:
                owners[child] = (key, None)
                keep_default.add(child)
        elif kind in ("variant", "struct") and isinstance(data["kind"], dict):
            flavor, members = next(iter(data["kind"].items()))
            for child in members if flavor == "tuple" else members["fields"]:
                if child is not None:
                    owners[child] = (key, None)
                    if kind == "variant":
                        keep_default.add(child)

    def label(key):
        if key in doc_paths:
            return "::".join(doc_paths[key]["path"])
        item = index[key]
        name = item["name"] or item["inner"].get("use", {}).get("name") or "_"
        if key not in owners:
            return name
        parent, trait = owners[key]
        return label(parent) + (" as " + trait if trait else "") + "::" + name

    doc_paths = {int(k): i for k, i in doc["paths"].items()}
    for key, item in index.items():
        loc = item["span"]
        if item["crate_id"] or not loc or not loc["filename"].startswith("crates/"):
            continue
        if item["visibility"] != "public" and key not in keep_default:
            continue
        kind, obj = next(iter(item["inner"].items()))
        if kind == "impl":
            continue
        name = label(key)
        if kind == "use":
            name += " <- " + obj["source"] + ("::*" if obj["is_glob"] else "")
        yield loc["filename"], *loc["begin"], loc["end"][0], kind, name


def capture(directory):
    rows = []
    for crate in CRATES:
        items = sorted(set(declarations(directory / (crate + ".json"))))
        require(items, crate)
        for path, line, column, end, kind, name in items:
            rows.append(
                {
                    "id": f"N{len(rows) + 1:04}",
                    "track": "28",
                    "crate": crate,
                    "path": path,
                    "line": line,
                    "column": column,
                    "end": end,
                    "kind": kind,
                    "name": name,
                }
            )
    return tsv(list(rows[0]), rows)


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("directory", type=Path)
    args = cli.parse_args()
    output = capture(args.directory).encode()
    require(
        output == (ROOT / "inventory/native.tsv").read_bytes(),
        "Native declaration drift. Review the pin and toolchain.",
    )
    print(
        "Matched",
        len(output.splitlines()) - 1,
        "declarations",
        hashlib.sha256(output).hexdigest(),
    )
