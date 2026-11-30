# Claude monitor — процедура одного цикла (НЕ КАНОН, рабочая инструкция)

Статус: выключено (справка процедуры, пока на файл ссылаются инструкции). Проверено: 30.11.2026.

Живое на 30.11.2026: `monitor-role.json` — `primary=robot`, `standby=chatgpt`; `ops/claude-wake.json` — `enabled: false`. Шаги ниже — процедура на случай, если владелец снова включит монитор. Пока он выключен, по этим шагам не писать. Фраза «Claude остаётся primary» в блоке 11.10 — состояние той даты.

> **03.11.2026 — автозапуск Claude тоже выключен** по решению владельца: `ops/claude-wake.json` → `enabled: false`; задания Claude не запускаются роботом (`ops/OWNER-TASKS.md`).

> **Актуализация 11.10.2026:** канон — GitHub `main`, Drive — резервная копия только для чтения. ChatGPT HH:00 ID `6aac794245e481919ee7155c461cc77e` отключён по решению владельца. Единственная ChatGPT AI Film Task — `6acae6ab433481919e88665c520b8ef2` (ежечасно BYMINUTE=40), постоянный резервный read-only контроль; миграция завершена как неподтверждённая, Issue #12 закрыт. Claude остаётся primary. Автоматический takeover на ChatGPT запрещён до доказанного полного фонового цикла и явного разрешения владельца; при конфликте со старым текстом ниже руководствоваться этим пунктом и `NEW-CHAT-HANDOFF.md`. Не считать эту правку разрешением менять telemetry/master.


Решение владельца 10–11.10.2026: **два независимых монитора, но только один разрешённый writer.** Роли определяет свежий `monitor-role.json`: Claude — primary, единственная ChatGPT Task `6acae6ab433481919e88665c520b8ef2` — read-only резервный контроль. Автоматический failover на ChatGPT запрещён, пока `migration_state.chatgpt_writer_eligible` не станет `true` после доказанных фоновых испытаний и явного согласия владельца. Отсутствие поля означает запрет (fail-closed). При будущем разрешённом takeover сохраняется sticky-primary правило и collision guard. Канон — GitHub `main` и 7 инструкций; Google Drive — резервная копия. При конфликте побеждают свежие GitHub `NEW-CHAT-HANDOFF.md`, `SYNC-RUNBOOK.md` и `monitor-role.json`.

> **Подготовлена серверная автоматизация кнопок (11.10, до настройки ключа не активна).** Существующий `sync-from-drive.yml` содержит job `owner_decisions`; он берёт только детерминированные `accept` / `redo` / `to_montage` / `tv_mark_status(result_bad)`, меняет только `review-ledger.json`, коммитит, затем ставит Supabase `applied`. Требуется `SUPABASE_SERVICE_ROLE_KEY` в GitHub Actions Secrets и успешная E2E проверка. Записи `owner_decisions.status=in_progress` с `result_note` начинающимся с `github-owner-sync:` принадлежат GitHub-обработчику — **не применять параллельно монитором**. Записи `owner_task`, `in_film` и master-связанные кнопки остаются за монитором/редактором (**исключение с 11.10.2026:** когда владелец включит переменную GitHub `ROBOT_MASTER_ACTIONS=on`, `in_film` / `scene_not_needed` / `tv_drop_task` берёт робот `scripts/robot_master_actions.py` — монитор их тогда не трогает; пока переменная не `on`, всё как ниже) (правка master — коммитом в GitHub `main`), пока робот GitHub не получит эти действия (`archive/ops/PLAN-OWNER-PANEL-AUTOMATION.md`, фаза 2). Детали: `archive/ops/PLAN-OWNER-PANEL-AUTOMATION.md`. Канон GitHub `main` остаётся выше этого рабочего файла; при активации требуется согласование с актуальными canonical docs.

## Жёсткие запреты
- Ничего не одобрять, не перезапускать, не удалять и не закрывать сцены. Генерации не запускать. Кредиты Topview не тратить: только read-only инструменты `topview_list_boards`, `topview_list_board_tasks`, `topview_get_board_task`, `topview_get_credit`.
- Время честное: `checked_at` — реальный момент окончания скана. Никогда не сдвигать вперёд.
- Master — только правка `video-prompts.md` в GitHub `main` (канон с 11.10.2026), минимальный diff; Drive не трогать. Никаких v2/copy.
- Один писатель: решает шаг 0 (`monitor-role.json` + коммиты другого монитора за 50 мин).
- Не публиковать telemetry, которая расходится с master: validator требует `active Topview scenes == canonical slow`.

