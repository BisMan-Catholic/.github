#!/usr/bin/env python3
"""Check a BisMan-Catholic app repo against the shared standards.

Usage:
    python scripts/check_repo.py PATH_TO_REPO [--github] [--name REPO] [--project-dir DIR]

--project-dir is the folder (inside the repo) with project.yml, for an app that
isn't at the top of its repository. Everything else (fastlane/, docs,
.github/) is always at the top.

Run it from a checkout of BisMan-Catholic/.github (CI does this in the
"standards" job of app-validate.yml). It needs only the Python standard library.

Each finding is an error (the repo is out of step and CI fails) or a warning
(worth a look, CI stays green). --github prints them as workflow annotations.

What "in step" means is written down in this repo's README.md ("Standards")
and the files under templates/repo/. When you change a standard, change the
template, this checker, its tests and the README together, then bring every
repo along.
"""

from __future__ import annotations

import argparse
from pathlib import Path
import re
import sys

ORG = "BisMan-Catholic"
OLD_ORG = "bisman-automations"
OWNER = "@donavanbecker"
MIN_OS = 27

# A workflow that isn't a shared caller, such as a server deploy, is accepted
# when its first lines say so with this marker and why.
REPO_SPECIFIC = "# Repo-specific:"

PROJECT_DIR = ""  # set by check(): "" or "ios/"
TEAM_PLACEHOLDER = "YOUR_TEAM_ID"

HERE = Path(__file__).resolve().parent.parent
TEMPLATES = HERE / "templates"

# The thin caller workflows every repo has, and the shared workflow each calls.
CALLERS = {
    "build.yml": "app-build.yml",
    "validate.yml": "app-validate.yml",
    "draft-release.yml": "app-draft-release.yml",
    "testflight.yml": "app-testflight.yml",
    "app-store-release.yml": "app-store-release.yml",
}

# Optional callers: an app has them only if it uses that shared workflow.
OPTIONAL_CALLERS = {
    "screenshots.yml": "app-screenshots.yml",
    "android-play.yml": "android-play.yml",
    "android-play-assets.yml": "android-play-assets.yml",
}

# Workflow files from the per-repo layout, replaced by the callers.
RETIRED_WORKFLOWS = {"ci.yml", "release.yml", "release-check.yml"}

# Shared workflows whose callers may name each organization secret instead of
# 'secrets: inherit', so the workflow gets only the secrets it uses (and the
# caller can add one of its own, such as GRADLE_PROPERTIES). The names that
# must all be there.
ASC_SECRETS = ("ASC_KEY_ID", "ASC_ISSUER_ID", "ASC_KEY_P8")
PASSED_BY_NAME = {
    "app-testflight.yml": (*ASC_SECRETS, "APPLE_TEAM_ID"),
    "app-store-release.yml": ASC_SECRETS,
    "app-screenshots.yml": ASC_SECRETS,
    "android-play.yml": (
        "PLAY_UPLOAD_KEYSTORE",
        "PLAY_UPLOAD_KEYSTORE_PASSWORD",
        "PLAY_UPLOAD_KEY_ALIAS",
        "PLAY_UPLOAD_KEY_PASSWORD",
        "PLAY_SERVICE_ACCOUNT_JSON",
    ),
}

# Separate build workflows that are now jobs in build.yml, and the shared
# workflow each job calls.
BUILD_JOBS = {
    "android-build.yml": "android-build.yml",
    "android.yml": "android-build.yml",
}

# Shared workflows whose callers pass the organization's secrets on, and the
# group of secrets each needs (a label for the message).
INHERIT_WORKFLOWS = {
    "app-testflight.yml": "App Store Connect",
    "app-store-release.yml": "App Store Connect",
    "app-screenshots.yml": "App Store Connect",
    "android-play.yml": "Google Play",
}

REQUIRED_FILES = [
    ".github/CODEOWNERS",
    ".github/dependabot.yml",
    ".gitignore",
    "AGENTS.md",
    "CHANGELOG.md",
    "CLAUDE.md",
    "Gemfile",
    "PRIVACY.md",
    "README.md",
    "fastlane/Appfile",
    "fastlane/Fastfile",
    "PROJECT_DIR/project.yml",
]

