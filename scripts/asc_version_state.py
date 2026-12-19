#!/usr/bin/env python3
"""Say whether an App Store version can take new screenshots.

Usage: asc_version_state.py BUNDLE_ID VERSION PLATFORM

PLATFORM is IOS, MAC_OS, TV_OS or VISION_OS. Prints one line:

- "editable": the version exists in App Store Connect and its screenshots can
  still be replaced.
- "missing": there is no App Store version with that number on that platform.
  fastlane deliver would then pick another version (the one in review, or the
  live one) and try to replace its screenshots.
- "locked STATE": the version exists but is past the point where screenshots
  can change (waiting for review, in review, ready for sale, ...).

Exits non-zero only when App Store Connect can't be asked.

Env:   ASC_KEY_ID, ASC_ISSUER_ID, ASC_KEY_P8 (contents of the .p8 key)
Needs: pip install pyjwt cryptography requests
"""

from __future__ import annotations

import os
import sys
import time

API = "https://api.appstoreconnect.apple.com/v1"

# States in which App Store Connect still lets screenshots be deleted and added.
EDITABLE_STATES = {
    "PREPARE_FOR_SUBMISSION",
    "DEVELOPER_REJECTED",
    "REJECTED",
    "METADATA_REJECTED",
    "INVALID_BINARY",
}


def classify(versions: list[dict]) -> str:
    """Classify the appStoreVersions found for one version number and platform."""
    if not versions:
        return "missing"
    attributes = versions[0].get("attributes", {})
    state = attributes.get("appVersionState") or attributes.get("appStoreState") or ""
    if state in EDITABLE_STATES:
        return "editable"
    return f"locked {state or 'UNKNOWN'}"


def lookup(bundle_id: str, version: str, platform: str) -> list[dict]:
    import jwt
    import requests

    now = int(time.time())
    token = jwt.encode(
        {
            "iss": os.environ["ASC_ISSUER_ID"],
            "iat": now,
            "exp": now + 10 * 60,
            "aud": "appstoreconnect-v1",
        },
        os.environ["ASC_KEY_P8"],
        algorithm="ES256",
        headers={"kid": os.environ["ASC_KEY_ID"], "typ": "JWT"},
    )
    session = requests.Session()
    session.headers["Authorization"] = f"Bearer {token}"

    def get(path: str, params: dict) -> list[dict]:
        response = session.get(API + path, params=params, timeout=60)
        response.raise_for_status()
        return response.json().get("data", [])

    apps = get("/apps", {"filter[bundleId]": bundle_id})
    if not apps:
        sys.exit(f"No app with bundle ID {bundle_id} in App Store Connect")
    return get(
        f"/apps/{apps[0]['id']}/appStoreVersions",
        {"filter[versionString]": version, "filter[platform]": platform},
    )


def main() -> None:
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    bundle_id, version, platform = sys.argv[1:]
    print(classify(lookup(bundle_id, version, platform)))


if __name__ == "__main__":
    main()
