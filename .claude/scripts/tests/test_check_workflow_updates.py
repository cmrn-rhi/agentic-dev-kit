#!/usr/bin/env python
# version: 1.0.0 | updated: 2026-12-15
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


if __name__ == "__main__":
    unittest.main()