# Replaced by the organization-wide defaults in BisMan-Catholic/.github.
RETIRED_FILES = [
    ".github/release.yml",
    ".github/PULL_REQUEST_TEMPLATE.md",
    ".github/ISSUE_TEMPLATE",
    "CONTRIBUTING.md",
    "SECURITY.md",
    "SUPPORT.md",
]

README_SECTIONS = [
    "Features",
    "Privacy",
    "Requirements",
    "Support",
    "Development",
    "License",
]

CHANGE_TYPES = {"Added", "Changed", "Deprecated", "Removed", "Fixed", "Security"}
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")
SKIP_DIRS = {".git", "DerivedData", "build", "node_modules", ".build"}


class Report:
    def __init__(self, github: bool) -> None:
        self.github = github
        self.errors: list[tuple[str, str]] = []
        self.warnings: list[tuple[str, str]] = []

    def error(self, path: str, message: str) -> None:
        self.errors.append((path, message))
        self._print("error", path, message)

    def warning(self, path: str, message: str) -> None:
        self.warnings.append((path, message))
        self._print("warning", path, message)

    def _print(self, level: str, path: str, message: str) -> None:
        if self.github:
            print(f"::{level} file={path}::{message}")
        else:
            print(f"{level.upper():7} {path}: {message}")


def read(repo: Path, rel: str) -> str | None:
    path = repo / rel
    if not path.is_file():
        return None
    return path.read_text(encoding="utf-8", errors="replace")


def walk(repo: Path):
    for path in repo.rglob("*"):
        if any(part in SKIP_DIRS for part in path.relative_to(repo).parts):
            continue
        yield path


def check_layout(repo: Path, report: Report) -> None:
    for rel in REQUIRED_FILES:
        rel = rel.replace("PROJECT_DIR/", PROJECT_DIR)
        if not (repo / rel).is_file():
            report.error(rel, "missing (start from templates/repo)")
    for rel in RETIRED_FILES:
        if (repo / rel).exists():
            report.error(
                rel, f"retired: the organization default in {ORG}/.github applies"
            )

    privacy_manifests = []
    for path in walk(repo):
        rel = path.relative_to(repo).as_posix()
        if path.is_dir() and path.suffix == ".xcodeproj":
            report.error(rel, "generated by XcodeGen: delete it and ignore *.xcodeproj")
        elif path.is_file() and path.suffix == ".p8":
            report.error(rel, "an App Store Connect key: remove it and revoke the key")
        elif path.is_file() and path.name == "PrivacyInfo.xcprivacy":
            privacy_manifests.append(rel)
    if not privacy_manifests:
        report.error(
            ".", "no PrivacyInfo.xcprivacy (the App Store requires a privacy manifest)"
        )

    gitignore = read(repo, ".gitignore") or ""
    entries = {line.strip().rstrip("/") for line in gitignore.splitlines()}
    for pattern in ("*.xcodeproj", "xcuserdata", "*.p8"):
        if pattern not in entries:
            report.error(".gitignore", f"should ignore {pattern}")


def check_shared_files(repo: Path, report: Report) -> None:
    codeowners = read(repo, ".github/CODEOWNERS")
    if codeowners is not None and not re.search(
        rf"^\*\s+{re.escape(OWNER)}\s*$", codeowners, re.M
    ):
        report.error(".github/CODEOWNERS", f"should say '* {OWNER}'")

    for rel in (".github/dependabot.yml", "fastlane/Fastfile", "Gemfile"):
        have = read(repo, rel)
        want = (TEMPLATES / "repo" / rel).read_text(encoding="utf-8")
        if have is not None and have.strip() != want.strip():
            report.error(rel, "differs from templates/repo; copy it unchanged")


