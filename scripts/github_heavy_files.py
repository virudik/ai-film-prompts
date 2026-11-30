#!/usr/bin/env python3
"""Move GitHub-tracked media ≥1 MB to Yandex Disk and leave ~200 KB previews in the repo.

Owner decisions t1042u–t1045u, 30.11.2026. Rules: ops/GITHUB-HEAVY-FILES.md

Remote layout: ya-api:GitHub/<Проект>/<path in the repository>. Original quality is
uploaded and the size is compared before the working tree is touched. Each file gets
its own public link (rclone link; never a folder). The site opens the original through
the public Yandex download API.

Never rewrites git history. Never deletes, unpublishes or moves anything already on
Yandex. video-prompts.md and large HTML documents may be copied as a backup but stay
in the repository (they are not media previews).

Commands (rclone ya-api: on the owner's box; tokens and rclone.conf are never printed):
  list
  upload [--write]
  verify-sizes
  publish [--write]
  make-previews [--write]
  check-public
  migrate --write

`--write` is required for any change to Yandex, the index or the working tree.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

MEDIA_EXT = {".png", ".jpg", ".jpeg", ".mp4", ".mov", ".webm", ".webp", ".gif"}
BACKUP_ONLY_EXT = {".md", ".html", ".txt"}
THRESHOLD = 1_000_000
PREVIEW_MAX = 200_000
PREVIEW_SOFT = 220_000
INDEX_REL = "ops/github-heavy-files.json"
REMOTE_ROOT = "ya-api:GitHub"
API_META = "https://cloud-api.yandex.net/v1/disk/public/resources?fields=md5,sha256,size,name,type&public_key="
KEY_RE = r"^https://(yadi\.sk|disk\.yandex\.(ru|com))/(i|d)/[A-Za-z0-9_-]{6,}$"
PROJECTS = (
    ("projects/kotmonavty/", "kotmonavty", "Котмонавты"),
    ("projects/kot-detektiv/", "kot-detektiv", "Кот детектив"),
    ("projects/roscosmos/", "roscosmos", "Роскосмос"),
    ("projects/stikhiy/", "stikhiy", "Стахий"),
    ("projects/raznoe/", "raznoe", "Разное"),
)
DEFAULT_PROJECT = ("seregius", "Серёгиус")


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def project_for(rel: str):
    norm = rel.replace("\\", "/")
    for prefix, pid, pname in PROJECTS:
        if norm.startswith(prefix):
            return pid, pname
    return DEFAULT_PROJECT


def yandex_path(rel: str) -> str:
    _pid, pname = project_for(rel)
    return f"GitHub/{pname}/{rel.replace(chr(92), '/')}"


def remote_spec(rel: str) -> str:
    return f"ya-api:{yandex_path(rel)}"


def tracked(root: Path) -> list[str]:
    try:
        out = subprocess.run(
            ["git", "ls-files", "-z"], cwd=root, capture_output=True, check=True
        ).stdout
        return [p.decode() for p in out.split(b"\0") if p]
    except (OSError, subprocess.CalledProcessError):
        return [
            str(p.relative_to(root))
            for p in root.rglob("*")
            if p.is_file() and ".git" not in p.parts
        ]


def file_sha256(path: Path, buf: int = 1024 * 1024) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        while True:
            chunk = f.read(buf)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def iter_heavy(root: Path):
    """Tracked files ≥1 MB. Media is replaced by a preview; documents are backup-only."""
    root = Path(root)
    for rel in tracked(root):
        path = root / rel
        if not path.is_file():
            continue
        size = path.stat().st_size
        if size < THRESHOLD:
            continue
        ext = path.suffix.lower()
        pid, pname = project_for(rel)
        if ext in MEDIA_EXT:
            kind = "media"
        elif ext in BACKUP_ONLY_EXT:
            kind = "document-backup"
        else:
            kind = "other-backup"
        yield {
            "path": rel.replace("\\", "/"),
            "size_bytes": size,
            "ext": ext,
            "project": pid,
            "project_name": pname,
            "yandex_path": yandex_path(rel),
            "kind": kind,
        }


def load_index(root: Path) -> dict:
    path = Path(root) / INDEX_REL
    if not path.is_file():
        return {
            "schema_version": 1,
            "remote": REMOTE_ROOT,
            "rules": "ops/GITHUB-HEAVY-FILES.md",
            "preview_max_bytes": PREVIEW_MAX,
            "source_min_bytes": THRESHOLD,
            "items": {},
        }
    data = json.loads(path.read_text(encoding="utf-8"))
    data.setdefault("items", {})
    return data


def save_index(root: Path, data: dict) -> None:
    data = dict(data)
    data["updated_at"] = now()
    data["schema_version"] = 1
    data["remote"] = REMOTE_ROOT
    data["rules"] = "ops/GITHUB-HEAVY-FILES.md"
    data["preview_max_bytes"] = PREVIEW_MAX
    data["source_min_bytes"] = THRESHOLD
    dest = Path(root) / INDEX_REL
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def rclone(args, timeout=900, check=False):
    """Run rclone. Never print tokens or rclone.conf. stderr/stdout are returned, not logged raw if they look like conf."""
    cmd = ["rclone", *args]
    res = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    if check and res.returncode != 0:
        raise RuntimeError(f"rclone {' '.join(args[:4])} failed (exit {res.returncode})")
    return res


def cmd_list(root: Path) -> int:
    rows = list(iter_heavy(root))
    media = [r for r in rows if r["kind"] == "media"]
    docs = [r for r in rows if r["kind"] != "media"]
    by = {}
    for r in media:
        by.setdefault(r["project_name"], [0, 0])
        by[r["project_name"]][0] += 1
        by[r["project_name"]][1] += r["size_bytes"]
    print(f"media >=1 MB: {len(media)} files, {sum(r['size_bytes'] for r in media)/1_000_000:.1f} MB")
    for name in sorted(by):
        n, b = by[name]
        print(f"  {name}: {n} files, {b/1_000_000:.1f} MB")
    if docs:
        print("documents (Yandex backup only, stay in the repo):")
        for r in docs:
            print(f"  {r['size_bytes']/1_000_000:.2f} MB  [{r['project_name']}] {r['path']}")
    return 0


def _copy_one(root: Path, rel: str) -> str:
    src = Path(root) / rel
    dest = remote_spec(rel)
    # copyto writes that one file; never deletes the destination first.
    res = rclone(["copyto", str(src), dest, "--retries", "8", "--low-level-retries", "10"], timeout=1800)
    if res.returncode != 0:
        err = (res.stderr or res.stdout or "rclone copyto failed").strip().splitlines()
        # last line only, no conf
        return err[-1] if err else "rclone copyto failed"
    return ""


def cmd_upload(root: Path, write: bool, paths: list[str] | None = None) -> int:
    index = load_index(root)
    rows = list(iter_heavy(root))
    # Also upload items listed in the index that are no longer heavy in the tree
    # (already previewed) — skip those; they must already be on Yandex.
    if paths:
        want = set(paths)
        rows = [r for r in rows if r["path"] in want]
    bad = []
    done = 0
    for i, r in enumerate(rows, 1):
        rel = r["path"]
        item = index["items"].get(rel) or {}
        if item.get("yandex_verified_at") and item.get("size_bytes") == r["size_bytes"]:
            continue
        print(f"[{i}/{len(rows)}] {'would upload' if not write else 'upload'} {rel} ({r['size_bytes']} bytes) -> {r['yandex_path']}")
        if not write:
            continue
        err = _copy_one(root, rel)
        if err:
            bad.append((rel, err))
            print(f"  FAIL: {err}")
            continue
        rec = dict(item)
        rec.update({
            "project": r["project"],
            "project_name": r["project_name"],
            "yandex_path": r["yandex_path"],
            "size_bytes": r["size_bytes"],
            "sha256": file_sha256(Path(root) / rel),
            "kind": r["kind"],
            "uploaded_at": now(),
        })
        index["items"][rel] = rec
        done += 1
        if done % 20 == 0:
            save_index(root, index)
    if write:
        save_index(root, index)
    print(f"uploaded: {done}; problems: {len(bad)}")
    return 1 if bad else 0


def remote_size(rel: str):
    res = rclone(["lsjson", remote_spec(rel)], timeout=180)
    if res.returncode != 0:
        return None, (res.stderr or "lsjson failed").strip().splitlines()[-1]
    try:
        rows = json.loads(res.stdout or "[]")
    except json.JSONDecodeError:
        return None, "lsjson: bad json"
    if not rows:
        return None, "not found"
    return int(rows[0]["Size"]), None


def cmd_verify_sizes(root: Path, write: bool) -> int:
    """Compare Yandex size to the original (index size, or working tree if still ≥1 MB)."""
    index = load_index(root)
    rows = {r["path"]: r for r in iter_heavy(root)}
    keys = sorted(set(index["items"]) | set(rows))
    bad = []
    ok = 0
    for rel in keys:
        item = index["items"].get(rel) or {}
        local = rows.get(rel)
        expected = None
        if item.get("size_bytes"):
            expected = int(item["size_bytes"])
        elif local:
            expected = int(local["size_bytes"])
        if expected is None:
            continue
        size, err = remote_size(rel)
        if err or size != expected:
            bad.append((rel, err or f"size {size} != {expected}"))
            print(f"MISMATCH {rel}: {err or size}")
            continue
        rec = dict(item)
        if local:
            rec.update({
                "project": local["project"],
                "project_name": local["project_name"],
                "yandex_path": local["yandex_path"],
                "kind": local["kind"],
                "size_bytes": expected,
                "sha256": rec.get("sha256") or file_sha256(Path(root) / rel),
            })
        rec["size_verified_at"] = now()
        rec["size_bytes"] = expected
        index["items"][rel] = rec
        ok += 1
    if write:
        save_index(root, index)
    print(f"size ok: {ok}; problems: {len(bad)}")
    return 1 if bad else 0


def public_meta(key: str):
    import re
    import urllib.request
    from urllib.parse import quote
    if not re.match(KEY_RE, key):
        return None
    req = urllib.request.Request(API_META + quote(key, safe=""), method="GET")
    try:
        with urllib.request.urlopen(req, timeout=45) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except Exception:
        return None


def cmd_publish(root: Path, write: bool) -> int:
    """Publish each file (never a folder). Does not unlink or delete on failure: report only."""
    import re
    index = load_index(root)
    if not index["items"]:
        # seed from current heavy + any already recorded
        for r in iter_heavy(root):
            index["items"].setdefault(r["path"], {
                "project": r["project"],
                "project_name": r["project_name"],
                "yandex_path": r["yandex_path"],
                "size_bytes": r["size_bytes"],
                "kind": r["kind"],
            })
    bad = []
    done = 0
    items = list(index["items"].items())
    for i, (rel, item) in enumerate(items, 1):
        key = str(item.get("yandex_public_key") or "")
        if key and re.match(KEY_RE, key) and item.get("yandex_verified_at"):
            continue
        print(f"[{i}/{len(items)}] {'would publish' if not write else 'publish'} {rel}")
        if not write:
            continue
        res = rclone(["link", remote_spec(rel)], timeout=180)
        out = (res.stdout or "").strip().splitlines()
        link = out[-1] if out else ""
        if res.returncode != 0 or not re.match(KEY_RE, link):
            err = (res.stderr or res.stdout or "rclone link failed").strip().splitlines()
            bad.append((rel, err[-1] if err else "rclone link failed"))
            print(f"  FAIL: link")
            continue
        meta = public_meta(link)
        expected = int(item.get("size_bytes") or 0)
        if not meta:
            bad.append((rel, "public API did not answer"))
            print(f"  FAIL: public API")
            continue
        remote = int(meta.get("size") or 0)
        if expected and remote != expected:
            bad.append((rel, f"public size {remote} != {expected}"))
            print(f"  FAIL: size {remote} != {expected}")
            continue
        rec = dict(item)
        rec["yandex_public_key"] = link
        rec["yandex_verified_at"] = now()
        if meta.get("md5"):
            rec["md5"] = meta["md5"]
        if meta.get("sha256"):
            rec["sha256"] = rec.get("sha256") or meta["sha256"]
        index["items"][rel] = rec
        done += 1
        if done % 15 == 0:
            save_index(root, index)
    if write:
        save_index(root, index)
    print(f"published and verified: {done}; problems: {len(bad)}")
    return 1 if bad else 0


def encode_image_preview(src: Path, dest: Path, budget: int = PREVIEW_MAX) -> tuple[int, str]:
    """Write a ≤budget preview at dest. PNG photographic files may be stored as JPEG bytes
    under the same .png path so the preview stays sharp at ~200 KB (browsers sniff content).
    """
    from PIL import Image

    im = Image.open(src)
    ext = src.suffix.lower()
    # Always work from a loaded copy; close the file handle.
    im.load()
    if ext in {".jpg", ".jpeg"} or ext == ".png":
        # Prefer JPEG for photos: a real PNG at 200 KB would be tiny (~480px).
        work = im.convert("RGB") if im.mode != "RGB" else im

        def jpeg_bytes(side, quality):
            img = work.copy()
            img.thumbnail((side, side), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            img.save(buf, format="JPEG", quality=quality, optimize=True)
            return buf.getvalue()

        data = None
        used = "jpeg"
        for side, quality in ((1280, 85), (1280, 80), (1024, 80), (960, 75), (800, 75), (640, 70), (480, 70)):
            data = jpeg_bytes(side, quality)
            if len(data) <= budget:
                break
        if data is None or len(data) > PREVIEW_SOFT:
            # Last try: real PNG at a small size, so the file is a valid PNG.
            def png_bytes(side, colors=None):
                img = im.copy()
                img.thumbnail((side, side), Image.Resampling.LANCZOS)
                if colors:
                    img = img.convert("P", palette=Image.Palette.ADAPTIVE, colors=colors)
                elif img.mode not in ("RGB", "RGBA", "L", "P"):
                    img = img.convert("RGB")
                buf = io.BytesIO()
                img.save(buf, format="PNG", optimize=True, compress_level=9)
                return buf.getvalue()

            for side, colors in ((640, 64), (480, 64), (400, 32), (320, 32)):
                cand = png_bytes(side, colors)
                if data is None or len(cand) < len(data):
                    data, used = cand, "png"
                if len(cand) <= budget:
                    data, used = cand, "png"
                    break
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_bytes(data)
        return len(data), used if ext != ".png" or used == "png" else "jpeg-in-png"
    raise ValueError(f"unsupported image type {ext}")


def encode_video_preview(src: Path, dest: Path, budget: int = PREVIEW_MAX) -> tuple[int, str]:
    dest.parent.mkdir(parents=True, exist_ok=True)
    last_err = None
    for scale, crf in ((640, 32), (640, 36), (480, 36), (480, 40), (426, 42)):
        fd, tmp = tempfile.mkstemp(suffix=".mp4", dir=str(dest.parent))
        os.close(fd)
        try:
            cmd = [
                "ffmpeg", "-y", "-i", str(src),
                "-vf", f"scale='min({scale},iw)':-2",
                "-c:v", "libx264", "-preset", "fast", "-crf", str(crf),
                "-an", "-movflags", "+faststart", "-pix_fmt", "yuv420p",
                tmp,
            ]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=180)
            if res.returncode != 0 or not os.path.isfile(tmp):
                last_err = (res.stderr or "ffmpeg failed").strip().splitlines()
                last_err = last_err[-1] if last_err else "ffmpeg failed"
                continue
            size = os.path.getsize(tmp)
            if size <= budget or (scale == 426 and size <= PREVIEW_SOFT):
                os.replace(tmp, dest)
                return size, "mp4"
            last_err = f"still {size} bytes"
        finally:
            if os.path.exists(tmp) and Path(tmp) != Path(dest):
                try:
                    os.remove(tmp)
                except OSError:
                    pass
    raise RuntimeError(last_err or "ffmpeg could not fit the budget")


def make_preview(src: Path, dest: Path, budget: int = PREVIEW_MAX) -> tuple[int, str]:
    ext = src.suffix.lower()
    if ext in {".png", ".jpg", ".jpeg", ".webp"}:
        if ext == ".webp":
            # Keep .webp as JPEG-or-webp? Stay webp if possible via Pillow.
            from PIL import Image
            im = Image.open(src)
            im.load()
            work = im.convert("RGB")
            data = None
            for side, quality in ((1280, 80), (1024, 80), (800, 75), (640, 70)):
                img = work.copy()
                img.thumbnail((side, side), Image.Resampling.LANCZOS)
                buf = io.BytesIO()
                img.save(buf, format="WEBP", quality=quality, method=6)
                data = buf.getvalue()
                if len(data) <= budget:
                    break
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            return len(data), "webp"
        return encode_image_preview(src, dest, budget)
    if ext in {".mp4", ".mov", ".webm"}:
        return encode_video_preview(src, dest, budget)
    raise ValueError(f"no preview encoder for {ext}")


def cmd_make_previews(root: Path, write: bool) -> int:
    """Replace media in the working tree with a ~200 KB preview, only after Yandex size+link are verified."""
    index = load_index(root)
    bad = []
    done = 0
    skipped = 0
    for rel, item in sorted(index["items"].items()):
        kind = item.get("kind") or "media"
        if kind != "media":
            continue
        path = Path(root) / rel
        if not path.is_file():
            bad.append((rel, "missing in working tree"))
            continue
        size = path.stat().st_size
        if size <= PREVIEW_SOFT:
            skipped += 1
            continue
        if not item.get("yandex_public_key") or not item.get("yandex_verified_at"):
            bad.append((rel, "no verified Yandex public key; refusing to replace"))
            continue
        if not item.get("size_verified_at") and not item.get("yandex_verified_at"):
            bad.append((rel, "size not verified; refusing to replace"))
            continue
        print(f"{'would preview' if not write else 'preview'} {rel} ({size} -> ~{PREVIEW_MAX} bytes)")
        if not write:
            continue
        fd, tmp = tempfile.mkstemp(suffix=path.suffix, dir=str(path.parent))
        os.close(fd)
        try:
            n, fmt = make_preview(path, Path(tmp), PREVIEW_MAX)
            os.replace(tmp, path)
            rec = dict(item)
            rec["preview_bytes"] = n
            rec["preview_format"] = fmt
            rec["preview_at"] = now()
            index["items"][rel] = rec
            done += 1
        except Exception as e:
            if os.path.exists(tmp):
                try:
                    os.remove(tmp)
                except OSError:
                    pass
            bad.append((rel, str(e)))
            print(f"  FAIL: {e}")
        if write and done and done % 25 == 0:
            save_index(root, index)
    if write:
        save_index(root, index)
    print(f"previews written: {done}; already small: {skipped}; problems: {len(bad)}")
    return 1 if bad else 0


def cmd_check_public(root: Path) -> int:
    index = load_index(root)
    bad = []
    ok = 0
    items = [(rel, item) for rel, item in index["items"].items() if item.get("kind", "media") == "media"]
    for i, (rel, item) in enumerate(items, 1):
        key = str(item.get("yandex_public_key") or "")
        meta = public_meta(key)
        expected = int(item.get("size_bytes") or 0)
        if not meta:
            bad.append((rel, "public API did not answer"))
            print(f"FAIL {rel}: public API")
            continue
        remote = int(meta.get("size") or 0)
        if expected and remote != expected:
            bad.append((rel, f"public size {remote} != {expected}"))
            print(f"FAIL {rel}: size {remote} != {expected}")
            continue
        ok += 1
        if i % 50 == 0:
            print(f"... checked {i}/{len(items)}")
    print(f"public ok: {ok}; problems: {len(bad)}")
    return 1 if bad else 0


def media_over_threshold(root: Path) -> list[tuple[str, int]]:
    """Tracked media ≥1 MB still in the working tree (health / CI)."""
    found = []
    for rel in tracked(root):
        path = Path(root) / rel
        if not path.is_file():
            continue
        if path.suffix.lower() not in MEDIA_EXT:
            continue
        size = path.stat().st_size
        if size >= THRESHOLD:
            found.append((rel.replace("\\", "/"), size))
    return found


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cmd", choices=["list", "upload", "verify-sizes", "publish", "make-previews", "check-public", "migrate"])
    p.add_argument("root", nargs="?", default=".")
    p.add_argument("--write", action="store_true", help="apply changes (Yandex, index, working tree)")
    p.add_argument("--path", action="append", default=[], help="limit to these repository paths")
    args = p.parse_args(argv)
    root = Path(args.root).resolve()
    write = args.write
    if args.cmd == "list":
        return cmd_list(root)
    if args.cmd == "upload":
        return cmd_upload(root, write, args.path or None)
    if args.cmd == "verify-sizes":
        return cmd_verify_sizes(root, write)
    if args.cmd == "publish":
        return cmd_publish(root, write)
    if args.cmd == "make-previews":
        return cmd_make_previews(root, write)
    if args.cmd == "check-public":
        return cmd_check_public(root)
    if args.cmd == "migrate":
        if not write:
            print("migrate requires --write (upload + verify + publish + previews)")
            return 2
        rc = cmd_upload(root, True, args.path or None)
        if rc:
            return rc
        rc = cmd_verify_sizes(root, True)
        if rc:
            return rc
        rc = cmd_publish(root, True)
        if rc:
            return rc
        return cmd_make_previews(root, True)
    return 2


if __name__ == "__main__":
    sys.exit(main())
