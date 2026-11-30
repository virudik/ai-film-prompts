#!/usr/bin/env python3
"""Offline integration/self-recovery tests for AI Film state invariants.

No network calls, no Topview renders, and no production artifact writes.
"""
import copy
import json
import re
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / "scripts" / "build_project_status.py"
MASTER = ROOT / "video-prompts.md"
TOPVIEW = ROOT / "topview-status.json"
TASKMAP = ROOT / "topview-task-map.json"
CHECKPOINT = ROOT / "topview-checkpoint.json"
INSTR = ROOT / "instruction-sync-status.json"
SYNCED_AT = json.loads((ROOT / "project-status.json").read_text(encoding="utf-8"))["synced_at"]


def run_validator(master=MASTER, topview=TOPVIEW, taskmap=TASKMAP, instr=INSTR):
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "status.json"
        p = subprocess.run(
            [
                "python3", str(BUILD), str(master), "--output", str(out),
                "--synced-at", SYNCED_AT,
                "--instruction-status-file", str(instr),
                "--topview-status-file", str(topview),
                "--topview-task-map-file", str(taskmap),
            ],
            cwd=ROOT, text=True, capture_output=True,
        )
        status = json.loads(out.read_text(encoding="utf-8")) if out.exists() else None
        if status is None:
            try:
                status = json.loads(p.stdout)
            except (json.JSONDecodeError, TypeError):
                status = None
        return p, status


def write_json(path, obj):
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def active_fixture(top, task):
    """Keep transition tests useful even when the live queue is empty."""
    master = MASTER.read_text(encoding="utf-8")
    if task["active_by_scene"]:
        return master
    scenes = json.loads((ROOT / "project-status.json").read_text())["scene_ids"]
    # The canonical slow-list may stay non-empty while no film task is active (owner holds, other
    # projects' tasks only). Then reuse a listed slow scene and keep the master text untouched.
    slow_line = re.search(r"^- \*\*⏳ \d+\*\*[^\n]*?: \*\*([\d, ]+)\*\*", master, re.M)
    slow = [s.strip() for s in slow_line.group(1).split(",")] if slow_line else []
    listed = [s for s in slow if s in top["scenes"]]
    sid = listed[0] if listed else next(str(n) for n in scenes if str(n) in top["scenes"])
    task_id = "offline-active-fixture"
    row = copy.deepcopy(top["scenes"][sid])
    row.update(scene_id=int(sid), task_id=task_id, topview_status="running",
               active_task_ids=[task_id], completed_at=None)
    top["scenes"][sid] = copy.deepcopy(row)
    top.update(active_tasks=[row], occupied_slots=1, free_slots=5)
    task["active_by_scene"] = {sid: [task_id]}
    if listed:
        return master
    master = re.sub(r"^- \*\*⏳.*$", f"- **⏳ 1** сцена сейчас в медленной генерации: **{sid}**.", master, count=1, flags=re.M)
    label = "⏳ В МЕДЛЕННОЙ ГЕНЕРАЦИИ"
    master = master.replace("|---|---|---|\n", f"|---|---|---|\n| {sid} — Offline fixture | {label} | Wait |\n", 1)
    master = re.sub(rf"(^\| {sid} \| .*?\]\(#scene-{sid}\))", rf"\1<br>**{label}**", master, count=1, flags=re.M)
    master = re.sub(rf"(^## Сцена {sid} —[^\n]*)", rf"\1\n\n**{label}**", master, count=1, flags=re.M)
    return master


