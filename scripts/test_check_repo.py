"""Tests for check_repo.py: a repo made from templates/repo passes, and each
kind of drift is reported."""

from __future__ import annotations

import contextlib
import io
from pathlib import Path
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parent))

import check_repo  # noqa: E402

TEMPLATES = Path(__file__).resolve().parent.parent / "templates"

REPLACEMENTS = {
    "BUNDLEID": "com.example.sample",
    "SCHEME": "Sample",
    "NAME": "Sample",
    "REPO": "Sample",
    "YYYY-MM-DD": "2026-12-01",
}


class CheckRepoTest(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = self.tmp / "Sample"
        shutil.copytree(TEMPLATES / "repo", self.repo)
        shared = (TEMPLATES / "CLAUDE.shared.md").read_text(encoding="utf-8")
        for path in self.repo.rglob("*"):
            if not path.is_file() or path.suffix in (".png", ".xcprivacy"):
                continue
            text = path.read_text(encoding="utf-8")
            # Shared files are copied unchanged; only the app's own files are filled in.
            if path.name not in ("Fastfile", "dependabot.yml", "Gemfile"):
                for old, new in REPLACEMENTS.items():
                    text = text.replace(old, new)
            text = text.replace("SHARED_RULES", shared.strip())
            path.write_text(text, encoding="utf-8")

    def tearDown(self) -> None:
        shutil.rmtree(self.tmp)

    def run_check(self) -> check_repo.Report:
        with contextlib.redirect_stdout(io.StringIO()):
            return check_repo.check(self.repo)

    def messages(self) -> str:
        report = self.run_check()
        return "\n".join(f"{p}: {m}" for p, m in report.errors)

    def edit(self, rel: str, old: str, new: str) -> None:
        path = self.repo / rel
        text = path.read_text(encoding="utf-8")
        self.assertIn(old, text)
        path.write_text(text.replace(old, new), encoding="utf-8")

    def test_template_passes(self) -> None:
        report = self.run_check()
        self.assertEqual(report.errors, [])
        self.assertEqual(report.warnings, [])

    def test_unreleased_section(self) -> None:
        self.edit("CHANGELOG.md", "## [0.1.0]", "## [Unreleased]\n\n## [0.1.0]")
        self.assertIn("Unreleased", self.messages())

    def test_version_without_changelog_section(self) -> None:
        self.edit(
            "project.yml", 'MARKETING_VERSION: "0.1.0"', 'MARKETING_VERSION: "0.2.0"'
        )
        self.assertIn("no section for MARKETING_VERSION 0.2.0", self.messages())

    def test_real_team_id(self) -> None:
        self.edit("project.yml", '"YOUR_TEAM_ID"', '"AB12CD34EF"')
        self.assertIn("DEVELOPMENT_TEAM", self.messages())

    def test_old_deployment_target(self) -> None:
        self.edit("project.yml", 'iOS: "27.0"', 'iOS: "18.0"')
        self.assertIn("deployment target 18.0", self.messages())

    def test_caller_without_shared_workflow(self) -> None:
        self.edit(
            ".github/workflows/build.yml",
            "BisMan-Catholic/.github/.github/workflows/app-build.yml@main",
            "./.github/workflows/local.yml",
        )
        self.assertIn("app-build.yml@main", self.messages())

    def test_testflight_without_secrets(self) -> None:
        self.edit(".github/workflows/testflight.yml", "    secrets: inherit\n", "")
        self.assertIn("secrets: inherit", self.messages())

    def test_retired_files(self) -> None:
        (self.repo / "SECURITY.md").write_text("x", encoding="utf-8")
        (self.repo / ".github" / "workflows" / "ci.yml").write_text(
            "x", encoding="utf-8"
        )
        messages = self.messages()
        self.assertIn("SECURITY.md", messages)
        self.assertIn("ci.yml", messages)

    def test_committed_project_and_key(self) -> None:
        (self.repo / "Sample.xcodeproj").mkdir()
        (self.repo / "AuthKey_X.p8").write_text("x", encoding="utf-8")
        messages = self.messages()
        self.assertIn("XcodeGen", messages)
        self.assertIn("App Store Connect key", messages)

    def test_missing_privacy_manifest(self) -> None:
        (self.repo / "Resources" / "PrivacyInfo.xcprivacy").unlink()
        self.assertIn("privacy manifest", self.messages())

    def test_shared_block_drift(self) -> None:
        self.edit("CLAUDE.md", "Ask Donavan before every push.", "Push whenever.")
        self.assertIn("shared rules block differs", self.messages())

    def test_readme_section_missing(self) -> None:
        self.edit("README.md", "## Requirements", "## Needs")
        self.assertIn("'## Requirements'", self.messages())

    def test_placeholder_left(self) -> None:
        self.edit("README.md", "Sample icon", "NAME icon")
        self.assertIn("placeholder NAME", self.messages())

    def test_appfile_mismatch(self) -> None:
        self.edit("fastlane/Appfile", "com.example.sample", "com.example.other")
        self.assertIn("doesn't match APP_BUNDLE_ID", self.messages())

    def test_old_org_links_warn(self) -> None:
        self.edit(
            "README.md",
            "https://github.com/BisMan-Catholic/Sample/issues",
            "https://github.com/bisman-automations/Sample/issues",
        )
        report = self.run_check()
        self.assertEqual(report.errors, [])
        self.assertTrue(any("bisman-automations" in m for _, m in report.warnings))

    def test_screenshots_caller_without_secrets(self) -> None:
        self.edit(".github/workflows/screenshots.yml", "    secrets: inherit\n", "")
        self.assertIn("screenshots.yml: needs 'secrets: inherit'", self.messages())

    def test_screenshots_caller_is_optional(self) -> None:
        (self.repo / ".github" / "workflows" / "screenshots.yml").unlink()
        self.assertEqual(self.run_check().errors, [])

    def test_testflight_may_call_local_screenshots(self) -> None:
        self.edit(
            ".github/workflows/testflight.yml",
            "  # screenshots:\n  #   needs: testflight\n  #   uses: ./.github/workflows/screenshots.yml",
            "  screenshots:\n    needs: testflight\n    uses: ./.github/workflows/screenshots.yml\n    secrets: inherit",
        )
        self.assertEqual(self.run_check().errors, [])

    def test_caller_using_third_party_action(self) -> None:
        self.edit(
            ".github/workflows/validate.yml",
            "    uses: BisMan-Catholic/.github/.github/workflows/app-validate.yml@main",
            "    uses: BisMan-Catholic/.github/.github/workflows/app-validate.yml@main\n"
            "  other:\n    uses: someone/else/.github/workflows/x.yml@v1",
        )
        self.assertIn("callers only call shared workflows", self.messages())

    def test_gitignore_with_trailing_slash(self) -> None:
        self.edit(".gitignore", "*.xcodeproj\n", "*.xcodeproj/\n")
        self.assertEqual(self.run_check().errors, [])

    def test_undated_first_release_warns(self) -> None:
        self.edit("CHANGELOG.md", "## [0.1.0] - 2026-12-01", "## [0.1.0] - Unreleased")
        report = self.run_check()
        self.assertEqual(report.errors, [])
        self.assertTrue(any("isn't dated yet" in m for _, m in report.warnings))

    def test_undated_older_release_fails(self) -> None:
        self.edit(
            "CHANGELOG.md",
            "## [0.1.0] - 2026-12-01",
            "## [0.2.0] - 2026-12-02\n\n### Fixed\n- x\n\n## [0.1.0] - Unreleased",
        )
        self.edit(
            "project.yml", 'MARKETING_VERSION: "0.1.0"', 'MARKETING_VERSION: "0.2.0"'
        )
        self.assertIn("[0.1.0] should be", self.messages())


if __name__ == "__main__":
    unittest.main()
