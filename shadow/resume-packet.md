# Продолжай — пакет восстановления: Серёгиус

Производный навигатор. Сначала свежий main и `python3 scripts/continue_preflight.py . --project seregius`; разрешением на запуск не является.

Состояние: needs_recovery
Проверено: 2026-12-05T20:18:03+00:00
Задача: не определена — 

Последний подтверждённый этап: нет доказательств
Следующий шаг: восстановить конкретный пробел

## Контрольная точка

# 02.12.2026 — D7 ordinary: приём смены и сверка живого состояния

work_id: SEREGIUS-SHIFT-20261113-T611U

- D7 short takeover: brief generated 30.11 valid=True; all 15/15 invariants present; SHA-256 and byte counts of all 8 canonical sources match current main exactly, including full 2,049,920-byte master. shadow/current-checkpoint read in full; resume-packet state ready; explicit resume_focus preserved. No full-fallback trigger.
- Project Серёгиус health=ok; instruction-sync health=ok (last checked 01.12); root owner tasks open/taken/needs_owner=0. Supabase owner_decisions has one historical needs_owner record to Grok dated 01.11, no pending/in_progress items. Do not take over Grok's task.
- Topview telemetry last healthy robot cycle 2026-12-02T14:21:31Z: 0/6 occupied at 2026-12-02T14:21:24Z, API scope all-owned boards + AI Film latest 100 + direct known active. This is a telemetry snapshot, not a current browser scan. Root launch queue last changed 2026-11-26T20:59:50Z; stale for launch decisions. S89C task 5d1f4fc1b4e548a7828892c73b672990 is already submitted; do not repeat. Root queue has unresolved submitting/claimed items without task IDs (including 1-W10, S89F and S89D-R2); preserve and reconcile, never reset/retry. Stikhiy items live in shared root queue; its project queue file is empty. launch_order retained from projects/projects.json.
- Capability preflight: Browser.list_tabs refused with originating-browser-context-required. No current authenticated Topview UI, complete all-board scan, native input-upload verification or Unlimited0/price0 proof. Therefore no claim, intent or Create; no credits spent. The API snapshot does not authorize a launch.
- Monitor role: robot remains primary; last verified scheduled cycle health=ok at 2026-12-02T14:21:31Z. Equivalent monitor_role dry-run for ChatGPT is skip (healthy primary inside 180-minute failover), so telemetry is not written and no fake heartbeat is created.
- Ordinary foreground ownership advanced epoch 7→8 under own root lock; Work foreground and route_generation unchanged. Next safe step: in a real authorized browser context perform full account scan, reconcile every claimed/submitting/unknown task, re-read current root queue and project launch_order; only then follow launcher_entry gates for one already-authorized ready item with verified Unlimited=true and creditsCost=0. Keep this work focused on the existing SEREGIUS-SHIFT-20261113-T611U; no new scene or schedule.

checked_at: 2026-12-02T14:48:03.628Z

## Обязательные правила

- Since 11.10.2026: GitHub main = canon (master + 7 docs, status, site); Drive / Notion / Library / Project files = read-only backups; Topview = telemetry; Notion = story. — `NEW-CHAT-HANDOFF.md`
- One master: video-prompts.md in GitHub main; no v2/final/copy. — `AI-PROJECT-GUIDE.md`
- Before any master write: fresh git pull of main; minimal commit → SYNC-TRIGGER → validator health=ok → Pages → verification; rejected push = another writer, redo from scratch. — `NEW-CHAT-HANDOFF.md`
- Instruction edits: fresh pull → minimal commit → scripts/cert_github.py → push → verify; never replay a stale write. — `NEW-CHAT-HANDOFF.md`
- Scene IDs stable; retired IDs never reused; rerender keeps the same Scene ID. — `AI-PROJECT-GUIDE.md`
- Topview technical success ≠ editorial approval; never auto approve/rerun/delete/close. — `SYNC-RUNBOOK.md`
- Slot capacity 6; one active task = one slot; a terminal task frees its slot at once; canonical slow is cleared only by an explicit owner button (11.10.2026), never by a technical terminal. — `ops/TOPVIEW-CANONICAL-STATE.md`
- One writer, decided by monitor-role.json + scripts/monitor_role.py: since 13.10.2026 the GitHub robot (topview-robot.yml → robot_telemetry.py, every 10 min via Supabase pg_cron) is primary, ChatGPT is standby and takes over only after 180 min without a verified healthy robot cycle; the Claude monitor is off; kill switch ROBOT_TELEMETRY=shadow. Old ChatGPT HH:00 monitor and archived Recovery/slot-watcher stay off. — `NEW-CHAT-HANDOFF.md`
- Never fake checked_at/queue/ETA; partial phases keep last confirmed timestamps. — `ops/TOPVIEW-CANONICAL-STATE.md`
- Owner decides only creative/editorial choices, ambiguous task↔Scene mapping, approval, rerender, deletion/closing; deterministic work is done by the agent; never ask for info already in sources. — `AI-PROJECT-GUIDE.md`
- Every copyable prompt is self-contained: identity lock, reference roles/priority, camera/space, timeline, native audio, negatives, FRAME FILL. — `PROMPT-STYLE-GUIDE.md`
- Material workflow/site/authority/recovery change → relevant canonical docs + SAME handoff → cert_github.py certificate → push to main → Notion pointer → backup copies (best-effort). — `SYNC-RUNBOOK.md`
- Agents may launch only owner-authorized queue items via the website in Unlimited mode at zero credits. Paid Topview launches are performed only by the owner. — `SYNC-RUNBOOK.md`
- Library is best-effort, never a completion gate. — `SYNC-RUNBOOK.md`
- Never say «готово» before the relevant read-back/verification passed. — `SYNC-RUNBOOK.md`

## Прочитать под задачу


## Перед действием

- Fresh main and canon lock before writing
- Open owner_decisions and agent inbox; do not infer approval from this packet
- Current capabilities; for a video submit use all-project slot scan, input/QC, Unlimited0 and CAS claim

## Незавершённые отправки

Existing task ID: inspect, never resubmit. Claim/unknown without receipt: reconcile first; no retry.
Задач с сохранённым task ID: 118
- S28-A5-20261023: reconcile_without_resubmitting
- S89D-WAN30-R2: reconcile_without_resubmitting
- S89F-WAN30: reconcile_without_resubmitting
- S89F-WAN30-R2: reconcile_without_resubmitting

## Пробелы

- brief was invalid at generation
- master vs project-status sha256 mismatch
- selected checkpoint hash mismatch
