# Продолжай — пакет восстановления: Стахий

Производный навигатор. Сначала свежий main и `python3 scripts/continue_preflight.py . --project stikhiy`; разрешением на запуск не является.

Состояние: needs_recovery
Проверено: 2026-12-16T16:52:31+00:00
Задача: STIKHIY-SCENE1-20261118 — Стахий: сцена 1 и разбивка 15/30 секунд

Последний подтверждённый этап: 08.12: сцена 1 v3 «как в сериале» готова — 41 шот 1-V01…1-V41; актуальный монтаж v3.1 04:36 (https://yadi.sk/i/kA3V72DPtKXzwA), прежний v3 сохранён.
Следующий шаг: Приёмка монтажа v3.1 — за владельцем; без его решения новые генерации и версии не запускать.

## Контрольная точка

# 08.12.2026 — Стахий: сцена 1 v3 «как в сериале» готова, актуальный монтаж v3.1

work_id: STIKHIY-SCENE1-20261118

- Сцена 1 v3 «как в сериале» готова (08.12.2026): 41 шот 1-V01…1-V41, монтаж 04:36. Больше диалогов, динамики и крупных планов; закадровый голос звучит дважды (S38, S41). Сценарий и покадровый план — `projects/stikhiy/references/scenes/scene-1/v3/scenario-v3.md`. Коммит 2cb173413.
- Актуальный монтаж — v3.1: https://yadi.sk/i/kA3V72DPtKXzwA (04:36, 1080×1920). В v3.1 перегенерированы шоты S01, S35, S36, S38, S39, S41, их промты исправлены. Прежний монтаж v3 сохранён: https://yadi.sk/i/Cgb2x5TEYPsI3g. Коммит a499a5e1d.
- Следующий шаг: приёмка v3.1 — за владельцем. Без его решения новые генерации и новые версии не запускать.

checked_at: 2026-12-08T15:27:00+00:00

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

- `projects/stikhiy/references/scenes/scene-1/v3/scenario-v3.md`

## Перед действием

- Fresh main and canon lock before writing
- Open owner_decisions and agent inbox; do not infer approval from this packet
- Current capabilities; for a video submit use all-project slot scan, input/QC, Unlimited0 and CAS claim

## Незавершённые отправки

Existing task ID: inspect, never resubmit. Claim/unknown without receipt: reconcile first; no retry.
Задач с сохранённым task ID: 0

## Пробелы

- brief was invalid at generation
- instruction certificate mismatch: NEW-CHAT-HANDOFF.md
- project-status health not ok
- project master/status mismatch: stikhiy
