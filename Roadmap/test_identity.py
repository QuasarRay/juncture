"""Regression and negative controls for the planning tools. No candidate code executes."""

import ast
import csv
import io
import json
import subprocess
import tempfile
import unittest
from collections import Counter
from pathlib import Path

import identity
from catalog import ROOT, SOURCE, read
from collect import PIN
from identity_prompts import destination, links
from routing import CORE, SAVERS, detected


def git(root, *args):
    return subprocess.check_output(["git", *args], cwd=root, text=True).strip()


class ContractTests(unittest.TestCase):
    def test_baseline_and_oracle(self):
        self.assertEqual(identity.compare_tree(SOURCE, PIN), [])
        changes = identity.compare_tree(ROOT.parent, identity.START)
        self.assertEqual(
            Counter(msg for _, msg in changes),
            {
                "missing path": 709,
                "extra path": 454,
                "frozen file changed": 2,
                "review changed notice": 1,
                "review changed root": 2,
            },
        )
        self.assertEqual({p for p, _ in changes}, {r["path"] for r in read("layout")})

    def test_previous_assignments(self):
        for name in ("pytest", "imports", "snapshots", "sources", "other"):
            current = read(name)
            old = git(
                ROOT.parent, "show", f"{identity.START}:Roadmap/inventory/{name}.tsv"
            )
            previous = list(csv.DictReader(io.StringIO(old), delimiter="\t"))
            self.assertEqual(len(current), len(previous))
            for before, after in zip(previous, current, strict=True):
                for key, value in before.items():
                    if name == "other" and key in ("target", "check"):
                        continue
                    self.assertEqual(
                        after[key], "" if value == "-" else value, (name, key, after)
                    )
        from catalog import steps

        before = git(ROOT.parent, "show", f"{identity.START}:Roadmap/STEPS.md")
        old_ids = {
            line.split("**")[1]
            for line in before.splitlines()
            if line.startswith("- [ ] **")
        }
        self.assertEqual(len(old_ids), 202)
        self.assertTrue(old_ids.issubset(steps()[1]))

    def test_surface(self):
        path = CORE + "graph/state.py"
        original = (SOURCE / path).read_bytes()
        for old, new in [
            (b"debug: bool = False", b"debug: bool = True"),
            (b"def add_node(", b"def addNode("),
            (b"    @overload\n", b""),
            (b"        *,\n", b""),
            (b"    def compile(", b"    async def compile("),
            (b'CompiledStateGraph")', b'CompiledStateGraph", "CompiledGraph")'),
            (b" -> Self:", b" -> None:"),
        ]:
            with self.subTest(old=old):
                changed = original.replace(old, new, 1)
                self.assertNotEqual(changed, original)
                self.assertTrue(identity.compare_file(path, original, changed))
        guards = b"if TYPE_CHECKING:\n    from langgraph.graph import StateGraph\n"
        self.assertTrue(
            identity.compare_file(
                path, guards, guards.replace(b"TYPE_CHECKING", b"True")
            )
        )
        self.assertTrue(
            identity.compare_file(
                path, original, original + b"\nOldGraph = StateGraph\n"
            )
        )
        self.assertTrue(
            identity.compare_file(path, b"x = 1\ny = 2\n", b"y = 2\nx = 1\n")
        )
        # Bodies deliberately remain the runtime and provenance gates' responsibility.
        self.assertFalse(
            identity.compare_file(
                path, b"def f(x): return x\n", b"def f(x): return 3\n"
            )
        )
        self.assertFalse(
            identity.compare_file(
                path,
                b"def f(x):\n    return x\n",
                b"def f(x):\n    # Native dispatch is optional.\n    return x\n",
            )
        )
        self.assertTrue(
            identity.compare_file(
                "libs/cli/pyproject.toml",
                b'[project]\nname="langgraph-cli"',
                b'[project]\nname="juncture-cli"',
            )
        )
        self.assertTrue(identity.compare_file("libs/cli/tests/agent.py", b"x", b"y"))

    def test_empty_owners(self):
        names = {r["path"] for r in read("surface")}
        files = [
            r
            for r in read("layout")
            if r["policy"] == "owner" and r["path"] not in names
        ]
        self.assertEqual(
            [r["id"] for r in files], ["F0168", "F0360", "F0404", "F0436", "F0602"]
        )
        for row in files:
            path = row["path"]
            data = (SOURCE / path).read_bytes()
            self.assertTrue(identity.compare_file(path, data, data + b"\npass\n"))
            self.assertFalse(identity.compare_file(path, data, data))

    def test_api_alignment(self):
        by_id = {r["id"]: r for r in read("native")}
        _, _, symbols, _ = links()
        for key, expected in [
            ("N0992", "A05563"),
            ("N0965", "A03905"),
            ("N0984", "A03913"),
            ("N2629", "A01348"),
        ]:
            self.assertIn(expected, symbols[destination(by_id[key])])
        self.assertIsNone(destination(by_id["N0968"]))
        modules = {
            r["owner"] for r in read("layout") if r["action"] != "remove" and r["owner"]
        }
        self.assertEqual(len(modules), 208)
        declarations = read("surface")
        for r in declarations:
            self.assertIn(r["module"], modules)
            self.assertTrue(json.loads('"' + r["contract"] + '"'))
        self.assertEqual(
            len(symbols[CORE + "graph/state.py", "StateGraph.add_node"]), 5
        )
        self.assertEqual(len(symbols[CORE + "pregel/main.py", "Pregel.ainvoke"]), 4)

    def test_actual_capabilities(self):
        classes = {
            "memory": "InMemorySaver",
            "sqlite": "AsyncSqliteSaver",
            "postgres": "AsyncPostgresSaver",
        }
        # Cross-check the capability-to-method mapping and concrete override sets at this pin.
        spec = (
            SOURCE
            / "libs/checkpoint-conformance/langgraph/checkpoint/conformance/capabilities.py"
        )
        module = ast.parse(spec.read_bytes())
        pairs = next(
            n.value
            for n in module.body
            if isinstance(n, ast.AnnAssign) and n.target.id == "_CAPABILITY_METHOD_MAP"
        )
        methods = {
            k.attr.lower(): v.value
            for k, v in zip(pairs.keys, pairs.values, strict=True)
        }
        self.assertEqual(len(methods), 10)
        for provider, name in classes.items():
            src = ast.parse((SOURCE / SAVERS[provider]).read_bytes())
            cls = next(
                n for n in src.body if isinstance(n, ast.ClassDef) and n.name == name
            )
            overrides = {
                n.name
                for n in cls.body
                if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))
            }
            for cap, method in methods.items():
                self.assertEqual(
                    method in overrides, detected(provider, cap), (name, cap)
                )
        rows = [r for r in read("other") if r["id"].startswith("C")]
        self.assertEqual(len(rows), 429)
        self.assertEqual(
            Counter(
                r["lane"] for r in rows if r["check"].startswith("Product callback.")
            ),
            {"memory": 120, "sqlite": 69, "postgres": 77},
        )

    def test_wrong_mode_case_and_extra_path(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            git(root, "init", "-q")
            name = "examples/delta-channel-dump/dump.py"
            file = root / name
            file.parent.mkdir(parents=True)
            file.write_bytes((SOURCE / name).read_bytes())
            git(root, "add", "-f", name)
            git(root, "update-index", "--chmod=-x", name)
            wrong = git(root, "write-tree")
            self.assertIn(
                "wrong Git mode", identity.compare_tree(root, wrong, name)[0][1]
            )
            git(root, "mv", name, "examples/delta-channel-dump/DUMP.PY")
            changes = identity.compare_tree(root, git(root, "write-tree"))
            self.assertIn((name, "missing path"), changes)
            self.assertIn(
                ("examples/delta-channel-dump/DUMP.PY", "extra path"), changes
            )

    def test_pairing(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            git(root, "init", "-q")
            empty = git(root, "write-tree")

            def rev(message, *parents):
                return git(
                    root,
                    "-c",
                    "user.name=Fixture",
                    "-c",
                    "user.email=fixture@example.invalid",
                    "commit-tree",
                    empty,
                    "-m",
                    message,
                    *parents,
                )

            first = rev("fixture")
            native = rev("native")
            pair = rev("test\n\nNative-Source: " + native, "-p", first, "-p", native)
            self.assertEqual(identity.native_input(root, pair), native)
            with self.assertRaises(ValueError):
                identity.native_input(root, first)
            for msg in (
                "missing",
                "wrong\n\nNative-Source: " + first,
                "double\n\nNative-Source: " + native + "\nNative-Source: " + native,
            ):
                with self.assertRaises(ValueError):
                    identity.native_input(root, rev(msg, "-p", first, "-p", native))

    def test_native_paths(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            git(root, "init", "-q")
            members = []
            paths = identity.native_paths()
            self.assertEqual(len(paths), 199)
            for path in sorted(paths):
                dest = root / path
                dest.parent.mkdir(parents=True, exist_ok=True)
                if path.endswith("/Cargo.toml"):
                    members.append(str(Path(path).parent))
                    name, version = identity.project_identity(path)
                    dest.write_text(
                        f'[package]\nname = "{name}"\nversion = "{version}"\n'
                    )
                else:
                    dest.write_text(
                        "# Fixture\n"
                        if path == "Cargo.lock"
                        else "// File-layout fixture only\n"
                    )
            (root / "Cargo.toml").write_text(
                '[workspace]\nresolver = "2"\nmembers = ' + json.dumps(members)
            )
            git(root, "add", "-f", ".")
            self.assertEqual(identity.compare_native(root, git(root, "write-tree")), [])
            (root / "libs/cli/Cargo.toml").write_text(
                '[package]\nname = "juncture-cli"\n'
            )
            (root / "extra.rs").write_text("// surplus")
            git(root, "rm", "-q", "--cached", "libs/langgraph/langgraph/graph/state.rs")
            git(root, "add", "libs/cli/Cargo.toml", "extra.rs")
            issues = identity.compare_native(root, git(root, "write-tree"))
            self.assertEqual(len(issues), 4)
            self.assertIn(("extra.rs", "extra native path"), issues)
            self.assertIn(
                ("libs/langgraph/langgraph/graph/state.rs", "missing native path"),
                issues,
            )
            self.assertTrue(any("wrong package name" in reason for _, reason in issues))


if __name__ == "__main__":
    unittest.main()