def check_workflows(repo: Path, report: Report) -> None:
    folder = repo / ".github" / "workflows"
    present = {p.name for p in folder.glob("*.y*ml")} if folder.is_dir() else set()
    callers = dict(CALLERS)
    callers.update({k: v for k, v in OPTIONAL_CALLERS.items() if k in present})
    for caller, shared in callers.items():
        rel = f".github/workflows/{caller}"
        text = read(repo, rel)
        if text is None:
            report.error(
                rel, f"missing: calls {ORG}/.github/.github/workflows/{shared}@main"
            )
            continue
        uses = [u.lower() for u in re.findall(r"^\s+uses:\s*(\S+)", text, re.M)]
        want = f"{ORG}/.github/.github/workflows/{shared}@main".lower()
        if want not in uses:
            report.error(
                rel, f"should call {ORG}/.github/.github/workflows/{shared}@main"
            )
        for other in uses:
            if other != want and not (
                other.startswith(f"{ORG}/.github/.github/workflows/".lower())
                or other.startswith("./.github/workflows/")
            ):
                report.error(rel, f"calls {other}; callers only call shared workflows")
        if re.search(r"^\s+steps:", text, re.M):
            report.error(
                rel,
                "callers have no steps of their own: use the shared workflow's inputs",
            )
        inherits = re.search(r"^\s+secrets:\s*inherit\s*$", text, re.M)
        by_name = shared in PASSED_BY_NAME and all(
            re.search(rf"^\s+{name}:", text, re.M) for name in PASSED_BY_NAME[shared]
        )
        if shared in INHERIT_WORKFLOWS and not (inherits or by_name):
            report.error(
                rel,
                f"needs 'secrets: inherit' for the {INHERIT_WORKFLOWS[shared]} secrets",
            )
    build = (read(repo, ".github/workflows/build.yml") or "").lower()
    android = any(
        p.name in ("settings.gradle.kts", "settings.gradle")
        for pattern in ("*", "*/*")
        for p in repo.glob(pattern)
        if ".git" not in p.parts
    )
    android_build = f"{ORG}/.github/.github/workflows/android-build.yml@main".lower()
    if android and android_build not in build:
        report.warning(
            ".github/workflows/build.yml",
            "the Android app isn't built: add a job that calls "
            f"{ORG}/.github/.github/workflows/android-build.yml@main",
        )
    for name in sorted(present - set(CALLERS) - set(OPTIONAL_CALLERS)):
        rel = f".github/workflows/{name}"
        head = "\n".join((read(repo, rel) or "").splitlines()[:5])
        if name in BUILD_JOBS:
            report.warning(
                rel,
                f"make it a job in build.yml that calls {BUILD_JOBS[name]}, "
                "so one Build workflow builds every platform",
            )
        elif name in RETIRED_WORKFLOWS:
            report.error(rel, "retired: replaced by the shared callers")
        elif REPO_SPECIFIC not in head:
            report.warning(
                rel,
                f"not a standard caller; move it into {ORG}/.github, or start it with "
                f"'{REPO_SPECIFIC} <why>' if only this repo needs it",
            )


def project_settings(text: str) -> dict[str, str]:
    """The simple KEY: value settings anywhere in project.yml (first wins)."""
    found: dict[str, str] = {}
    for match in re.finditer(
        r"^[ \t]+([A-Z][A-Z0-9_]+):[ \t]*\"?([^\"\n#]*?)\"?[ \t]*(?:#.*)?$", text, re.M
    ):
        found.setdefault(match.group(1), match.group(2).strip())
    return found