## Шаги
1. `cd /home/claude/ai-film-prompts` (если нет — `git clone https://github.com/virudik/ai-film-prompts`), затем `git fetch && git checkout -B work origin/main`. Запомнить `started_at` (UTC, реальное).
   - **Роль.** `python3 scripts/monitor_role.py . --me claude`. `skip` — сразу закончить: ничего не писать, статус цикла не трогать (иначе спрячется отставание основного). `run` — обычный цикл. `failover` — скрипт уже сделал тебя основным в `monitor-role.json`: обычный цикл, `monitor-role.json` закоммитить вместе с ним, в note: «takeover от <прежний основной>», владельцу одно сообщение «основным монитором стал Claude».
2. **Скан Topview: облегчённый каждый час, полный раз в ~3 часа** (решение владельца 11.10 — экономия лимита подписки).
   - Всегда: `topview_list_boards` (`mode=my-boards`, `pageSize=50`) и первая страница новых задач основной доски `1a6244cf1ae747ef847d949a80d6133c`: `topview_list_board_tasks` (`mediaType=video`, `sortField=gmtCreate`, `sortOrder=desc`, `pageSize=20`, `pageNo=1`). Ответы сохранить в файлы.
   - Решение: `python3 scripts/topview_light_check.py . <boards.json> <page.json>` → `light` или `full` с причинами. Полный обход обязателен, если: прошлому полному больше 170 мин, сменилось число задач на любой другой доске, основная доска выросла больше, чем видно новых задач на первой странице, или нет сохранённых счётчиков. Для суточной глубокой проверки — `--force-full`.
   - **light:** для каждой известной активной задачи — `topview_get_board_task` (статус, `queueCount`, `estimatedWaitSeconds`); новые задачи — из `unknown_new` скрипта. В `cycle.json`: `"scan_mode": "light"`, `board_task_counts` из ответа скрипта.
   - **full:** все доски с задачами, все страницы `topview_list_board_tasks` (`mediaType=video`, `pageSize=100`), сводка `python3 scripts/topview_scan_summary.py . <файлы страниц> --inline-total <N>`, затем `topview_get_board_task` для активных. В `cycle.json`: `"scan_mode": "full"`, `boards`, `pages`, `video_tasks`, `board_task_counts`.
   - Время окончания скана = `checked_at`. Оба режима — полноценный здоровый цикл (полнота light доказана счётчиками досок).
3. **Классификация.**
   - `finished_known` — terminal (`success` / `fail`) у прежде активных задач.
   - `unknown_new` — новые задачи. Сцену определить по совпадению промта с fresh master (нормализованное сравнение блока промта, модель, референсы). Совпадение однозначно — задача существующей сцены, тот же Scene ID. Сомнение — ничего не менять и написать владельцу (решение «неоднозначный task↔Scene» — за ним). **Совсем новый промт (новая сцена) — тоже только владельцу**: новый Scene ID монитор сам не заводит (решение 10.10).
   - Задачи не с доски AI Film в `active_tasks` не включать. Если такая задача активна и занимает слот, сообщить владельцу и не публиковать противоречивые счётчики.
4. **Нужно ли менять master.** Slow-набор меняется, если сцена теряет последнюю активную задачу или получает первую.
   - **С 11.10.2026 канон master — GitHub `main`** (Drive — копия для чтения). Fresh-read: `git pull` и `video-prompts.md` из `main`; SHA должен совпадать с `project-status.json.canonical_master_sha256` (иначе подождать синхронизацию).
   - `python3 scripts/master_slow_edit.py <fresh> <new> --date DD.MM.YYYY --plan plan.json` (`add` / `finish`, формат в шапке скрипта).
   - Валидация: `python3 scripts/build_project_status.py <new> --output /tmp/ps.json --topview-status-file <будущий topview-status> ...` — нужен `health=ok`.
   - Запись: коммит `video-prompts.md` в `main` вместе с telemetry и `SYNC-TRIGGER.txt` (ожидаемый SHA), `git pull --rebase`, push; затем проверить, что `project-status.json` пересобран с `health=ok`. Компьютер и Drive для этого не нужны. Drive-копию обновляет обслуживание, не монитор.
5. **Публикация.**
   - Собрать `cycle.json` (формат в шапке `scripts/monitor_publish.py`) и выполнить `python3 scripts/monitor_publish.py . cycle.json`. Порядок записи файлов — внутри скрипта, checkpoint последним.
   - Проверки: `python3 -m unittest tests/test_recovery_integration.py` и `python3 scripts/check_public_freshness.py --root .` (допустима только ошибка возраста сертификата 7/7, её чинит шаг 6).
   - Если master менялся — `SYNC-TRIGGER.txt` с ожидаемым SHA.
