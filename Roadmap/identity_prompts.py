"""One independently reviewable path, declaration or migration decision per ID."""

import json
from collections import defaultdict
from functools import lru_cache

from catalog import read
from identity import RULES, START, disposition
from routing import CORE, CP, PRE, SAVERS


def projection(path):
    return path.removesuffix(".py") + ".rs"


@lru_cache(maxsize=1)
def links():
    files = {r["path"]: r for r in read("layout")}
    by_path = defaultdict(list)
    by_name = defaultdict(list)
    for row in read("surface"):
        by_path[row["path"]].append(row["id"])
        by_name[(row["path"], row["name"])].append(row["id"])
    by_src = defaultdict(list)
    for row in read("native"):
        by_src[row["path"]].append(row["id"])
    return files, by_path, by_name, by_src


def span(ids):
    return ids[0] if len(ids) == 1 else f"{ids[0]}–{ids[-1]}"


def compare(path):
    print(f'  python3 Roadmap/identity.py "$CANDIDATE" --file "{path}"')
    print(
        "Compare committed HEAD. Require the exact case and Git mode. Resolve every remaining difference per IDENTITY before file sign-off."
    )


def show_file(r):
    path = r["path"]
    files, api, _, native = links()
    if r["action"] == "remove":
        print(f"Historical input only. Read the original with git show {START}:{path}")
        print(RULES[r["policy"]])
        if r["owner"]:
            print("First reference to inspect", files[r["owner"]]["id"], r["owner"])
        if native[path]:
            print(
                "Reconcile all old items before removing the file", span(native[path])
            )
        print(
            "Check imports, build inputs, links and users in a disposable migration branch. Preserve recoverable history. Never delete the working control copy or user data."
        )
    else:
        print(
            f"{r['action'].capitalize()} just {path} in the candidate. Inspect ../langgraph/{path}. Reference Git blob {r['blob']}, mode {r['mode']}."
        )
        empty = r["policy"] == "owner" and not api[path]
        if empty:
            print(
                "This module has no declarations. Match the exact empty file or docstring, verify successful import and prove no extra exports. The corresponding Rust module may contain only module documentation."
            )
        else:
            print(RULES[r["policy"]])
        if r["owner"]:
            print("Module", r["owner"])
            if api[path]:
                print(
                    "Declaration assignments",
                    span(api[path]),
                    "in source order. Queue unresolved siblings.",
                )
            if r["policy"] == "owner":
                print(
                    "Native source",
                    projection(path),
                    "under the native source revision. Verify its declared module and exact case.",
                )
        print(
            "First reproduce a wrong or missing entry. Check a case change or an extra sibling fails the full repository comparison. Keep frozen content byte-identical."
        )
    compare(path)


def show_declaration(r, version):
    path = r["path"]
    files, _, by_name, _ = links()
    family = by_name[path, r["name"]]
    print(
        f"Read ../langgraph/{path}:{r['line']}. Owner {r['file_id']}. Match {r['kind']} {r['module']}.{r['name']} in the identical path."
    )
    if r["guard"]:
        print("Preserve conditional scope", json.loads('"' + r["guard"] + '"'))
    if len(family) > 1:
        print(
            f"Occurrence {family.index(r['id']) + 1} of {len(family)}. Preserve all siblings in order.",
            " ".join(family),
        )
    print(
        "Reference binding"
        if r["kind"].startswith("Import")
        else "Reference declaration"
    )
    print(json.loads('"' + r["contract"] + '"'))
    if files[path]["policy"] == "frozen":
        print(
            "Unchanged upstream test harness. Check the original file hash and exercise the real consumer. Never port, patch or replace the registry."
        )
    else:
        print(
            "Check the Rust owner at",
            projection(path),
            "and its module path. Implement only this declaration’s responsibility.",
        )
        kind = r["kind"]
        if kind in ("FunctionDef", "AsyncFunctionDef"):
            print(
                "Compare decorators, defaults, parameter kinds, type variables, overload order, annotations, sync/async and generator status. Test one accepted call and one invalid binding against the reference. For overloads use a typing fixture and the real implementation."
            )
        elif kind == "ClassDef":
            print(
                "Check bases in order, metaclass, type variables, descriptors, constructor, MRO and class dictionary. Probe a valid construction or subclass and a rejected use. Inspect protocol and TypedDict metadata where applicable."
            )
        elif kind.startswith("Import"):
            print(
                "Preserve the exact binding, alias and source module. Follow the definition. Compare qualified identity, star export and direct lookup. Respect type-only imports and optional dependency errors. No new root export."
            )
        elif r["name"] == "__all__":
            print(
                "Compare value, container type and order. Execute a star import in each isolated process. Require identical exported names and object identities within each process."
            )
        else:
            print(
                "Check exact spelling, annotation, default, discriminant or deletion. Compare missing, None and one concrete value. Preserve alias identity and serialization where observable."
            )
    print(
        "Reproduce one discrepancy first, or keep positive evidence if the binding already matches. Check with the isolated runtime probe from 27.3. Preserve inherited members and absence of surplus names. Keep the whole file open until its siblings match."
    )
    print(
        f"  python3 parity/surface.py --side oracle --python {version} --id {r['id']}"
    )
    print(
        f"  python3 parity/surface.py --side candidate --python {version} --id {r['id']}"
    )
    compare(path)