def check_project(repo: Path, report: Report) -> str | None:
    spec = PROJECT_DIR + "project.yml"
    text = read(repo, spec)
    if text is None:
        return None
    settings = project_settings(text)

    version = settings.get("MARKETING_VERSION")
    if not version:
        report.error(spec, "no MARKETING_VERSION (the app's version lives there)")
    elif not SEMVER.match(version):
        report.error(spec, f"MARKETING_VERSION '{version}' isn't X.Y.Z")
        version = None

    for match in re.finditer(r"^\s+DEVELOPMENT_TEAM:\s*\"?([^\"\s#]*)", text, re.M):
        team = match.group(1)
        if team and team != TEAM_PLACEHOLDER and not team.startswith("$("):
            report.error(
                spec,
                f'DEVELOPMENT_TEAM should be "{TEAM_PLACEHOLDER}" in git; CI passes the real one',
            )

    targets = re.search(r"^\s*deploymentTarget:\s*\n((?:\s+\w+:.*\n?)+)", text, re.M)
    if not targets:
        report.warning(spec, "no options.deploymentTarget")
    else:
        for os_name, value in re.findall(
            r"^\s+(\w+):\s*\"?([\d.]+)", targets.group(1), re.M
        ):
            major = int(value.split(".")[0])
            if major < MIN_OS:
                report.warning(
                    spec,
                    f"{os_name} deployment target {value}: the apps target {MIN_OS}.0; "
                    "say in CLAUDE.md why this one supports older versions",
                )

    bundle = settings.get("APP_BUNDLE_ID")
    appfile = read(repo, "fastlane/Appfile")
    if bundle and appfile is not None:
        match = re.search(r"app_identifier\(\s*\"([^\"]+)\"", appfile)
        if not match:
            report.error("fastlane/Appfile", 'should set app_identifier("<bundle id>")')
        elif match.group(1) != bundle:
            report.error(
                "fastlane/Appfile",
                f"app_identifier {match.group(1)} doesn't match APP_BUNDLE_ID {bundle} in project.yml",
            )
    return version


def check_changelog(repo: Path, report: Report, version: str | None, name: str) -> None:
    text = read(repo, "CHANGELOG.md")
    if text is None:
        return
    rel = "CHANGELOG.md"
    if re.search(r"^## \[Unreleased\]", text, re.M | re.I):
        report.error(
            rel,
            "has a '## [Unreleased]' section; write the notes in the release commit",
        )
    sections = re.findall(r"^## \[([^\]]+)\](.*)$", text, re.M)
    if not sections:
        report.error(rel, "no '## [X.Y.Z] - YYYY-MM-DD' sections")
    for ver, rest in sections:
        if ver.lower() == "unreleased":
            continue
        if not SEMVER.match(ver):
            report.error(rel, f"[{ver}] isn't X.Y.Z")
        if rest == " - Unreleased":
            report.warning(
                rel,
                f"[{ver}] isn't dated yet: put the date in the release commit "
                "(TestFlight's release check needs it)",
            )
        elif not re.fullmatch(r" - \d{4}-\d{2}-\d{2}", rest):
            report.error(rel, f"[{ver}] should be '## [{ver}] - YYYY-MM-DD'")
        if not re.search(rf"^\[{re.escape(ver)}\]:\s*\S+", text, re.M):
            report.error(rel, f"no link for [{ver}] at the bottom")
    for kind in re.findall(r"^### (.+?)\s*$", text, re.M):
        if kind not in CHANGE_TYPES:
            report.error(rel, f"'### {kind}' isn't a Keep a Changelog type")
    if version and version not in [v for v, _ in sections]:
        report.error(rel, f"no section for MARKETING_VERSION {version}")
    for link in re.findall(r"^\[[^\]]+\]:\s*(\S+)", text, re.M):
        if f"github.com/{OLD_ORG}/".lower() in link.lower():
            report.warning(rel, f"link still points at {OLD_ORG}: {link}")
        elif name and f"github.com/{ORG}/{name}/".lower() not in link.lower():
            report.warning(rel, f"link isn't to {ORG}/{name}: {link}")


def check_readme(repo: Path, report: Report, name: str) -> None:
    text = read(repo, "README.md")
    if text is None:
        return
    rel = "README.md"
    headings = {h.strip() for h in re.findall(r"^##\s+(.+)$", text, re.M)}
    for section in README_SECTIONS:
        if section not in headings:
            report.error(rel, f"no '## {section}' section")
    if "actions/workflows/build.yml/badge.svg" not in text:
        report.warning(rel, "no Build badge")
    if "data%20collected-none" not in text and "Data Not Collected" not in text:
        report.warning(rel, "no 'Data Not Collected' badge")
    if re.search(rf"github\.com/{OLD_ORG}/", text, re.I):
        report.warning(rel, f"links still point at {OLD_ORG}; the repo is in {ORG} now")
    if "PRIVACY.md" not in text:
        report.error(rel, "the Privacy section should link to PRIVACY.md")


