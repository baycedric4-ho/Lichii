#!/usr/bin/env python3
# SPDX-FileCopyrightText: Copyright 2026 Lichii Emulator Project
# SPDX-License-Identifier: GPL-3.0-or-later

import pathlib
import re
import unittest

from release_matrix import PLATFORMS, matrix

WORKFLOW = pathlib.Path(__file__).resolve().parents[2] / ".github/workflows/release-binaries.yml"
ALL = ["android-arm64", "android-x86_64"]


def names(platforms: str = "", pgo_train: bool = False, publish: bool = False) -> list[str]:
    return [entry["platform"] for entry in matrix(platforms, pgo_train, publish)["include"]]


class ReleaseMatrixTest(unittest.TestCase):
    def test_every_platform_unless_a_test_build_asks_for_fewer(self) -> None:
        for publish in (True, False):
            self.assertEqual(names(publish=publish), ALL)
            self.assertEqual(names("all", publish=publish), ALL)

    def test_a_published_build_refuses_fewer_platforms(self) -> None:
        with self.assertRaises(ValueError):
            names("android-arm64", publish=True)

    def test_a_test_build_can_choose(self) -> None:
        for platform in ALL:
            self.assertEqual(names(platform), [platform])
        with self.assertRaises(ValueError):
            names("android")

    def test_every_choice_in_the_workflow_works(self) -> None:
        block = re.search(r"\n      platforms:\n[^#]*?options:\n((?: {10}- [^\n]*\n)+)", WORKFLOW.read_text())
        self.assertIsNotNone(block)
        for choice in re.findall(r"- (.*)", block.group(1)):
            self.assertTrue(names(choice), choice)


if __name__ == "__main__":
    unittest.main()
