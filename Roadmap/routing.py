"""Editorial routing for the pinned LangGraph tree. A new suite needs a review."""

import re

CORE = "crates/juncture-core/src/"
CP = "crates/juncture-checkpoint/src/"
J = "crates/juncture/src/"
SDK = "compat/sdk/src/"
CLI = "compat/cli/src/"


def route(lib, path, case):
    stem = path.split("/")[-1][5:-3]
    if lib == "checkpoint-conformance":
        return "07", CP + "memory.rs"
    if lib in ("checkpoint-sqlite", "checkpoint-postgres", "checkpoint"):
        if "store" in stem or stem == "ttl":
            return "08", CORE + "store.rs"
        if stem in ("jsonplus", "encrypted", "redis_cache"):
            return "04", CP + ("cache.rs" if "cache" in stem else "serde.rs")
        if stem == "memory":
            return "05", CP + "memory.rs"
        return (
            "07" if "conformance" in stem or stem == "prune" else "06"
        ), CP + lib.split("-")[1] + ".rs"
    if lib == "prebuilt":
        if stem.startswith("react_agent") or stem == "deprecation":
            return "18", J + "prebuilt/" + (
                "agent_factory.rs" if "factory" in case else "react.rs"
            )
        area = (
            "interceptor"
            if "intercept" in stem + case or stem == "on_tool_call"
            else "validation"
            if "validation" in stem
            else "transformer"
            if "transformer" in stem
            else "runtime"
            if re.search("inject|runtime", case)
            else "node"
        )
        return "17", J + "tools/" + area + ".rs"
    if lib == "sdk-py":
        if "/integration/" in path:
            return "24", (
                CORE + "graph/remote.rs"
                if "remote_graph" in stem
                else SDK
                + (
                    "client.rs"
                    if stem in ("assistants", "crons", "threads_crud", "store", "runs")
                    else "stream.rs"
                )
            )
        if "/streaming/" in path or stem == "client_stream":
            area = (
                "transport"
                if re.search(
                    "transport|replay|client_stream|decoder|path_encoding", stem
                )
                else "buffer"
                if "buffer" in stem or "subscription" in stem
                else "stream"
            )
            return "20", SDK + area + ".rs"
        return "19", SDK + ("serde.rs" if "serde" in stem else "client.rs")
    if lib == "cli":
        if "/integration_tests/" in path:
            return "24", CLI + "templates.rs"
        if re.search("deploy|host_backend|logs_helpers", stem) or (
            stem == "cli" and "deploy" in case
        ):
            return "23", CLI + ("host.rs" if stem == "host_backend" else "deploy.rs")
        return "22", CLI + (
            "build.rs"
            if stem in ("docker", "dependency_tracking", "image_reference", "archive")
            else "templates.rs"
            if stem == "templates"
            else "config.rs"
            if stem == "config"
            else "commands.rs"
        )
    if lib != "langgraph":
        raise ValueError(lib)
    if stem in ("channels_transcript", "pregel_transcript"):
        return "13", CORE + "state/messages.rs" if stem.startswith(
            "channels"
        ) else CORE + "pregel/loop_.rs"
    if stem.startswith("delta_channel_") or (stem == "channels" and "delta" in case):
        return "12", CORE + (
            "state/channel.rs" if stem == "channels" else "pregel/loop_.rs"
        )
    if stem in ("messages_state", "add_messages_index", "channels"):
        return "02", CORE + (
            "state/channel.rs" if stem == "channels" else "state/messages.rs"
        )
    if stem == "serde_allowlist":
        return "04", CP + "serde.rs"
    if stem in (
        "state",
        "pydantic",
        "type_checking",
        "deprecation",
        "managed_values",
        "utils",
        "runnable",
        "config_async",
    ):
        return "03", CORE + (
            "config.rs"
            if stem in ("config_async", "utils")
            else "node/into_node.rs"
            if stem == "runnable"
            else "graph/builder.rs"
        )
    if stem.startswith("remote_graph"):
        return "21", CORE + "graph/remote.rs"
    if stem in ("trace_policy", "tracing_interops", "graph_callbacks"):
        return "16", "crates/juncture-tracing/src/callback.rs"
    if "stream" in stem or stem in ("pregel_debug", "interleave_arrival_order"):
        return "15", CORE + "stream.rs"
    if stem.startswith(("subgraph", "time_travel", "parent_command")):
        return "14", CORE + (
            "subgraph.rs" if not stem.startswith("time") else "graph/compiled.rs"
        )
    if stem.startswith("interrupt") or stem in (
        "strict_resume",
        "runtime",
        "checkpoint_migration",
        "prune_postgres",
    ):
        return "11", CORE + (
            "runtime.rs"
            if stem == "runtime"
            else "interrupt/mod.rs"
            if "interrupt" in stem or "resume" in stem
            else "pregel/loop_.rs"
        )
    if stem in ("retry", "runner_futures"):
        return "10", CORE + "pregel/runner.rs"
    if stem == "algo":
        return "09", CORE + "pregel/scheduler.rs"
    if stem in ("pregel", "pregel_async", "large_cases", "large_cases_async"):
        for pattern, num, file in [
            (
                "subgraph|nested_graph|parent_command|time_travel|fork|replay",
                "14",
                "subgraph.rs",
            ),
            ("interrupt|resume|breakpoint", "11", "interrupt/mod.rs"),
            (
                "functional|_task_|_task$|entrypoint_decorator|_imp_|_func_",
                "10",
                "func/mod.rs",
            ),
            ("retry|timeout|cancel|concurrency|futures", "10", "pregel/runner.rs"),
            ("callback|trac(er|ing|e_)", "16", "observability.rs"),
            ("stream|custom_writer|debug", "15", "stream.rs"),
            (
                "checkpoint|durability|history|update_state|state_update|_drain",
                "11",
                "pregel/loop_.rs",
            ),
            ("tool|react_agent|prebuilt", "18", "prebuilt.rs"),
            (
                "schema|config|validation|pydantic|_get_graph|xray",
                "03",
                "graph/builder.rs",
            ),
            ("send|_join|fan_|branch|edge|defer", "09", "pregel/scheduler.rs"),
        ]:
            if re.search(pattern, case):
                return num, CORE + file
        return "09", CORE + "pregel/loop_.rs"
    raise ValueError(path)


