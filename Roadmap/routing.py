"""Route IDs to the exact owner paths in the pinned monorepo."""

import re

CORE = "libs/langgraph/langgraph/"
CP = "libs/checkpoint/langgraph/checkpoint/"
PRE = "libs/prebuilt/langgraph/prebuilt/"
SDK = "libs/sdk-py/langgraph_sdk/"
CLI = "libs/cli/langgraph_cli/"
SAVERS = {
    "memory": CP + "memory/__init__.py",
    "postgres": "libs/checkpoint-postgres/langgraph/checkpoint/postgres/aio.py",
    "sqlite": "libs/checkpoint-sqlite/langgraph/checkpoint/sqlite/aio.py",
}
OPTIONAL = {
    "delete_for_runs": (),
    "copy_thread": (),
    "prune": ("postgres",),
    "delta_channel_history": tuple(SAVERS),
    "transcript": ("memory",),
}


def detected(backend, capability):
    return backend in OPTIONAL.get(capability, SAVERS)


def route(lib, path, case):
    stem = path.split("/")[-1][5:-3]
    if lib == "checkpoint-conformance":
        return "07", SAVERS["memory"]
    if lib in ("checkpoint-sqlite", "checkpoint-postgres", "checkpoint"):
        backend = lib.partition("-")[2] or "memory"
        if "store" in stem or stem == "ttl":
            return "08", f"libs/{lib}/langgraph/store/{backend}/" + (
                "aio.py" if "async" in stem else "__init__.py"
            )
        if stem in ("jsonplus", "encrypted"):
            return "04", CP + f"serde/{stem}.py"
        if stem == "redis_cache":
            return "04", "libs/checkpoint/langgraph/cache/redis/__init__.py"
        if stem == "memory":
            return "05", SAVERS["memory"]
        async_case = (
            "async" in stem
            or stem == "aiosqlite"
            or "async" in case
            or "conformance" in stem
        )
        owner = SAVERS[backend]
        return ("07" if "conformance" in stem or stem == "prune" else "06"), (
            owner if async_case else owner.replace("aio.py", "__init__.py")
        )
    if lib == "prebuilt":
        if stem.startswith("react_agent") or stem == "deprecation":
            return "18", PRE + "chat_agent_executor.py"
        return "17", PRE + (
            {
                "validation_node": "tool_validator",
                "tool_call_transformer": "_tool_call_transformer",
            }.get(stem, "tool_node")
        ) + ".py"
    if lib == "sdk-py":
        if "/integration/" in path:
            return "24", (
                CORE + "pregel/remote.py"
                if "remote_graph" in stem
                else SDK + "client.py"
            )
        if "/streaming/" in path or stem == "client_stream":
            for key, file in [
                ("buffer", "multi_cursor_buffer"),
                ("subscription", "subscription"),
                ("decoder", "decoders"),
                ("sync_controller", "sync_controller"),
                ("transport", "transport/base"),
                ("controller", "controller"),
            ]:
                if key in stem:
                    return "20", SDK + "stream/" + file + ".py"
            return "20", SDK + "stream/__init__.py"
        if stem in ("auth", "encryption", "priority"):
            return "19", SDK + stem + "/__init__.py"
        if stem in ("cache", "errors"):
            return "19", SDK + stem + ".py"
        if stem in (
            "assistants_client",
            "crons_client",
            "runs_client",
            "threads_client",
        ):
            subject = stem.split("_")[0].replace("crons", "cron")
            area = "_sync" if "sync" in case and "async" not in case else "_async"
            return "19", SDK + area + "/" + subject + ".py"
        return "19", SDK + ("schema.py" if "serde" in stem else "client.py")
    if lib == "cli":
        if "/integration_tests/" in path:
            return "24", CLI + "templates.py"
        if re.search("deploy|host_backend|logs_helpers", stem) or (
            stem == "cli" and "deploy" in case
        ):
            return "23", CLI + (
                stem if stem in ("deployment_metrics", "host_backend") else "deploy"
            ) + ".py"
        return "22", CLI + stem + ".py"
    if lib != "langgraph":
        raise ValueError(lib)
    if stem in ("channels_transcript", "pregel_transcript"):
        return "13", CORE + "channels/transcript.py" if stem.startswith(
            "channels"
        ) else CORE + "pregel/_loop.py"
    if stem.startswith("delta_channel_") or (stem == "channels" and "delta" in case):
        return "12", CORE + (
            "channels/delta.py" if stem == "channels" else "pregel/_loop.py"
        )
    if stem in ("messages_state", "add_messages_index", "channels"):
        if stem == "channels":
            for key, mod in (
                ("last_value", "last_value"),
                ("binop", "binop"),
                ("aggregate", "binop"),
                ("named_barrier", "named_barrier_value"),
                ("ephemeral", "ephemeral_value"),
                ("topic", "topic"),
                ("untracked", "untracked_value"),
                ("any_value", "any_value"),
            ):
                if key in case:
                    return "02", CORE + "channels/" + mod + ".py"
            return "02", CORE + "channels/base.py"
        return "02", CORE + "graph/message.py"
    if stem == "serde_allowlist":
        return "04", CP + "serde/jsonplus.py"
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
            "_internal/_config.py"
            if stem in ("config_async", "utils")
            else "_internal/_runnable.py"
            if stem == "runnable"
            else "graph/state.py"
        )
    if stem.startswith("remote_graph"):
        return "21", CORE + "pregel/remote.py"
    if stem in ("trace_policy", "tracing_interops", "graph_callbacks"):
        return "16", CORE + "callbacks.py"
    if "stream" in stem or stem in ("pregel_debug", "interleave_arrival_order"):
        return "15", CORE + "stream/run_stream.py"
    if stem.startswith(("subgraph", "time_travel", "parent_command")):
        return "14", CORE + "pregel/main.py"
    if stem.startswith("interrupt") or stem in (
        "strict_resume",
        "runtime",
        "checkpoint_migration",
        "prune_postgres",
    ):
        return "11", CORE + (
            "runtime.py"
            if stem == "runtime"
            else "types.py"
            if "interrupt" in stem or "resume" in stem
            else "pregel/_loop.py"
        )
    if stem in ("retry", "runner_futures"):
        return "10", CORE + "pregel/_runner.py"
    if stem == "algo":
        return "09", CORE + "pregel/_algo.py"
    if stem in ("pregel", "pregel_async", "large_cases", "large_cases_async"):
        for pattern, num, file in [
            (
                "subgraph|nested_graph|parent_command|time_travel|fork|replay",
                "14",
                "pregel/main.py",
            ),
            ("interrupt|resume|breakpoint", "11", "types.py"),
            (
                "functional|_task_|_task$|entrypoint_decorator|_imp_|_func_",
                "10",
                "func/__init__.py",
            ),
            ("retry|timeout|cancel|concurrency|futures", "10", "pregel/_runner.py"),
            ("callback|trac(er|ing|e_)", "16", "callbacks.py"),
            ("stream|custom_writer|debug", "15", "stream/run_stream.py"),
            (
                "checkpoint|durability|history|update_state|state_update|_drain",
                "11",
                "pregel/_loop.py",
            ),
            ("tool|react_agent|prebuilt", "18", "pregel/_tools.py"),
            (
                "schema|config|validation|pydantic|_get_graph|xray",
                "03",
                "graph/state.py",
            ),
            ("send|_join|fan_|branch|edge|defer", "09", "pregel/_algo.py"),
        ]:
            if re.search(pattern, case):
                return num, CORE + file
        return "09", CORE + "pregel/_loop.py"
    raise ValueError(path)


# Start with a narrow seam. Exact behavior and signatures always come from the case.
HINT = {
    "02": "Distinguish no write, an explicit None and an empty batch. Compare the return flag as well as the next read.",
    "03": "Keep the Python signature and introspection visible. Check which keys or callbacks survive coercion and when validation fires.",
    "04": "Follow the actual tag or cache key through both directions. Keep allowlists, warnings and deletion boundaries observable.",
    "05": "Track the thread, namespace, parent and checkpoint ID separately. Read back through a fresh accessor.",
    "06": "Use the specified SQL driver and fixture. Check the persisted rows and schema through its real connection after commit.",
    "07": "Match the exact upstream override set. Verify absent capabilities separately from the extended test-only run in RUNBOOK.",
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