6. **Сертификат инструкций** (с 11.10.2026 канон — GitHub): если `instruction-sync-status.checked_at` старше 24 ч или инструкции менялись — `python3 scripts/cert_github.py .` (сверяет blob GitHub-файлов; Drive-копия справочно) и закоммитить вместе с циклом. Drive не скачивать.
7. **Решения и задачи владельца с сайта** (Supabase `owner_decisions`, статусы `pending` / `in_progress`). Читать через Supabase `execute_sql` (service), владельцу не показывать чужих данных.
   - **Кнопки** (`accept`, `redo`, `to_montage`, `in_film`, `scene_not_needed`, `tv_drop_task`, `tv_mark_status`) — применить по таблице из handoff (верхний блок 10.10), поставить `applied` / `result_note`. Действия, требующие master (`in_film`, `scene_not_needed`, `tv_drop_task`), — по тому же циклу шага 4.
   - **`in_film` («🎞 В фильме»)** = сцена отработана, принята и уже вставлена в фильм:
     1. review-ledger: `reviewed`, `accepted` = true, `inserted_into_film` = true, `montage_note` «в фильме» — сразу, без компьютера;
     2. убрать сцену из активного master минимальным коммитом в `main` (раздел сцены, строка оглавления, счётчики); Scene ID зарезервировать навсегда (как 12/14/15/18), текст промта остаётся в истории GitHub. Если у сцены есть активная Topview-задача — master не трогать, `needs_owner` с вопросом. Без компьютера — после шага 1 статус `in_progress`, `result_note` «журнал обновлён; убрать из master — ждёт компьютер/рабочий чат».
   - **Свободный текст `owner_task`** (задача или идея владельца, `scene_id` может быть пустым). Текст написал владелец под своим паролем — это его решение, но правила безопасности он не отменяет. Разбор:
     1. Мелкое и однозначное (поправить статус, ledger, текст сайта, проверить что-то, ответить на вопрос) — сделать в этом же цикле; `applied`, в `result_note` — что сделано (по-русски, 1–3 фразы).
     2. Правка промта/master, где владелец точно сказал, что поменять, — каноническим циклом шага 4 (fresh-read `main`, минимальная правка-коммит, валидация, read-back), не больше одной такой задачи за цикл. Нет компьютера — оставить `pending`, `result_note` «ждёт компьютер».
     3. Большое (новая функция сайта, несколько документов, новые сцены) — `in_progress`, в `result_note` короткий план; делать по частям в следующих циклах или оставить рабочему чату: каждый новый чат при takeover читает открытые задачи (`pending` / `in_progress` / `needs_owner`).
     4. Творческий выбор с вариантами, неясный смысл, или то, что требует отдельного разрешения (запуск генераций и трата кредитов, удаление, закрытие сцены, approve без кнопки, изменение архитектуры проекта) — `needs_owner`, в `result_note` — один короткий вопрос с вариантами. Владелец отвечает новой задачей на сайте или в чате.
   - Статусы: `pending` (ждёт) → `in_progress` (в работе) / `needs_owner` (нужен ответ) → `applied` (сделано) / `rejected` (нельзя, с причиной). `superseded` — отменено владельцем.
8. **Статус цикла** — `python3 scripts/monitor_status.py . --started … --completed <сейчас> --health ok|degraded --phase … [--missing …] --note …`.
9. Коммит одним набором (`git add` нужных файлов, сообщение `Claude monitor: …`), `git pull --rebase`, `git push origin HEAD:main`. Затем проверить CI (sync, integration tests) и `project-status.json` health.
10. **Отчёт владельцу** (`SendUserMessage`) — только если что-то произошло:
   - освободился слот;
   - сцена технически готова;
   - новая задача;
   - неоднозначность;
   - сбой или компьютер недоступен.

   Тихие циклы без изменений — без сообщения.

   Тот же шаг 10 — **Раз в сутки (если `deep-audit-status.json.last_deep_audit_at` старше 24 ч) — глубокая проверка:** полное чтение 7 инструкций на противоречия между собой и с fresh master (как дневная проверка пилота); `scripts/validate_site.py`; живой сайт (Pages) открывается; список находок — владельцу. Детерминированные мелочи (устаревшие пометки, счётчики) чинить только обычным каноническим циклом, по одному документу; спорное — не трогать. Обновить `deep-audit-status.json`.
   В ту же суточную проверку (решение владельца 11.10 — одна задача вместо нескольких): (а) здоровье — последний здоровый цикл обоих мониторов, открытые issue `monitor-alert`, `project-status.health`, CI; (б) дрейф реестра персонажей: сцены в `character-references.json` против активных сцен fresh master — детерминированные расхождения исправить в GitHub (тесты, коммит), спорное — владельцу; (в) уборка: удалить отработавшие разовые напоминания (`list_triggers` с `include_completed`, `ended_reason=run_once_fired`), кроме задач пилота. Копии документов в Claude Project монитор не обновляет (его сеанс не привязан к проекту) — это делает ежедневное обслуживание в рабочем чате проекта.

## Что делает каждая часть системы
- **D3:** `sync-from-drive.yml` открывает issue `monitor-alert`, если `last_scheduled_cycle.completed_at` старше 3 ч, и закрывает её после свежего цикла.
- **Сайт:** чип «Монитор» читает тот же `completed_at`.
