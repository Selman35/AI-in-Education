"""Regression tests for pseudonymous pilot-notebook provisioning."""

from __future__ import annotations

import importlib.util
import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
MODULE_PATH = ROOT / "tools" / "create_pilot_notebook.py"
SPEC = importlib.util.spec_from_file_location("create_pilot_notebook", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
creator = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(creator)


class PilotNotebookProvisioningTests(unittest.TestCase):
    def test_server_provisioning_uses_pseudonymous_folder_and_filename(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            workspace_root = Path(directory) / "students"
            arguments = [
                "create_pilot_notebook.py",
                "aaa100",
                "--student-id",
                "aaa100",
                "--student-workspaces-root",
                str(workspace_root),
            ]
            with patch.object(sys, "argv", arguments):
                creator.main()

            output = workspace_root / "aaa100" / "aaa100_study.ipynb"
            self.assertTrue(output.is_file())
            notebook = json.loads(output.read_text(encoding="utf-8"))
            cell_keys = [
                cell.get("metadata", {}).get("analytics_cell_key")
                for cell in notebook["cells"]
            ]
            self.assertEqual(len(notebook["cells"]), 15)
            self.assertNotIn("course_header", cell_keys)
            self.assertNotIn("participant_id", cell_keys)
            self.assertEqual(
                notebook["metadata"]["student_analytics"]["participant_id"],
                "aaa100",
            )
            self.assertIn("assignment_authoring", notebook["metadata"])
            reflection = next(
                cell
                for cell in notebook["cells"]
                if cell["metadata"].get("analytics_cell_key") == "final_reflection"
            )
            self.assertEqual(
                reflection["metadata"]["assignment_authoring"]["policy"],
                {
                    "source_editable": True,
                    "executable": True,
                    "deletable": False,
                    "movable": False,
                },
            )

    def test_server_provisioning_rejects_mismatched_identifiers(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            arguments = [
                "create_pilot_notebook.py",
                "aaa100",
                "--student-id",
                "bbb100",
                "--student-workspaces-root",
                str(Path(directory) / "students"),
            ]
            with patch.object(sys, "argv", arguments):
                with self.assertRaisesRegex(ValueError, "must be the same"):
                    creator.main()


if __name__ == "__main__":
    unittest.main()
