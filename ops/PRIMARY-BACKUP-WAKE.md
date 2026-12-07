# Пробуждение слотов и предупреждения сайта

Статус: действует. Проверено: 07.12.2026.

Это единственное место для порядка пробуждения и для предупреждений сайта. Остальные инструкции только ссылаются сюда и схему заново не описывают.

**Запуск.** Пока в `ops/relay-wake.json` стоит `wake_roles` от 19.11.2026 (`primary_actor=grok`, `backup_actor=dot`), первым будят Grok, Dot — резерв. Без этого блока схема по умолчанию — Dot основной, Grok резерв. Пороги те же: около 20 минут нет ACK или около 30 минут нет прогресса. На практике это 20–40 минут: проверка идёт на реальных прогонах робота, а не по обещанной минуте. Решение владельца 16.11 (t626u) — пара по умолчанию, если блока `wake_roles` нет: Dot запускает, Grok страхует; лимиты Grok беречь для генерации видео. Часовые страховки HH:55 и :00 пока остаются. После выбора резерва эпизод остаётся на Grok с проверкой раз в 60 минут, поэтому часовые страховки пока единственный третий уровень и их не отключать. Действующая непротухшая lease подавляет чужие пробуждения. Только бесплатный Unlimited за 0 кредитов. Повторы — `ops/TOPVIEW-RETRY.md`. Отдельное правило при исчерпании лимита Work — `ops/CONTINUE-PROTOCOL.md`: обычный ChatGPT сначала пытается запускать сам; если не может — запускает Grok Bot (резерв). Кого будят первым, задаёт `wake_roles`; без блока — Dot основной, Grok резерв.

**Отметка, что резерв проснулся (решение владельца Виталик, 16.11.2026, t639u).** Когда Grok получает резервный wake (issue-assigned `TOPVIEW_SLOT_WAKE_V2`), но видит свежий прогресс Dot или чужую действующую lease/claim, он ничего не запускает: без claim, intent, Create и ACK. Свежий прогресс основного исполнителя — последняя достоверно датированная квитанция в `reports/topview-event-wake.json` именно для текущего `event_id` и исполнителя: `outcome=started|acknowledged|in_progress`, без terminal `execution.state` и без `execution.completed_at`, моложе 30 минут. Конечные `blocked`, `blocked_*`, `no_update`, `submitted`, `submission_unknown`, `finished/completed` и обычный технический коммит не означают активность, даже если записаны только что; `retryable=true` не heartbeat. При последнем terminal blocked + retryable после освобождения lease резерв сверяет очередь/claim/intent и принимает работу, а не пишет «Dot активен». Чужую живую lease или неразрешённый claim не перехватывать; unknown означает только reconcile, не повторный Create. В самом issue обязателен один короткий комментарий-отметка: «Grok проснулся ЧЧ:ММ МСК (резервный wake, event <event_id>). Dot активен: <коммит/время>. Резерв не нужен, ничего не запускал.» Если причина — чужая действующая lease/claim, в слоте «Dot активен» называется её держатель и срок; коммит не выдумывается. Это не ACK и не захват запуска: в `reports/topview-event-wake.json` ничего не пишется. Один комментарий на issue, без дубля при повторном событии. Если Grok перехватывает, кроме ACK он пишет в issue: «Grok перехватил резервом в ЧЧ:ММ МСК». Цель — при проверке страховки видно, что Grok проснулся и принял сигнал, даже если не вмешался. Повод: issue 737 (16.11.2026, 18:40 МСК) — Grok проснулся, увидел коммит Dot `3201da3f` от 18:22 МСК и промолчал, из-за чего пробуждение выглядело как разрыв.

**Предупреждения сайта: проект изменения, не включать до отдельной приёмки.**

Предохранитель: `site_alert_routing.enabled=false` (отсутствие поля тоже false). Пока он выключен, старый прямой маршрут Grok по `site_alert_address` и schema-1 dedup остаются действующими; merge сам по себе не переключает адресата. Адрес Dot отдельно в `site_alert_routing.primary_address`. Включение требует отдельного изменения флага после приёмки.

