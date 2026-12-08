from __future__ import annotations

import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.request
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from catalog import PatternCatalog
from live_debugger import run_java, run_python
from programs.java_catalog import JAVA_PROGRAMS
from programs.python_catalog import PYTHON_PROGRAMS
from runManuallyUi import create_server


class DesignPatternsTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = PatternCatalog()

    def test_catalog_has_all_gof_patterns(self) -> None:
        self.assertEqual([len(group["items"]) for group in self.catalog.groups], [5, 7, 11])
        self.assertEqual(len(self.catalog.patterns), 23)
        self.assertEqual(len(self.catalog.by_id), 23)
        for pattern in self.catalog.patterns:
            with self.subTest(pattern=pattern["id"]):
                self.assertTrue(pattern["intent"])
                self.assertTrue(pattern["roles"])
                self.assertTrue(pattern["useCases"])
                self.assertTrue(pattern["tradeoffs"])

    def test_every_language_has_every_pattern(self) -> None:
        ids = set(self.catalog.by_id)
        self.assertEqual(set(JAVA_PROGRAMS), ids)
        self.assertEqual(set(PYTHON_PROGRAMS), ids)
        for source in [*JAVA_PROGRAMS.values(), *PYTHON_PROGRAMS.values()]:
            self.assertGreaterEqual(len(source.splitlines()), 5)

    def test_all_python_programs_execute(self) -> None:
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for pattern_id, source in PYTHON_PROGRAMS.items():
                with self.subTest(pattern=pattern_id):
                    path = root / f"{pattern_id}.py"
                    path.write_text(source, encoding="utf-8")
                    completed = subprocess.run(
                        [sys.executable, str(path)],
                        capture_output=True,
                        text=True,
                        timeout=10,
                        check=False,
                    )
                    self.assertEqual(completed.returncode, 0, completed.stderr)

    def test_all_java_programs_compile_and_execute(self) -> None:
        import shutil
        javac, java = shutil.which("javac"), shutil.which("java")
        if not javac or not java:
            self.skipTest("JDK is unavailable")
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for pattern_id, source in JAVA_PROGRAMS.items():
                with self.subTest(pattern=pattern_id):
                    folder = root / pattern_id
                    folder.mkdir()
                    path = folder / "Main.java"
                    path.write_text(source, encoding="utf-8")
                    compiled = subprocess.run(
                        [javac, str(path)],
                        capture_output=True,
                        text=True,
                        timeout=30,
                        check=False,
                    )
                    self.assertEqual(compiled.returncode, 0, compiled.stderr)
                    executed = subprocess.run(
                        [java, "-cp", str(folder), "Main"],
                        capture_output=True,
                        text=True,
                        timeout=10,
                        check=False,
                    )
                    self.assertEqual(executed.returncode, 0, executed.stderr)

    def test_python_live_trace_has_events(self) -> None:
        result = run_python(PYTHON_PROGRAMS["observer"])
        self.assertTrue(result["ok"])
        self.assertTrue(result["events"])
        self.assertTrue(any(event["locals"] for event in result["events"]))

    def test_java_live_trace_when_jdb_exists(self) -> None:
        import shutil
        if not shutil.which("jdb") or not shutil.which("javac"):
            self.skipTest("JDB is unavailable")
        result = run_java(JAVA_PROGRAMS["observer"])
        self.assertTrue(result["ok"], result["error"])
        self.assertGreater(len(result["events"]), 1)

    def test_manual_cli_list_and_show_program(self) -> None:
        completed = subprocess.run(
            [sys.executable, str(ROOT / "runManually.py"), "--list", "--language", "java"],
            capture_output=True, text=True, check=False, timeout=30,
        )
        self.assertEqual(completed.returncode, 0, completed.stderr)
        self.assertIn("Creational Patterns", completed.stdout)
        shown = subprocess.run(
            [
                sys.executable, str(ROOT / "runManually.py"),
                "--language", "python",
                "--pattern", "observer",
                "--show-program",
            ],
            capture_output=True, text=True, check=False, timeout=30,
        )
        self.assertEqual(shown.returncode, 0, shown.stderr)
        self.assertIn("Complete Python program: Observer", shown.stdout)
        self.assertIn("Use cases", shown.stdout)

    def test_ui_catalog_api_and_quit(self) -> None:
        server = create_server()
        thread = threading.Thread(target=server.serve_forever, daemon=True)
        thread.start()
        base = f"http://127.0.0.1:{server.server_port}"
        try:
            with urllib.request.urlopen(base + "/", timeout=5) as response:
                page = response.read().decode()
            self.assertIn("Search topics", page)
            self.assertIn("Quit server", page)
            self.assertIn("never executed", page)
            self.assertIn("Latest Updates", page)
            with mock.patch("runManuallyUi.check_latest_updates", return_value={
                "academy": "test", "checked_at": "now", "status": "fallback",
                "online": False, "sources": [], "limitation": "test",
            }):
                with urllib.request.urlopen(base + "/api/latest-updates", timeout=5) as response:
                    self.assertEqual(__import__("json").load(response)["status"], "fallback")
            with urllib.request.urlopen(base + "/api/catalog", timeout=5) as response:
                payload = __import__("json").loads(response.read())
            ids = {topic["id"] for group in payload["groups"] for topic in group["topics"]}
            self.assertEqual(ids, set(self.catalog.by_id))
            for topic_id in ids:
                with urllib.request.urlopen(base + "/api/topic/" + topic_id, timeout=5) as response:
                    topic = __import__("json").loads(response.read())
                self.assertEqual(
                    {item["code"] for item in topic["examples"]},
                    {JAVA_PROGRAMS[topic_id], PYTHON_PROGRAMS[topic_id]},
                )
            request = urllib.request.Request(base + "/quit", method="POST")
            with urllib.request.urlopen(request, timeout=5) as response:
                self.assertEqual(response.status, 200)
            thread.join(5)
            self.assertFalse(thread.is_alive())
        finally:
            server.shutdown()
            server.server_close()
            thread.join(5)


if __name__ == "__main__":
    unittest.main()
