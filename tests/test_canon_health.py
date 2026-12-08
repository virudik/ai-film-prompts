import json
import sys
import tempfile
import unittest
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import canon_health as ch  # noqa: E402

NOW = datetime(2026, 10, 18, 6, 0, tzinfo=timezone.utc)


def repo(d, handoff="## Сейчас 18.10.2026\nвсё хорошо\n", extra=None):
    root = Path(d)
    (root / "ops").mkdir()
    (root / "scripts").mkdir()
    (root / "scripts" / "x.py").write_text("", encoding="utf-8")
    for name in ch.DOCS:
        (root / name).write_text("см. `scripts/x.py`\n", encoding="utf-8")
    (root / "NEW-CHAT-HANDOFF.md").write_text(handoff, encoding="utf-8")
    (root / "ops" / "A.md").write_text("# A\n\nСтатус: действует. Проверено: 17.10.2026.\n", encoding="utf-8")
    (root / "project-status.json").write_text(json.dumps({"scene_ids": [40, 41], "health": "ok"}), encoding="utf-8")
    for rel, text in (extra or {}).items():
        dest = root / rel
        dest.parent.mkdir(parents=True, exist_ok=True)
        dest.write_text(text, encoding="utf-8")
    return root


def codes(res):
    return sorted(p["code"] for p in res["problems"])


class CanonHealthTests(unittest.TestCase):
    def test_clean_repo_is_ok(self):
        with tempfile.TemporaryDirectory() as d:
            res = ch.check(repo(d), NOW)
            self.assertEqual(res["status"], "ok", res["problems"])

    def test_stale_now_block_and_size(self):
        with tempfile.TemporaryDirectory() as d:
            res = ch.check(repo(d, handoff="## Сейчас 10.10.2026\n" + "x" * 36000), NOW)
            self.assertEqual(codes(res), ["handoff-now-stale", "handoff-size"])

    def test_now_date_comes_from_current_heading_not_preamble(self):
        with tempfile.TemporaryDirectory() as d:
            handoff = (
                "> Схема принята решением владельца 10.10.2026.\n\n"
                "## СЕЙЧАС (обновлено 18.10.2026, 09:00 МСК)\n"
                "Текущее состояние.\n"
            )
            res = ch.check(repo(d, handoff=handoff), NOW)
            self.assertNotIn("handoff-now-stale", codes(res))

    def test_broken_ref_but_not_removed_or_external(self):
        with tempfile.TemporaryDirectory() as d:
            root = repo(d, extra={"USER-GUIDE.md": "`scripts/gone.py`\nУбран `scripts/old.py`\n`CURRENT-STATE.md`\n`x.py`\n"})
            res = ch.check(root, NOW)
            self.assertEqual([p["text"] for p in res["problems"] if p["code"] == "broken-ref"],
                             ["USER-GUIDE.md ссылается на файл `scripts/gone.py`, которого нет в репозитории."])

    def test_ops_header_and_stuck_task_and_queue(self):
        with tempfile.TemporaryDirectory() as d:
            inbox = {"tasks": [{"id": "t", "status": "open", "to": "claude", "created_at": "2026-10-13T00:00:00Z", "text": "сделать"},
                               {"id": "u", "status": "done", "created_at": "2026-10-01T00:00:00Z"}]}
            queue = {"items": [{"scene_id": 24, "state": "blocked_owner_decision"}, {"scene_id": 25, "state": "submitted"},
                               {"scene_id": 41, "state": "waiting_for_slot"}]}
            root = repo(d, extra={"ops/B.md": "# B\nбез шапки\n", "ops/owner-tasks.json": json.dumps(inbox),
                                  "ops/topview-launch-queue.json": json.dumps(queue)})
            res = ch.check(root, NOW)
            self.assertEqual(codes(res), ["ops-unchecked", "queue-scene-gone", "task-stuck"])
            self.assertIn("24", next(p["text"] for p in res["problems"] if p["code"] == "queue-scene-gone"))

    def test_fail_only_on_new_warning(self):
        with tempfile.TemporaryDirectory() as d:
            root = repo(d, handoff="## 10.10.2026\n")
            self.assertEqual(ch.main([str(root), "--write", "--fail-on-new"]), 0)   # first run: no baseline
            self.assertEqual(ch.main([str(root), "--write", "--fail-on-new"]), 0)   # same problem again: quiet
            (root / "USER-GUIDE.md").write_text("`scripts/gone.py`\n", encoding="utf-8")
            self.assertEqual(ch.main([str(root), "--write", "--fail-on-new"]), 1)   # new problem: one e-mail
            self.assertEqual(ch.main([str(root), "--write", "--fail-on-new"]), 0)

    def test_instruction_100kb_is_a_warning_and_60kb_stays_info(self):
        with tempfile.TemporaryDirectory() as d:
            root = repo(d, extra={"SYNC-RUNBOOK.md": "x" * 100_001, "USER-GUIDE.md": "y" * 70_000})
            res = ch.check(root, NOW)
            levels = {(p["code"], p["level"], p["file"]) for p in res["problems"]}
            self.assertIn(("instruction-size", "warn", "SYNC-RUNBOOK.md"), levels)
            self.assertIn(("instruction-size", "info", "USER-GUIDE.md"), levels)

    def test_old_selected_work_warns_for_root_and_any_project(self):
        with tempfile.TemporaryDirectory() as d:
            packet = {"selected_work": {"work_id": "S89C", "verified_at": "2026-10-01T00:00:00Z"}}
            other = {"selected_work": {"work_id": "NEXT", "verified_at": "2026-10-02T00:00:00Z"}}
            reg = {"projects": [{"id": "rootfilm", "root": "."}, {"id": "next", "root": "projects/next"}]}
            root = repo(d, extra={"shadow/resume-packet.json": json.dumps(packet),
                                  "projects/projects.json": json.dumps(reg),
                                  "projects/next/shadow/resume-packet.json": json.dumps(other)})
            res = ch.check(root, NOW)
            files = [p["file"] for p in res["problems"] if p["code"] == "resume-selected-stale"]
            self.assertIn("shadow/resume-packet.json", files)
            self.assertIn("projects/next/shadow/resume-packet.json", files)

    def test_old_waiting_for_owner_selection_is_a_note(self):
        with tempfile.TemporaryDirectory() as d:
            kd = {"selected_work": {"work_id": "KD-WAIT-OWNER", "status": "waiting_for_owner",
                                    "verified_at": "2026-10-01T00:00:00Z"}}
            reg = {"projects": [{"id": "kd", "root": "projects/kd"}]}
            root = repo(d, extra={"projects/projects.json": json.dumps(reg),
                                  "projects/kd/shadow/resume-packet.json": json.dumps(kd)})
            res = ch.check(root, NOW)
            levels = {(p["code"], p["level"]) for p in res["problems"]
                      if p["file"] == "projects/kd/shadow/resume-packet.json"}
            self.assertIn(("resume-selected-waiting", "info"), levels)
            self.assertNotIn(("resume-selected-stale", "warn"), levels)

    def test_pages_size_uses_the_publish_mode(self):
        with tempfile.TemporaryDirectory() as d:
            root = repo(d, extra={"ops/pages-deploy.json": json.dumps({"source": "legacy"})})
            import pages_publish
            original = pages_publish.published_bytes
            pages_publish.published_bytes = lambda root, mode=None: ch.PAGES_WARN_BYTES
            try:
                res = ch.check(root, NOW)
            finally:
                pages_publish.published_bytes = original
            self.assertIn("pages-size", codes(res))


    def test_media_over_1mb_is_a_warning_documents_are_not(self):
        with tempfile.TemporaryDirectory() as d:
            root = repo(d)
            (root / "references" / "scenes").mkdir(parents=True)
            (root / "references" / "scenes" / "big.png").write_bytes(b"x" * 1_000_001)
            (root / "video-prompts.md").write_bytes(b"y" * 1_200_000)
            res = ch.check(root, NOW)
            levels = {(p["code"], p["level"]) for p in res["problems"]}
            self.assertIn(("heavy-repo-file", "warn"), levels)
            text = " ".join(p["text"] for p in res["problems"] if p["code"] == "heavy-repo-file")
            self.assertIn("references/scenes/big.png", text)
            self.assertNotIn("video-prompts.md", text)


