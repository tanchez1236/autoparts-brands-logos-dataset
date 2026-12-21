from __future__ import annotations

import subprocess
import unittest
from unittest.mock import patch

from tools.logo_manager import app


class PublishChangesTests(unittest.TestCase):
    def test_creates_commit_and_pushes(self) -> None:
        responses = [
            subprocess.CompletedProcess([], 0, "main\n", ""),
            subprocess.CompletedProcess([], 0, "", ""),
            subprocess.CompletedProcess([], 1, "", ""),
            subprocess.CompletedProcess([], 0, "", ""),
            subprocess.CompletedProcess([], 0, "", ""),
            subprocess.CompletedProcess([], 0, "abc123\n", ""),
            subprocess.CompletedProcess([], 0, "", ""),
        ]

        with (
            patch.object(app, "_sync_brand_list"),
            patch.object(app, "_run_python") as run_python,
            patch.object(app, "_run_git", side_effect=responses) as run_git,
        ):
            result = app._publish_changes()

        self.assertEqual(result, {"branch": "main", "commit": "abc123", "published": True})
        self.assertEqual(run_git.call_count, 7)
        self.assertEqual(run_git.call_args_list[-1].args, ("push", "origin", "HEAD"))
        self.assertEqual(run_python.call_count, 2)

    def test_pushes_without_creating_empty_commit(self) -> None:
        responses = [
            subprocess.CompletedProcess([], 0, "main\n", ""),
            subprocess.CompletedProcess([], 0, "", ""),
            subprocess.CompletedProcess([], 0, "", ""),
            subprocess.CompletedProcess([], 0, "", ""),
        ]

        with (
            patch.object(app, "_sync_brand_list"),
            patch.object(app, "_run_python") as run_python,
            patch.object(app, "_run_git", side_effect=responses) as run_git,
        ):
            result = app._publish_changes()

        self.assertEqual(result, {"branch": "main", "commit": None, "published": True})
        self.assertEqual(run_git.call_count, 4)
        self.assertEqual(run_python.call_count, 2)


if __name__ == "__main__":
    unittest.main()