def destination(row):
    """Only explicit migrations are suggested. No fuzzy name match becomes a new API."""
    name = row["name"].split(" <- ")[0]
    leaf = name.split("::")[-1]
    if "::StateGraph::" in name:
        if leaf in (
            "add_node_with_circuit_breaker",
            "add_node_with_retry_and_circuit_breaker",
            "add_node_with_fallback",
        ):
            return None
        if leaf.startswith("compile"):
            leaf = "compile"
        elif leaf.startswith(("add_node", "add_subgraph")):
            leaf = "add_node"
        elif leaf in ("new", "validate_keys"):
            leaf = {"new": "__init__", "validate_keys": "validate"}[leaf]
        return CORE + "graph/state.py", "StateGraph." + leaf
    if "::CompiledGraph::" in name:
        if leaf.startswith("resume"):
            return CORE + "types.py", "Command"
        api = {
            "invoke_async": "ainvoke",
            "stream": "astream",
            "stream_with_config": "astream",
            "get_state": "aget_state",
            "get_state_history": "aget_state_history",
            "update_state": "aupdate_state",
            "bulk_update_state": "abulk_update_state",
        }
        return CORE + "pregel/main.py", "Pregel." + api.get(leaf, leaf)
    if "::CheckpointSaver::" in name:
        return CP + "base/__init__.py", "BaseCheckpointSaver." + leaf
    return (
        {
            "StateGraph": (CORE + "graph/state.py", "StateGraph"),
            "CompiledGraph": (CORE + "graph/state.py", "CompiledStateGraph"),
            "CheckpointSaver": (CP + "base/__init__.py", "BaseCheckpointSaver"),
            "MemorySaver": (SAVERS["memory"], "InMemorySaver"),
            "SqliteSaver": (
                SAVERS["sqlite"].replace("aio.py", "__init__.py"),
                "SqliteSaver",
            ),
            "PostgresSaver": (
                SAVERS["postgres"].replace("aio.py", "__init__.py"),
                "PostgresSaver",
            ),
            "RemoteGraph": (CORE + "pregel/remote.py", "RemoteGraph"),
            "ToolNode": (PRE + "tool_node.py", "ToolNode"),
            "create_react_agent": (
                PRE + "chat_agent_executor.py",
                "create_react_agent",
            ),
            "Send": (CORE + "types.py", "Send"),
            "Command": (CORE + "types.py", "Command"),
            "interrupt": (CORE + "types.py", "interrupt"),
            "entrypoint": (CORE + "func/__init__.py", "entrypoint"),
            "task": (CORE + "func/__init__.py", "task"),
            "MessagesState": (CORE + "graph/message.py", "MessagesState"),
        }.get(leaf)
        if row["kind"] not in ("module", "variant", "struct_field")
        else None
    )


def show_native(row):
    path = row["path"]
    files, _, by_name, _ = links()
    print(
        f"Old {row['kind']} {row['name']}. Read {START}:{path}:{row['line']}–{row['end']} at column {row['column']}. Removal owner {files[path]['id']}."
    )
    print(f"  python3 parity/native.py --id {row['id']}")
    proposed = destination(row)
    if proposed and by_name[proposed]:
        file, name = proposed
        print("Inspect", file, name, "via", " ".join(by_name[proposed]))
        print(
            "Move one matching call site to that exact contract. Split combined responsibilities and check defaults against the whole overload family. A historical re-export still needs its own reference export."
        )
    else:
        owner = disposition(path)[1]
        if owner:
            print("Review for a matching responsibility at", owner, files[owner]["id"])
        print(
            "Search the A inventory and actual namespace for this behavior. If no exact declaration owns it, retire the public item. Preserve a reusable primitive privately only if a reference operation needs it. Never infer equivalence from similar spelling."
        )
    print(
        "Rebuild one downstream use or expected compile failure with the native consumer probe in 28.2. Prove the old qualified path and every old re-export disappear. Check that the replacement or documented absence also holds in Python. Record the old name, destination A IDs or retirement reason, dependent edits and migration note. Do not retain a forwarding alias."
    )
