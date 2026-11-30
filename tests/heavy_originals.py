"""Helpers for tests: original media bytes now live on Yandex (ops/github-heavy-files.json)."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
_INDEX = None
PREVIEW_SOFT = 220_000
PNG_MAGIC = b"\x89PNG\r\n\x1a\n"


def index():
    global _INDEX
    if _INDEX is None:
        path = ROOT / "ops" / "github-heavy-files.json"
        _INDEX = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else {"items": {}}
    return _INDEX


def rel_of(path: Path) -> str:
    return str(path.resolve().relative_to(ROOT)).replace("\\", "/")


def item_for(path: Path):
    return (index().get("items") or {}).get(rel_of(path))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def original_sha256(path: Path) -> str:
    item = item_for(path)
    if item and item.get("sha256"):
        return item["sha256"]
    return sha256_file(path)


def is_yandex_preview(path: Path) -> bool:
    item = item_for(path)
    return bool(item and item.get("yandex_public_key") and item.get("sha256"))


def assert_original(test, path: Path, digest: str, png_size=None):
    """The canonical original matches digest; the tree may hold a ~200 KB preview."""
    test.assertTrue(path.is_file(), path)
    item = item_for(path)
    if item and item.get("sha256"):
        test.assertEqual(item["sha256"], digest, rel_of(path))
        test.assertTrue(item.get("yandex_public_key"), rel_of(path))
        test.assertLessEqual(path.stat().st_size, PREVIEW_SOFT, rel_of(path))
        return
    test.assertEqual(sha256_file(path), digest, path.name)
    if png_size is not None:
        head = path.read_bytes()[:24]
        test.assertEqual(head[:8], PNG_MAGIC, path.name)
        import struct
        test.assertEqual(__import__("struct").unpack(">II", head[16:24]), png_size, path.name)
