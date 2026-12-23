# Продолжай — пакет восстановления: Серёгиус

Производный навигатор. Сначала свежий main и `python3 scripts/continue_preflight.py . --project seregius`; разрешением на запуск не является.

Состояние: ready
Проверено: 2026-12-23T19:53:06+00:00
Задача: SEREGIUS-SHIFT-20261113-T611U — Смена 13.11 t611u: очередь 48.4 и 89, отзыв по версиям Grok

Последний подтверждённый этап: 08.12 сверка: живая работа Серёгиуса — сцена 90; S90A–S90L и R2 отправлены, S90M–S90S ждут слота; слоты 4/6 (телеметрия 08.12 17:40 МСК). Пакет с 02.12 был needs_recovery из-за SHA раздела вместе с разделителем ---.
Следующий шаг: При освобождении слота сверить свежую очередь и антидубли; затем следующий разрешённый элемент сцены 90 из S90M–S90S. Отправленные части сцены 90 не повторять; claimed/submitting без task ID сверять, не сбрасывать.

## Контрольная точка

# 08.12.2026 — Сверка фокуса Серёгиуса по фактическому состоянию main

work_id: SEREGIUS-SHIFT-20261113-T611U

- Фокус регистра (`work-resume-register.json` → `resume_focus`) прежний: `SEREGIUS-SHIFT-20261113-T611U`. Отдельной записи работы для сцены 90 в регистре нет, новый ID не заводился. Пакет `shadow/resume-packet.json` с 02.12 был `needs_recovery` («selected checkpoint hash mismatch»): при записи 02.12 SHA-256 раздела контрольной точки посчитали вместе с закрывающим разделителем `---`, а проверка (`scripts/resume_state.py`) его отбрасывает. Текст раздела не менялся.
- Фактическая работа Серёгиуса с 05.12 — сцена 90 «Реклама 2000-х со звёздными войнами» (S90A–S90S), поставлена в очередь 05.12.2026 по поручению владельца t1101u. В очереди `ops/topview-launch-queue.json` (обновлена 07.12.2026 22:05 UTC): 14 элементов сцены 90 `submitted` (S90A–S90L, S90A-WAN30-R2, S90E-WAN30-R2), 7 `waiting_for_slot` (S90M–S90S).
- Телеметрия `topview-status.json` 08.12.2026 14:40 UTC (17:40 МСК): занято 4 из 6 слотов, все сцена 90, `init`: S90A-WAN30-R2, S90L, S90K, S90E-WAN30-R2. Последняя отправка — S90E-WAN30-R2 08.12.2026 10:47 МСК, один Create, Unlimited, 0 кредитов; квитанция `reports/topview-queue-2026-12-08/S90E-WAN30-R2-2026-12-08T074750Z.json`.
- Неразобранные записи очереди без task ID сохраняются: `claimed` S28-A5-20261023 и S89D-WAN30-R2, `submitting` S89F-WAN30 и S89F-WAN30-R2. Сверять, не сбрасывать и не повторять.
- Следующий шаг: при освобождении слота сверить свежую очередь и антидубли, затем по разрешённой очереди следующий элемент сцены 90 из S90M–S90S (бесплатный маршрут — `ops/TOPVIEW-FREE-LAUNCH.md`). Уже отправленные части сцены 90 не повторять. Success ≠ approval, приёмка — владельцу.

checked_at: 2026-12-08T15:04:00+00:00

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

- `ops/LAUNCHER-ENTRY.md`
- `ops/TOPVIEW-FREE-LAUNCH.md`

## Перед действием

- Fresh main and canon lock before writing
- Open owner_decisions and agent inbox; do not infer approval from this packet
- Current capabilities; for a video submit use all-project slot scan, input/QC, Unlimited0 and CAS claim

## Незавершённые отправки

Existing task ID: inspect, never resubmit. Claim/unknown without receipt: reconcile first; no retry.
Задач с сохранённым task ID: 153
- 18-S01-SEED20: reconcile_without_resubmitting
- 18-S02-SEED20: reconcile_without_resubmitting
- 18-S03-SEED20: reconcile_without_resubmitting
- 18-S04-SEED20: reconcile_without_resubmitting
- S28-A5-20261023: reconcile_without_resubmitting
- S89D-WAN30-R2: reconcile_without_resubmitting
- S89F-WAN30: reconcile_without_resubmitting
- S89F-WAN30-R2: reconcile_without_resubmitting

## Пробелы

Нет ошибок локальной проверки. Живые проверки выше обязательны.