if __name__ == "__main__":
    unittest.main()

    def test_projects_handoff_size_queue_and_lock(self):
        with tempfile.TemporaryDirectory() as d:
            root = repo(d)
            km = root / "projects" / "km"
            (km / "ops").mkdir(parents=True)
            reg = {"projects": [{"id": "seregius", "root": "."},
                                {"id": "km", "name": "Котмонавты", "root": "projects/km",
                                 "handoff": "projects/km/HANDOFF.md", "status": "projects/km/project-status.json",
                                 "queue": "projects/km/ops/topview-launch-queue.json", "lock": "projects/km/canon-lock.json"}]}
            (root / "projects" / "projects.json").write_text(json.dumps(reg), encoding="utf-8")
            (km / "HANDOFF.md").write_text("## СЕЙЧАС (18.10.2026)\nкоротко\n", encoding="utf-8")
            (km / "project-status.json").write_text(json.dumps({"scene_ids": [1, 2], "health": "ok"}), encoding="utf-8")
            (km / "ops" / "topview-launch-queue.json").write_text(json.dumps({"items": []}), encoding="utf-8")
            self.assertEqual(ch.check(root, NOW)["status"], "ok")
            (km / "HANDOFF.md").write_text("x" * 13000, encoding="utf-8")
            (km / "ops" / "topview-launch-queue.json").write_text(
                json.dumps({"items": [{"scene_id": 7, "state": "waiting_for_slot"}]}), encoding="utf-8")
            (km / "canon-lock.json").write_text(json.dumps({"state": "held", "holder": "chatgpt",
                                                            "expires_at": "2026-10-17T00:00:00Z"}), encoding="utf-8")
            res = ch.check(root, NOW)
            self.assertEqual(codes(res), ["lock-expired", "project-handoff-size", "queue-scene-gone"])
