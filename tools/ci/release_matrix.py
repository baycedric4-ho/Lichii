#!/usr/bin/env python3
# SPDX-FileCopyrightText: Copyright 2026 Lichii Emulator Project
# SPDX-License-Identifier: GPL-3.0-or-later

"""Prints the release-binaries job matrix as a GitHub step output.

A published build always has every platform. PLATFORMS picks fewer for a test build.
"""

import json
import os
import sys

PLATFORMS = [
    {
        "platform": "android-arm64",
        "arch": "arm64-v8a",
        "task": "assembleMainlineRelease",
        "apk_glob": "src/android/app/build/outputs/apk/mainline/release/*.apk",
    },
    {
        "platform": "android-x86_64",
        "arch": "x86_64",
        "task": "assembleChromeOSRelease",
        "apk_glob": "src/android/app/build/outputs/apk/chromeOS/release/*.apk",
    },
]
GROUPS = {}


def matrix(platforms: str, pgo_train: bool, publish: bool) -> dict:
    if pgo_train:
        entries = []
    elif platforms in ("", "all"):
        entries = PLATFORMS
    elif publish:
        raise ValueError("a published build needs every platform; run it with platforms=all")
    else:
        names = GROUPS.get(platforms, [platforms])
        entries = [entry for entry in PLATFORMS if entry["platform"] in names]
    if not entries:
        raise ValueError(f"unknown platforms '{platforms}'")
    return {"include": entries}


if __name__ == "__main__":
    try:
        result = matrix(
            os.environ.get("PLATFORMS", ""),
            os.environ.get("PGO_TRAIN") == "true",
            os.environ.get("PUBLISH_RELEASE") == "true",
        )
    except ValueError as error:
        sys.exit(f"::error::{error}")
    print(f"matrix={json.dumps(result)}")