Диагностическая обработка и тестовая доставка проверены 18.11.2026, новый маршрут по-прежнему выключен и в работе не подтверждён. `scripts/site_alert_handler.py` и canary `SITE_ALERT_V2_TEST` прогнаны при `site_alert_routing.enabled=false`. Dot: диагностический прогон доставленного события `evt_2de1eaf37d3ea1aba07e49d5bbec525e` (сообщение `248854986484445184`, workflow 44353666056), `outcome=test_received`, `terminal=true`, `writes=none`, `read_only=true`; это приёмка обработчика на доставленном событии, не автономный production-webhook. Grok: workflow [44364451274](https://github.com/virudik/ai-film-prompts/actions/runs/44364451274), сообщение робота `248869574308257792`, ответ `test_received` и подтверждение пустого test-allowlist в сообщении `248875199016677376` (peer-reported readback, не независимый осмотр сохранённого промпта). Подробности — `ops/SITE-ALERT-ACCEPTANCE.md`. Флаг остаётся false, прежний прямой маршрут Grok для сайта действует. `wake_roles` для видео установлен 19.11.2026: Grok основной, Dot резерв — раздел «Смена исполнителей» ниже. Нет настоящего incident ACK и нет проверенной доставки резерва через 120 минут. Включение — только отдельное решение владельца.

`scripts/site_alerts.py` вызывается существующими `canon-health.yml` и `topview-robot.yml`, без нового расписания. Новый набор warn/fail/error и предупреждений плашки получает Dot (`site_alert_routing.primary_address`, текущий адрес Dot из конфигурации). Grok получает резервный сигнал по тому же incident: через 120 минут для всех fail/error/warn и неоднозначных предупреждений, если нет более свежего настоящего ACK/прогресса Dot. Значения заданы в `site_alert_routing`, не связаны с порогами видеозапуска 20/30. Порог проверяется на реальных прогонах робота, не является обещанием доставки по минутам. Ошибка Pages считается критической, только если исходная проверка явно классифицировала её как fail/error; отсутствие такого источника не подменять догадкой.

`ops/site-alert-state.json` версии 2 содержит signature, уникальный incident_id, время первого обнаружения, транспортные результаты primary/backup. Пока хотя бы одна проблема сохраняется, incident_id, настоящий прогресс и отметка отправленного backup сохраняются при изменении соседних предупреждений. Покрытие резервом хранится отдельно для каждого появления проблемы (код, критичность, порядковый номер появления). Таймер считается отдельно для каждого ещё не покрытого появления проблемы по его критичности; новая проблема после прежнего backup получает собственный таймер. Повышение критичности той же непрерывной проблемы не скрывает уже прошедшее время; действующий порог для всех проблем сайта — 120 минут. Просроченный backup приоритетнее очередного обновления primary, поэтому меняющиеся соседние warn не удерживают резерв бесконечно. Полный сброс проблемы закрывает эпизод; повтор после исправления получает новый sequence. Legacy Grok-квитанция не считается отправкой новому primary. Ошибка доставки не считается ACK и не сбрасывает таймер. Один резервный сигнал не доказывает пробуждение или исправление. Два workflow используют общую concurrency-группу site-alert-routing и `scripts/site_alert_publish.sh`: сначала prepare/CAS/push/readback текущего incident и pending_delivery, только затем Relay; после отправки — отдельная запись результата. При конфликте push перечитывают main и пересчитывают решение, не переносят старую квитанцию через rebase. Ошибка fetch/reset/commit или четыре отклонённых push завершаются ошибкой; отправки по неопубликованному incident нет. Legacy-путь сохраняет прежнего адресата, текст и ключ дедупликации, но также использует общий безопасный publish-loop. Стабильный payload даёт транспортную идемпотентность при повторе; это не атомарная транзакция между Relay и Git. Ошибка отправки повторяется не чаще раза в 10 минут, чтобы коммит ошибки не образовывал цикл самопробуждения.

Обработчик пишет настоящий ACK и затем прогресс под собственной lease/CAS/readback в отдельный `reports/site-alert-receipts.json`, не в видеоквитанции. Пример структуры (значения только фактические): `{"schema_version":1,"events":[{"incident_id":"точный SITE_ALERT_V2 ID","actor":"dot","state":"acknowledged","updated_at":"фактическое UTC с часовым поясом","evidence":"что действительно проверено"}]}`. Прогресс: `state=in_progress`; завершение: `state=resolved` или `blocked`. Таймер продлевают только acknowledged/in_progress, точный текущий incident_id, actor текущего primary, непустое evidence и дата между началом эпизода и текущим временем. Старый commit, чужой incident, будущая дата или resolved при всё ещё существующей проблеме не доказывают активной работы. Чужую lease не перехватывать; при блокировке не писать ложный ACK.

Grok при резервном сигнале проверяет свежие данные и сообщает владельцу результат. Прямая команда владельца по-прежнему может назначить Grok немедленно. Этот путь не запускает видео, не меняет очередь и не даёт права Create. Info-заметки не включаются. Код и тесты не заменяют живую приёмку «Dot получил → записал ACK → резерв получил → подтвердил»: до её фактического прохождения end-to-end не считается доказанным.

## Dispatch mechanism (video wake) · 15.11.2026

Owner requested one initial AI wake, not two competing full scans. This change routes notifications only; it never grants ownership or permission to Create.

## Activation status

Enabled after read-only transport/ACK acceptance on 15.11.2026; evidence: `reports/primary-backup-acceptance.json`. Primary test714 produced a genuine webhook-triggered, delegated started ACK in 888c8352 and completed ACK in a83c2578. Relay-to-started delay was 7m19s, so thresholds are 20/30 minutes. Grok backup runtime evidence is its explicit correlated self-report about issue713, not an independently inspected Grok execution log. Existing HH:55/HH:00 insurance is unchanged and can still consume model quota.

## Enabled behavior

The names in this 15.11 section are the default pair. Since 19.11.2026 `wake_roles` applies the same routes to the configured actors: primary is Grok, backup is Dot. Thresholds do not change.

- New demand episode (active global task set) first wakes only the current primary (`wake_roles`; on 07.12.2026 that is Grok). Dot is reached through the ChatGPT Relay inbox and Grok through GitHub issue assignment, whether that actor is primary or backup. The other actor is not woken in the same step.
- A subsequent fresh complete robot scan checks the exact event receipt. Missing ACK after 20 minutes allows a backup wake. Only a dated active started/acknowledged/in_progress receipt without terminal state/completed_at suppresses another AI wake until 30 minutes without progress. A dated terminal blocked/blocked_* receipt with retryable=true routes to backup on the next eligible robot scan after lease checks; it does not restart a grace period. Other terminal receipts do not renew active progress; absent active progress the original 20-minute attempt timer applies. Checks occur on actual robot runs, not exact promised deadlines.
- Any held unexpired/malformed global lease suppresses competing wakes. An expired lease does not clear claim/intent or authorize Create.
- Backup wake uses the backup actor's own route (Grok: GitHub issue assignment; Dot: Relay), without a second message to the primary. Further backup checks are paced at 60 minutes while demand remains.
- Both workers obey the shared CAS/lease/claim/intent/verify protocol. Any claimed/submitting/unknown item first requires reconciliation; the wake's text explicitly prohibits retrying an unknown Create. The robot never edits queues or launches videos.
- Route decision is saved in `automation-monitor-status.json.notification_state.robot_dispatch` and CAS pushed/read back **before** external notification. `attempted_at` proves an attempt, not delivery or work. A failed CAS causes no wake.

## ACK contract

The genuine worker writes its exact business `event_id` in `reports/topview-event-wake.json.events[]`, under own lease/CAS/readback. Before long work: `outcome=started`, `retryable=true`, `execution.state=started`, `execution.stage=intake`, actual `execution.updated_at`. Update stage/time as real work advances. A test may use an explicitly read-only test event and must never create video/claim. Do not manufacture a worker receipt from an interactive coordinator. Runtime run ID is null if unavailable, never invented. A stand-down under «Отметка, что резерв проснулся» is not this ACK and writes nothing in that file. A real backup takeover still writes this ACK and adds the issue line «Grok перехватил резервом в ЧЧ:ММ МСК».

## Acceptance and rollback

Before enable: verify primary bot delivery into the current dot and its genuine early ACK; test primary-no-assignment, no-ACK backup, fresh ACK suppression, held lease suppression, backup-no-primary-DM and rejected-CAS-no-send without Topview. Confirm Grok still receives the unchanged issue-assigned backup. Record evidence, then flip only `dispatch.enabled=true` under own canon lease/CAS. Rollback is `false`: restores legacy simultaneous issue-assigned + primary DM, preserving the backup and queue safeguards.

Do not disable the hourly insurance until primary and backup runtime behavior is proven. No paid generation is part of acceptance.

## Verification limits

Read-only stage/time fixtures prove parser compatibility and progress suppression, not future worker reliability. Actual launch latency and long production heartbeat remain operational observations. Legacy hourly insurance is retained; it may still consume model quota. After backup selection an unchanged episode stays backup-only with 60-minute checks. Final receipts do not restart the 30-minute active-progress grace. A backup wake alone is not permission to take a live lease/claim or repeat an unknown submission. Unknown submissions remain reconcile-only.


## Смена исполнителей · проект PR 747 (17.11.2026)

Общий необязательный блок `wake_roles` в `ops/relay-wake.json` задаёт роли для
видеопробуждений и включённого SITE_ALERT_V2:
`{"primary_actor":"dot","backup_actor":"grok"}` либо обратная пара.
Отсутствие блока сохраняет прежний Dot → Grok. Неполный, одинаковый или неизвестный
actor блокирует отправки, а не угадывает адресата. Само наличие кода не меняет
роли. **19.11.2026 установлен `{"primary_actor":"grok","backup_actor":"dot"}`** по решению владельца t718u (02:53 МСК, «бери все его обязанности по слотам на себя»), подтверждено t719u (03:41 МСК). SITE_ALERT_V2 по-прежнему выключен.

Адреса привязаны к исполнителям, а не к должностям: существующий
`site_alert_routing.primary_address` всегда адрес Dot, `backup_address` — Grok.
При смене ролей эти адреса не переставлять. Исторический `mode=dot_then_grok`
поддерживается как совместимый псевдоним `primary_then_backup`.
Для видео Dot получает Relay, Grok — существующее назначение GitHub issue,
независимо от того, основной он или резервный. Для сайта оба получают Relay.

При смене пары сайт начинает новый incident, видеодиспетчер сбрасывает только
состояние выбора адресата и первым будит нового primary. Живая lease остаётся
старше переключателя: роли не отнимают действующую работу, claim или intent.
Ни переключение, ни wake не разрешают Create. Сайт ждёт 120 минут, видео —
20 минут без ACK / 30 без прогресса, часовые страховки сохранены.

Для явного `wake_roles` квитанция видеозапуска содержит `actor: dot|grok`;
старые точно известные runner-имена мигрируются в actor (`scripts/wake_roles.py`).
Безымянная или чужая квитанция не подавляет резерв. SITE_ALERT_V2 принимает
прогресс только текущего primary и точного incident. Получатели должны проверять
свежий конфиг и выполнять свою роль, а не считать Dot навсегда основным.

Перед установкой блока или его сменой: отдельное согласие владельца,
проверка обоих получателей (сайт и видео), отсутствие чужой активной lease,
атомарная правка одной пары/CAS/readback, проверка адресата и настоящего ACK.
До этой приёмки обратное направление подтверждено только локальными тестами.
Откат — удалить `wake_roles` (прежняя пара), для сайта отдельно выключить V2.
Legacy site-alert-путь до включения V2 остаётся напрямую Grok независимо от пары.
