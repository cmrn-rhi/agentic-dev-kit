#!/usr/bin/env python
# version: 1.1.0 | updated: 2026-12-17
"""Tests for compare_components in check_workflow_updates.py."""

from __future__ import annotations

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from check_workflow_updates import compare_components  # noqa: E402


class CompareComponentsTests(unittest.TestCase):
    def test_newer_and_new_reported(self) -> None:
        local = {"components": {"a": {"version": "1.0.0"}}}
        remote = {"components": {"a": {"version": "1.1.0"}, "b": {"version": "1.0.0"}}}
        out = compare_components(local, remote)
        self.assertEqual(len(out), 2)
        self.assertTrue(any("a: 1.0.0 -> 1.1.0" in line for line in out))
        self.assertTrue(any("b: NEW" in line for line in out))

    def test_skipped_component_ignored(self) -> None:
        local = {"components": {"a": {"version": "1.0.0", "skipped": True}}}
        remote = {"components": {"a": {"version": "2.0.0"}}}
        self.assertEqual(compare_components(local, remote), [])

    def test_unskipped_component_still_reported(self) -> None:
        local = {"components": {"a": {"version": "1.0.0", "skipped": False}}}
        remote = {"components": {"a": {"version": "2.0.0"}}}
        self.assertEqual(len(compare_components(local, remote)), 1)

    RETIRED = {"commands/resume": {"replaced_by": "commands/warm-up", "since": "2026-12-17",
                                   "files": [".claude/commands/resume.md"]}}
    LINE = "- commands/resume: RETIRED (replaced by commands/warm-up)"

    def test_retired_installed_reported(self) -> None:
        local = {"components": {"commands/resume": {"version": "1.0.0"}}}
        remote = {"components": {}, "retired": self.RETIRED}
        self.assertEqual(compare_components(local, remote), [self.LINE])

    def test_retired_without_replacement(self) -> None:
        local = {"components": {"commands/resume": {"version": "1.0.0"}}}
        remote = {"components": {}, "retired": {"commands/resume": {"since": "2026-12-17", "files": []}}}
        self.assertEqual(compare_components(local, remote), ["- commands/resume: RETIRED"])

    def test_retired_not_installed_silent(self) -> None:
        self.assertEqual(compare_components({"components": {}}, {"components": {}, "retired": self.RETIRED}), [])

    def test_retired_skipped_still_reported(self) -> None:
        local = {"components": {"commands/resume": {"version": "1.0.0", "skipped": True}}}
        self.assertEqual(compare_components(local, {"components": {}, "retired": self.RETIRED}), [self.LINE])

    def test_retired_not_a_dict_ignored(self) -> None:
        local = {"components": {"x": {"version": "1.0.0"}}}
        self.assertEqual(compare_components(local, {"components": {}, "retired": ["x"]}), [])

    def test_retired_entry_not_a_dict_has_no_replacement(self) -> None:
        local = {"components": {"x": {"version": "1.0.0"}}}
        self.assertEqual(compare_components(local, {"components": {}, "retired": {"x": "oops"}}), ["- x: RETIRED"])

    def test_remote_without_components(self) -> None:
        local = {"components": {"commands/resume": {"version": "1.0.0"}}}
        self.assertEqual(compare_components(local, {"retired": self.RETIRED}), [self.LINE])


if __name__ == "__main__":
    unittest.main()
