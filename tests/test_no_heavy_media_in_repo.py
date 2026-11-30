#!/usr/bin/env python3
"""CI guard: tracked media in the working tree must stay under 1 MB (t1042u–t1044u)."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import github_heavy_files as heavy  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


class NoHeavyMediaInRepoTests(unittest.TestCase):
    def test_no_tracked_media_is_1mb_or_larger(self):
        found = heavy.media_over_threshold(ROOT)
        if found:
            listing = "\n".join(f"  {rel} ({size / 1_000_000:.1f} MB)" for rel, size in found[:30])
            more = f"\n  … and {len(found) - 30} more" if len(found) > 30 else ""
            self.fail(
                "Tracked media ≥1 MB still in the working tree. Upload the original to "
                "ya-api:GitHub/<Проект>/<path>, compare size, leave a ~200 KB preview at the "
                "same path (ops/GITHUB-HEAVY-FILES.md):\n" + listing + more
            )


if __name__ == "__main__":
    unittest.main()