class IntegrationRecoveryTests(unittest.TestCase):
    def test_production_snapshot_is_green(self):
        p, status = run_validator()
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertEqual(status["health"], "ok")

    def test_multi_task_one_scene_counts_slots_not_unique_scenes(self):
        top = json.loads(TOPVIEW.read_text(encoding="utf-8"))
        task = json.loads(TASKMAP.read_text(encoding="utf-8"))
        self.assertEqual(top["occupied_slots"], len(top["active_tasks"]))
        # Unmapped provider tasks still occupy physical slots; never invent a scene.
        mapped_ids = [tid for ids in task["active_by_scene"].values() for tid in ids]
        known_rows = [row for row in top["active_tasks"] if row.get("scene_id") is not None]
        unmapped_rows = [row for row in top["active_tasks"] if row.get("scene_id") is None]
        self.assertCountEqual(mapped_ids, [row["task_id"] for row in known_rows])
        self.assertEqual(top["occupied_slots"], len(mapped_ids) + len(unmapped_rows))
        self.assertEqual(len({row["task_id"] for row in top["active_tasks"]}), top["occupied_slots"])
        status_slow = set(run_validator()[1]["slow_scenes"])
        self.assertTrue({int(s) for s in task["active_by_scene"]}.issubset(status_slow))
        # Owner-pending scenes may outnumber currently occupied Topview slots.

    def test_terminal_transition_keeps_scene_slow_until_last_task(self):
        top = json.loads(TOPVIEW.read_text(encoding="utf-8"))
        task = json.loads(TASKMAP.read_text(encoding="utf-8"))
        master_text = active_fixture(top, task)
        sid = next(iter(task["active_by_scene"]))
        original = list(task["active_by_scene"][sid])
        base = original[0]
        synthetic = base + "-synthetic-second"
        task["active_by_scene"][sid] = [base, synthetic]
        base_row = next(x for x in top["active_tasks"] if str(x["scene_id"]) == sid)
        extra = copy.deepcopy(base_row); extra["task_id"] = synthetic
        top["active_tasks"].append(extra)
        top["scenes"][sid]["active_task_ids"] = [base, synthetic]
        top["scenes"][sid]["task_id"] = synthetic
        completed = base
        task["active_by_scene"][sid] = [synthetic]
        top["active_tasks"] = [x for x in top["active_tasks"] if x["task_id"] != completed]
        top["scenes"][sid]["active_task_ids"] = [synthetic]
        top["scenes"][sid]["task_id"] = synthetic
        top["occupied_slots"] = len(top["active_tasks"])
        top["free_slots"] = max(0, top["slot_capacity"] - top["occupied_slots"])
        with tempfile.TemporaryDirectory() as td:
            tp, mp = Path(td)/"top.json", Path(td)/"map.json"
            master = Path(td)/"master.md"; master.write_text(master_text, encoding="utf-8")
            write_json(tp, top); write_json(mp, task)
            p, status = run_validator(master=master, topview=tp, taskmap=mp)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn(int(sid), status["slow_scenes"])

    def test_terminal_last_task_requires_slow_removal(self):
        top = json.loads(TOPVIEW.read_text(encoding="utf-8"))
        task = json.loads(TASKMAP.read_text(encoding="utf-8"))
        master_text = active_fixture(top, task)
        sid = next(iter(task["active_by_scene"]))
        terminal_id = task["active_by_scene"][sid][0]
        for row in top["active_tasks"]:
            if row["task_id"] == terminal_id:
                row["topview_status"] = "success"
        top["scenes"][sid]["topview_status"] = "success"
        with tempfile.TemporaryDirectory() as td:
            tp, mp = Path(td)/"top.json", Path(td)/"map.json"
            master = Path(td)/"master.md"; master.write_text(master_text, encoding="utf-8")
            write_json(tp, top); write_json(mp, task)
            p, status = run_validator(master=master, topview=tp, taskmap=mp)
            self.assertNotEqual(p.returncode, 0)
            self.assertFalse(status["checks"]["topview_active_statuses_valid"])


    def test_last_task_terminal_does_not_auto_clear_canonical_slow(self):
        top = json.loads(TOPVIEW.read_text(encoding="utf-8"))
        task = json.loads(TASKMAP.read_text(encoding="utf-8"))
        master_text = active_fixture(top, task)
        sid = next(iter(task["active_by_scene"]))
        terminal_id = task["active_by_scene"][sid][0]
        top["active_tasks"] = [t for t in top["active_tasks"] if t["task_id"] != terminal_id]
        top["scenes"][sid]["active_task_ids"] = []
        top["scenes"][sid]["topview_status"] = "success"
        task["active_by_scene"].pop(sid)
        task["processed_tasks"].append({"task_id": terminal_id, "scene_id": int(sid),
                                         "final_status": "success", "finished_at": "2026-10-11T16:00:00Z"})
        top["occupied_slots"] = len(top["active_tasks"])
        top["free_slots"] = top["slot_capacity"] - top["occupied_slots"]
        with tempfile.TemporaryDirectory() as td:
            mp, tp, master = Path(td)/"map.json", Path(td)/"top.json", Path(td)/"master.md"
            write_json(mp, task); write_json(tp, top); master.write_text(master_text, encoding="utf-8")
            p, status = run_validator(master=master, topview=tp, taskmap=mp)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertIn(int(sid), status["slow_scenes"])

    def test_site_keeps_terminal_rows_and_version_links_until_owner_release(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("runtimeSlowIds().filter(sid=>!active.has(sid))", html)
        self.assertIn("sceneResultAttempts(sceneId,tv)", html)
        self.assertIn("topview-task-map.json?fresh=", html)
        self.assertIn("▶ Версия ", html)
        self.assertIn("link.textContent=\'▶ Ролик \'+(i+1)", html)
        self.assertIn("✅ Готово", html)
        self.assertIn("const DONE_ACTIONS=[['tv_drop_task','Не ждать'", html)
        # ready (success) rows must not offer «Не ждать»; failed / pending rows keep it
        self.assertIn("a==='tv_drop_task'&&tr.querySelector('.tv-status.success')", html)
        self.assertNotIn("now-done>21*864e5", html)
        self.assertNotIn("l&&l.reviewed===true", html)

    def test_stale_conflicting_topview_snapshot_is_rejected(self):
        top = json.loads(TOPVIEW.read_text(encoding="utf-8"))
        top["occupied_slots"] += 1
        with tempfile.TemporaryDirectory() as td:
            tp = Path(td)/"top.json"; write_json(tp, top)
            p, status = run_validator(topview=tp)
            self.assertNotEqual(p.returncode, 0)
            self.assertFalse(status["checks"]["topview_occupied_matches_active_tasks"])

    def test_task_map_drift_is_nonblocking_maintenance(self):
        top = json.loads(TOPVIEW.read_text(encoding="utf-8"))
        task = json.loads(TASKMAP.read_text(encoding="utf-8"))
        master_text = active_fixture(top, task)
        sid = next(iter(task["active_by_scene"]))
        task["active_by_scene"][sid] = []
        with tempfile.TemporaryDirectory() as td:
            mp = Path(td) / "map.json"
            master = Path(td)/"master.md"; master.write_text(master_text, encoding="utf-8")
            tp = Path(td)/"top.json"; write_json(tp, top)
            write_json(mp, task)
            p, status = run_validator(master=master, topview=tp, taskmap=mp)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(status["health"], "ok")
            self.assertEqual(status["maintenance"]["topview_task_map"]["state"], "drift")
            self.assertFalse(status["maintenance"]["topview_task_map"]["blocking"])

    def _validate_master_bytes(self, data):
        with tempfile.TemporaryDirectory() as td:
            master = Path(td) / "master.md"; master.write_bytes(data)
            return run_validator(master=master)

    def test_crlf_master_is_detected_even_when_blank_lines_hide_behind_cr(self):
        lf = MASTER.read_bytes().replace(b"\r\n", b"\n")
        crlf = lf.replace(b"\n", b"\r\n")
        p, status = self._validate_master_bytes(crlf)
        self.assertNotEqual(status["health"], "ok")
        self.assertFalse(status["checks"]["canonical_master_lf_line_endings"])
        gap = crlf.replace(b"\r\n---\r\n", b"\r\n---\r\n\r\n", 1)
        p, status = self._validate_master_bytes(gap)
        self.assertFalse(status["checks"]["canonical_master_blank_spacing_compact"])

    def test_instruction_certificate_hash_mismatch_is_not_green(self):
        instr = json.loads(INSTR.read_text(encoding="utf-8"))
        name = next(iter(instr["files"]))
        instr["files"][name]["mirror_sha256"] = "0" * 64
        instr["files"][name]["match"] = False
        instr["all_match"] = False
        with tempfile.TemporaryDirectory() as td:
            ip = Path(td) / "instr.json"; write_json(ip, instr)
            p, status = run_validator(instr=ip)
            self.assertNotEqual(status["health"], "ok")

    def test_active_task_for_unknown_scene_is_rejected(self):
        top = json.loads(TOPVIEW.read_text(encoding="utf-8"))
        task = json.loads(TASKMAP.read_text(encoding="utf-8"))
        unknown = 9999
        row = {"scene_id": unknown, "task_id": "offline-unknown-scene", "model": "Wan 3.0",
               "topview_status": "init", "started_at": top.get("checked_at"), "verified": True}
        top["active_tasks"] = list(top.get("active_tasks") or []) + [row]
        top["occupied_slots"] = len(top["active_tasks"])
        top["free_slots"] = max(0, top["slot_capacity"] - top["occupied_slots"])
        with tempfile.TemporaryDirectory() as td:
            tp = Path(td) / "top.json"; write_json(tp, top)
            p, status = run_validator(topview=tp)
            self.assertNotEqual(p.returncode, 0)
            self.assertFalse(status["checks"]["topview_active_scene_ids_exist"])

    def test_stable_topview_checkpoint_matches_public_snapshot(self):
        top = json.loads(TOPVIEW.read_text(encoding="utf-8"))
        checkpoint = json.loads(CHECKPOINT.read_text(encoding="utf-8"))
        self.assertEqual(checkpoint["checked_at"], top["checked_at"])
        self.assertEqual(checkpoint["occupied_slots"], top["occupied_slots"])
        self.assertEqual(
            sorted(checkpoint["active_task_ids"]),
            sorted(x["task_id"] for x in top["active_tasks"]),
        )
        self.assertEqual(
            sorted(checkpoint["active_scene_ids"]),
            sorted({x["scene_id"] for x in top["active_tasks"] if x.get("scene_id") is not None}),
        )

    def test_stale_instruction_certificate_is_maintenance_not_sync_failure(self):
        instr = json.loads(INSTR.read_text(encoding="utf-8"))
        instr["checked_at"] = "2026-01-01T00:00:00Z"
        instr["health"] = "ok"
        instr["all_match"] = True
        with tempfile.TemporaryDirectory() as td:
            ip = Path(td) / "instruction.json"
            write_json(ip, instr)
            p, status = run_validator(instr=ip)
            self.assertEqual(p.returncode, 0, p.stderr)
            self.assertEqual(status["health"], "ok")
            self.assertEqual(status["instruction_sync"]["health"], "stale")
            self.assertEqual(status["warnings"], [])
            self.assertFalse(status["maintenance"]["instruction_verification"]["blocking"])

    def test_control_center_separates_scenes_from_generation_slots(self):
        html = (ROOT / "index.html").read_text(encoding="utf-8")
        self.assertIn("$('metricSlow').textContent=runtimeTopview.occupied+' из '+runtimeTopview.capacity;", html)
        self.assertIn("$('metricSlowMeta').textContent='Свободно '+runtimeTopview.free;", html)
        self.assertNotIn("metricSlowIds", html)
        self.assertIn("cap.innerHTML='занято '+occupied+' из '+capacity+' · свободно '+free", html)
        self.assertNotIn('id="metricWorkIds"', html)
        self.assertIn('id="backToTop"', html)
        self.assertIn('id="sideResize"', html)
        self.assertIn('--sidebar-width:328px', html)
        self.assertIn('SIDEBAR_DEFAULT=328', html)
        self.assertNotIn('id="filterPanel"', html)
        self.assertIn('<div id="filters" class="filters"></div>', html)
        self.assertIn('now-card-head', html)
        self.assertIn('.now-card.now-next .now-list{display:grid;grid-template-columns:repeat(2,minmax(0,1fr))', html)
        self.assertIn("'now-next'", html)
        self.assertIn('Инструкции: СВЕРКА >3 Ч НАЗАД', html)
        self.assertNotIn('ПРОВЕРКА УСТАРЕЛА', html)
        self.assertIn('GitHub main — канон · Drive — копия', html)
        self.assertNotIn('Drive — канон · GitHub Pages — только чтение', html)
        self.assertIn("chip('Проверка GitHub',", html)
        self.assertNotIn('Drive→GitHub', html)
        self.assertIn('id="analysisPicker"', html)
        self.assertIn('>Монтажный разбор</summary>', html)
        self.assertNotIn('>Монтажный разбор фильма<', html)
        self.assertIn('Seregius_montazhny_razbor.html', html)
        self.assertIn('Seregius_montazhny_razbor-2.html', html)
        self.assertTrue((ROOT / "Seregius_montazhny_razbor.html").exists())
        self.assertTrue((ROOT / "Seregius_montazhny_razbor-2.html").exists())
        self.assertIn("$('projectStatus').textContent=`${s.scenes} активных сцен · ${s.prompt_texts} промтов · ${s.work_items_count} рабочих направлений`;", html)
        self.assertNotIn('id="schema"', html)
        self.assertIn("instruction!=='error'", html)
        self.assertIn("const authoritativeHealthy=s.health==='ok'&&instruction!=='error'&&masterHashMatches;", html)
        self.assertIn("✓ ПРОЕКТ СИНХРОНИЗИРОВАН", html)
        self.assertIn("✕ ОШИБКА СИНХРОНИЗАЦИИ", html)
        self.assertIn("Проверка Topview устарела", html)

    def test_unified_monitor_configuration_agrees_across_runtime_records(self):
        # Offline contract only: live scheduler state is verified separately via peek.
        # Retired tasks must not be restored by the former two-automation watchdog rule.
        state = json.loads((ROOT / "automation-monitor-status.json").read_text(encoding="utf-8"))
        certificate = json.loads(INSTR.read_text(encoding="utf-8"))
        schedule = certificate["automation_schedule"]
        primary = state["automation"]
        retired = state["retired_automations"]
        self.assertEqual(schedule["active_project_automation_count"], 1)
        self.assertEqual(schedule["active_automation_id"], primary["id"])
        self.assertEqual(schedule["schedule"], primary["schedule"])
        self.assertEqual(primary["timing_mode"], "exact_schedule")
        self.assertEqual(primary["timezone"], schedule["timezone"])
        self.assertEqual(set(schedule["retired_automation_ids"]), {item["id"] for item in retired})
        self.assertNotIn(primary["id"], {item["id"] for item in retired})
        self.assertFalse(any(item["is_enabled"] for item in retired))
        self.assertFalse(certificate["recovery_sync"]["separately_scheduled"])


if __name__ == "__main__":
    unittest.main()
