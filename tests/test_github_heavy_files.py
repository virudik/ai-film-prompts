#!/usr/bin/env python3
import io
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import github_heavy_files as heavy  # noqa: E402


class GithubHeavyFilesTests(unittest.TestCase):
    def test_project_and_yandex_path(self):
        self.assertEqual(heavy.project_for("references/scenes/s.png"), ("seregius", "Серёгиус"))
        self.assertEqual(heavy.yandex_path("references/scenes/s.png"),
                         "GitHub/Серёгиус/references/scenes/s.png")
        self.assertEqual(heavy.project_for("projects/roscosmos/references/a.png"),
                         ("roscosmos", "Роскосмос"))
        self.assertEqual(heavy.yandex_path("projects/kot-detektiv/references/a.png"),
                         "GitHub/Кот детектив/projects/kot-detektiv/references/a.png")
        self.assertEqual(heavy.project_for("projects/raznoe/x.mp4"), ("raznoe", "Разное"))

    def test_image_preview_fits_budget(self):
        try:
            from PIL import Image
        except ImportError:
            self.skipTest("Pillow is not installed in this environment")
        with tempfile.TemporaryDirectory() as d:
            src = Path(d) / "photo.png"
            Image.new("RGB", (1600, 900), (40, 80, 120)).save(src, format="PNG")
            # Paint noise so it does not compress to a few bytes.
            import random
            im = Image.new("RGB", (1600, 900))
            pix = im.load()
            rnd = random.Random(0)
            for y in range(0, 900, 2):
                for x in range(0, 1600, 2):
                    pix[x, y] = (rnd.randint(0, 255), rnd.randint(0, 255), rnd.randint(0, 255))
            im.save(src, format="PNG")
            self.assertGreater(src.stat().st_size, 1_000_000)
            dest = Path(d) / "preview.png"
            n, fmt = heavy.encode_image_preview(src, dest, heavy.PREVIEW_MAX)
            self.assertTrue(dest.is_file())
            self.assertLessEqual(n, heavy.PREVIEW_SOFT)
            self.assertLessEqual(dest.stat().st_size, heavy.PREVIEW_SOFT)
            self.assertIn(fmt, {"jpeg-in-png", "png", "jpeg"})

    def test_iter_heavy_splits_media_and_documents(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "references").mkdir()
            (root / "references" / "big.png").write_bytes(b"x" * 1_000_001)
            (root / "video-prompts.md").write_bytes(b"y" * 1_200_000)
            (root / "tiny.png").write_bytes(b"z" * 100)
            rows = {r["path"]: r for r in heavy.iter_heavy(root)}
            self.assertEqual(rows["references/big.png"]["kind"], "media")
            self.assertEqual(rows["video-prompts.md"]["kind"], "document-backup")
            self.assertNotIn("tiny.png", rows)

    def test_media_over_threshold_ignores_documents(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "references").mkdir()
            (root / "references" / "big.png").write_bytes(b"x" * 1_000_001)
            (root / "video-prompts.md").write_bytes(b"y" * 2_000_000)
            found = heavy.media_over_threshold(root)
            self.assertEqual([p for p, _ in found], ["references/big.png"])


if __name__ == "__main__":
    unittest.main()