def check_docs(repo: Path, report: Report) -> None:
    claude = read(repo, "CLAUDE.md")
    if claude is not None:
        shared = (TEMPLATES / "CLAUDE.shared.md").read_text(encoding="utf-8").strip()
        start = claude.find("<!-- BEGIN BisMan-Catholic shared rules -->")
        end = claude.find("<!-- END BisMan-Catholic shared rules -->")
        if start < 0 or end < 0:
            report.error(
                "CLAUDE.md",
                "doesn't end with the shared rules block (templates/CLAUDE.shared.md)",
            )
        else:
            block = claude[
                start : end + len("<!-- END BisMan-Catholic shared rules -->")
            ]
            if block.strip() != shared:
                # A warning, so changing the shared rules doesn't fail every
                # open branch at once; copy the new block in on the next change.
                report.warning(
                    "CLAUDE.md",
                    "the shared rules block is out of date: copy templates/CLAUDE.shared.md",
                )
            elif claude[end:].strip() != "<!-- END BisMan-Catholic shared rules -->":
                report.warning(
                    "CLAUDE.md", "repo notes belong above the shared rules block"
                )
        if "SHARED_RULES" in claude:
            report.error(
                "CLAUDE.md", "replace SHARED_RULES with templates/CLAUDE.shared.md"
            )

    agents = read(repo, "AGENTS.md")
    if agents is not None and "CLAUDE.md" not in agents:
        report.error("AGENTS.md", "should point to CLAUDE.md")

    privacy = read(repo, "PRIVACY.md")
    if privacy is not None:
        if not re.search(r"last updated", privacy, re.I):
            report.warning("PRIVACY.md", "no 'Last updated' date")
        if re.search(rf"github\.com/{OLD_ORG}/", privacy, re.I):
            report.warning("PRIVACY.md", f"contact link still points at {OLD_ORG}")

    for rel in (
        "README.md",
        "CHANGELOG.md",
        "CLAUDE.md",
        "PRIVACY.md",
        PROJECT_DIR + "project.yml",
    ):
        text = read(repo, rel) or ""
        for placeholder in ("NAME", "REPO", "SCHEME", "BUNDLEID", "YYYY-MM-DD"):
            if re.search(rf"(?<![A-Za-z_]){placeholder}(?![A-Za-z_])", text) and not (
                placeholder == "YYYY-MM-DD" and rel in ("CLAUDE.md",)
            ):
                report.error(rel, f"template placeholder {placeholder} not replaced")


def check(
    repo: Path, github: bool = False, name: str | None = None, project_dir: str = "."
) -> Report:
    global PROJECT_DIR
    PROJECT_DIR = (
        "" if project_dir.strip("/") in ("", ".") else project_dir.strip("/") + "/"
    )
    report = Report(github)
    name = name or repo.resolve().name
    check_layout(repo, report)
    check_shared_files(repo, report)
    check_workflows(repo, report)
    version = check_project(repo, report)
    check_changelog(repo, report, version, name)
    check_readme(repo, report, name)
    check_docs(repo, report)
    return report


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("repo", type=Path)
    parser.add_argument(
        "--github", action="store_true", help="print workflow annotations"
    )
    parser.add_argument(
        "--name", help="the repository's name on GitHub (default: folder name)"
    )
    parser.add_argument(
        "--project-dir",
        default=".",
        help="the folder with project.yml (default: the top)",
    )
    args = parser.parse_args()
    report = check(args.repo, args.github, args.name, args.project_dir)
    print(f"{len(report.errors)} error(s), {len(report.warnings)} warning(s)")
    return 1 if report.errors else 0


if __name__ == "__main__":
    sys.exit(main())
