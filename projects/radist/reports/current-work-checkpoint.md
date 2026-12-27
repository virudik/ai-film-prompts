# Контрольная точка — комплексная редактура качества проекта «Радист»

## 27.12.2026 — сжатие хендофа
Хендоф проекта ужат ниже 12 КБ. Полный прежний текст и сверка 22.12 сохранены в `archive/handoff-log.md`. Сейчас: Сцены 2 и 20 отправлены; новогодние ролики в папке «Новогодний радист»; сцены 3–19 ждут «да»; открыт PR #2148.


Дата: 2026-12-22
work_id: RADIST-PROMPT-QA-20261222
Статус: in_progress

## Команда и границы
Владелец поручил: «Исправь и доработай всё о чем написал. Включая уже отправленные с генерацию сцены».
Объём: все 19 сцен проекта Radist; автономность промтов, соответствие ссылок/референсов их ролям, continuity DeLorean и героя, сцены/эпохи, метаданные, реестр персонажей/активов, манифесты, журнал фактически отправленных Topview частей и проверка статуса сайта.
Запрещено: оплачиваемые генерации; Topview Create; rerun; approve/delete/close; изменение параметров или prompt text уже созданных Topview задач. История фактически отправленного сохраняется verbatim. Новая редакция master предназначена для будущих разрешённых запусков.

## Исходное состояние (fresh main, 22.12.2026)
- Репозиторий: virudik/ai-film-prompts, branch main.
- Project lock: acquired by chatgpt:work:radist-quality-20261222.
- Master: projects/radist/video-prompts.md, blob SHA aa99c18441fa5f00f589bf3f5d34f34a181820e4.
- Project instructions: projects/radist/INSTRUCTIONS.md, SHA 1a511b5e51c9e76ac5c897f202237d68fdb4fbd7.
- Character registry: projects/radist/character-references.json, SHA 222d1f7fca42de342745d845a90ee55cfeff1be0.
- Film order: projects/radist/film-order.json, SHA f6afa6c33dd5968d01d72021bd33facfa5c6f89a.
- Queue: ops/topview-launch-queue.json. Radist items are in shared queue; project-local queue is intentionally empty/paused.
- Current project status says 19 scenes / 139 prompt texts; its master SHA256/bytes must be rebuilt after edits.
- Current project resume packet says needs_recovery only because this checkpoint file did not exist. This file is created to repair that missing recovery source.
- Topview board c934cec563ea45e1b37d12657821ebd5 ("Разное") read-only. Found four submitted New Year tasks:
  S01 f3a288fdd0a8428289190d56615694c7 status success;
  S02 40de00e69e6c4f8eb990f5aa25134822 status init;
  S03 9d305b93c890469ab888cf7e45a43080 status init;
  S04 9edc821d37db4d6aa4a1ec004a7e33a7 status init.
  Each task is 15s, 720p, 16:9, Unlimited. No task was changed.
- Queue S01-S04 have state submitted but task_id=null; live Topview task IDs above are the read-only cross-reference. S05-S07 and S09 remain waiting_for_slot. Other Radist series are blocked_owner_decision/deferred.
- The previous audit's statement that every later DeLorean reference is visually wrong is not accepted without qualification: the 2026 DeLorean image can serve as vehicle-geometry continuity only, not as style/location/era authority. Prompts must state this clearly; era-specific visual references remain prerequisites where needed.
- Scene 2 metadata dialogue.enabled=false is consistent with voiceover/no-speech production if prompt explicitly prohibits generated speech; verify each shot before changing.
- Scene 1 is a legacy showcase collection with completed videos and historical prompts, not a 15s Seedance queue. Preserve its history; do not force new production variants unless a concrete defect is confirmed.

