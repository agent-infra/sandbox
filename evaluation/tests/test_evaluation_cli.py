"""Run the evaluation CLI against temporary datasets without a live provider."""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

EVALUATION = Path(__file__).resolve().parents[1]
VALID_DATASET = "<evaluation><task><prompt>Ready?</prompt><response>yes</response></task></evaluation>"


class TestEvaluationCLI(unittest.TestCase):
    def setUp(self) -> None:
        self.root = Path(self.enterContext(tempfile.TemporaryDirectory()))
        self.dataset = self.root / "dataset"
        self.dataset.mkdir()
        # The CLI locates both datasets and reports relative to main.py.
        for name in ("main.py", "dataset_parser.py"):
            shutil.copy(EVALUATION / name, self.root)
        (self.root / "agent_loop.py").write_text(
            """class BaseAgentLoop:
    def __init__(self, **kwargs):
        print("Created test agent")

    async def run(self, prompt, tools):
        return "<response>no</response>", {}

AzureOpenAIAgentLoop = OpenAIAgentLoop = BaseAgentLoop
"""
        )

    def run_cli(self, *args: str, expected_status: int) -> str:
        result = subprocess.run(
            [sys.executable, "main.py", *args],
            cwd=self.root,
            env={
                **os.environ,
                "MCP_SERVER_URL": "",
                "PYTHON_DOTENV_DISABLED": "1",
                "PYTHONUTF8": "1",
            },
            capture_output=True,
            check=False,
            encoding="utf-8",
            timeout=30,
        )
        self.assertEqual(
            result.returncode, expected_status, result.stdout + result.stderr
        )
        return result.stdout

    def test_full_filename_and_zero_score_are_successful(self) -> None:
        path = self.dataset / "evaluation_basic.xml"
        path.write_text(VALID_DATASET)
        output = self.run_cli("--eval", path.name, expected_status=0)
        self.assertIn("1 successful, 0 failed", output)
        (report,) = self.root.rglob("evaluation_basic.md")
        self.assertIn("0/1", report.read_text())
        path.write_text("<evaluation>")
        self.run_cli("--eval", "basic", expected_status=1)
        self.assertIn("0/1", report.read_text())

    def test_missing_selection_or_empty_directory_fails(self) -> None:
        self.assertIn(
            "file not found", self.run_cli("--eval", "missing", expected_status=1)
        )
        self.assertIn("No evaluation files", self.run_cli(expected_status=1))

    def test_no_runnable_tasks_fails_before_agent_setup(self) -> None:
        (self.dataset / "evaluation_empty.xml").write_text("<evaluation/>")
        output = self.run_cli("--eval", "empty.xml", expected_status=1)
        self.assertIn("No runnable evaluation tasks", output)
        self.assertNotIn("Created test agent", output)
        self.assertFalse(list(self.root.rglob("*.md")))

    def test_batch_continues_after_bad_xml_and_only_reports_valid_files(self) -> None:
        (self.dataset / "evaluation_bad.xml").write_text("<evaluation>")
        (self.dataset / "evaluation_good.xml").write_text(VALID_DATASET)
        output = self.run_cli(expected_status=1)
        self.assertIn("1 successful, 1 failed", output)
        self.assertEqual(
            [p.name for p in self.root.rglob("*.md")], ["evaluation_good.md"]
        )
