"""Tests for asc_version_state.py's classification of App Store versions."""

from __future__ import annotations

from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

from asc_version_state import classify  # noqa: E402


def version(**attributes: str) -> dict:
    return {"type": "appStoreVersions", "id": "1", "attributes": attributes}


class ClassifyTest(unittest.TestCase):
    def test_missing(self) -> None:
        self.assertEqual(classify([]), "missing")

    def test_editable(self) -> None:
        for state in ("PREPARE_FOR_SUBMISSION", "DEVELOPER_REJECTED", "REJECTED"):
            with self.subTest(state=state):
                self.assertEqual(classify([version(appVersionState=state)]), "editable")

    def test_locked(self) -> None:
        self.assertEqual(
            classify([version(appVersionState="WAITING_FOR_REVIEW")]),
            "locked WAITING_FOR_REVIEW",
        )

    def test_falls_back_to_app_store_state(self) -> None:
        self.assertEqual(
            classify([version(appStoreState="PREPARE_FOR_SUBMISSION")]), "editable"
        )
        self.assertEqual(
            classify([version(appStoreState="IN_REVIEW")]), "locked IN_REVIEW"
        )

    def test_unknown_state_is_locked(self) -> None:
        self.assertEqual(classify([version()]), "locked UNKNOWN")


if __name__ == "__main__":
    unittest.main()