## Plan
1. Inspect all prompt blocks and scene metadata against PROMPT-STYLE-GUIDE.md §§5A, 6, 7, 7A, 8, 11, 16A, 18.
2. Repair only confirmed contradictions/role ambiguities, preserving scene beats and historical source.
3. Add per-scene reference manifests with path, slot, role, SHA256 when available, missing-asset flags and launch readiness; do not invent or fabricate images.
4. Update character/asset registry scene coverage, metadata and scene order only where confirmed.
5. Preserve submitted S01-S04 prompts, parameters, task IDs and outputs in a Radist Topview archive / history; add canonical revision pointers and explicit no-rerun status.
6. Reconcile waiting/deferred queue hashes only for unsubmitted items; do not change submitted item hashes or task states. No launches.
7. Update project instructions/handoff/status and resume register; run available validators/workflows and verify main/Pages.
8. Release project lock after read-back. If a check cannot be run through available tools, record it as unverified, not passed.

## Last confirmed step
Fresh main read, project lock acquired, existing queue and Topview tasks read. No prompt, queue item, task, video or image has been modified.

## Прогресс — 22.12.2026 (после редакторской правки)

- Master commit с правкой ролей референсов и full-frame: 2fc1bbe600bcec22237f3045e7ac3fefd9f21c27; восстановлены все 139 code fences commit d8aa92fda2820e352f4e4d4086e2e8ace176ed35.
- Добавлены 19 manifest.json в references/scenes/scene-1..19; сцены 6–19 помечены blocked_missing_reference_pack (нет утверждённых эпохальных visual anchors и вариантов DeLorean).
- character-references.json синхронизирован, commit 7dd9c5ceed609a8688fa54d6f465f82837240a2c.
- INSTRUCTIONS.md и HANDOFF.md дополнены проектным исключением 15s Seedance 2.0 и reference rules; commits 37d87a0fc2ab0ee46c68914971e4549347421755 и 9f81c55f303fd6191d37ba2454390d05ad1a748e.
- Verbatim snapshots S01–S04 сохранены в topview-video-archive.json; task IDs/statuses сверены read-only. Текущие Topview задачи не изменялись.
- Под общим замком обновлены SHA только 135 неотправленных Radist items; четыре submitted item hashes сохранены.
- Создан отчёт reports/prompt-quality-audit-2026-12-22.md.
- projects-sync workflow обновил project-status.json: synced_at 2026-12-22T08:05:20Z, health=ok. Pages workflow ещё проверяется.
- Найден незакрытый сюжетный промежуток 18-S08 (1:45–2:00). Новый shot не создавался без решения владельца.

## Следующий фактический шаг
1. Read-back всех 139 prompt blocks, 19 manifests и SHA очереди (submitted неизменны).
2. Проверить GitHub Actions Pages и живую страницу.
3. Визуально проверить оставшиеся референсы сцен 2–5; после этого подготовить отдельные референсы эпох для сцен 6–19.
4. Получить решение владельца по 18-S08; до решения не создавать/не запускать новый shot.

## Ограничения
Не было Topview Create, rerun, approve, delete или изменения отправленных task. Settlement у четырёх задач остаётся unknown. Визуальный QC полного набора картинок не завершён.

## Pages deployment — 22.12.2026

- Workflow 51007852298: `Assemble the site` success, `upload-pages-artifact` success, `deploy-pages` failure. Причина: GitHub сообщает о незавершённом deployment для commit b4156172040256b496b015772e9bf6d6c222f16c и требует дождаться или отменить его. Не отменял чужой/старый deployment. Новая версия сайта пока не подтверждена.
- `projects-sync` workflow 51007852359 completed success; project-status.json health=ok, master revision соответствует опубликованному status fingerprint.

## §16А completion — 22.12.2026

- Все 139 production prompt blocks сцен 2–19 теперь имеют REFERENCE PRIORITY, CHARACTER APPEARANCE / IDENTITY LOCK и FRAME FILL; все 139 открывающих/закрывающих code fences проверены.
- SHA 135 неотправленных queue items пересчитаны через PostgreSQL SHA256 после последней правки; повторная проверка дала 0 mismatches. Четыре submitted item hashes не менялись.
- Общий замок очереди освобождён; project lock будет освобождён после финального read-back.