# Start with a narrow seam. Exact behavior and signatures always come from the case.
HINT = {
    "02": "Distinguish no write, an explicit None and an empty batch. Compare the return flag as well as the next read.",
    "03": "Keep the Python signature and introspection visible. Check which keys or callbacks survive coercion and when validation fires.",
    "04": "Follow the actual tag or cache key through both directions. Keep allowlists, warnings and deletion boundaries observable.",
    "05": "Track the thread, namespace, parent and checkpoint ID separately. Read back through a fresh accessor.",
    "06": "Use the specified SQL driver and fixture. Check the persisted rows and schema through its real connection after commit.",
    "07": "Record each capability callback. A missing override or an empty result set fails this gate.",
    "08": "Compare ordered results and namespace isolation through the named store. Check filtering before limit and offset when present.",
    "09": "Trace one superstep at a time. Separate trigger selection, task path ordering, merged writes and the next frontier.",
    "10": "Record attempts, task identity and terminal outcome. Check cleanup on the original executor or event loop.",
    "11": "Compare the last durable state and pending work on both sides of the stop. Check that completed effects stay single.",
    "12": "Trace the parent chain and mark the seed, included writes and excluded sibling branch. Compare the reloaded channel.",
    "13": "Track transcript ID, head, message IDs and fork point. Read the old head again after the write.",
    "14": "Track parent and child namespaces separately. Compare the chosen checkpoint and the next scheduled node.",
    "15": "Capture the ordered events before reducing them. Check envelope, namespace and terminal state at the consumer.",
    "16": "Compare the callback sequence, parent run IDs and recorded payload with the graph result. Use the local tracer.",
    "17": "Follow the call ID from input through injection, interception and validation to the returned message or exception.",
    "18": "Keep the supplied model and tool doubles. Check state at the agent boundary, conditional route and termination.",
    "19": "Preserve the inspected Python surface and injected transport. Compare exact arguments, omitted fields and returned type.",
    "20": "Preserve cursor and namespace per subscriber. Record frame order, terminal signals, errors and resource closure.",
    "21": "Check local-to-wire config and the SDK method actually invoked. Match stream and interrupt decoding at the boundary.",
    "22": "Exercise the candidate CLI with the supplied working directory and patches. Compare emitted bytes, flags, exit status and files.",
    "23": "Use the supplied fake backend. Compare request sequence, credentials handling, output and exit status. Never deploy.",
    "24": "Use the live prerequisite in the runbook. Verify the endpoint, candidate identity and observable result, then tear down owned resources.",
}
