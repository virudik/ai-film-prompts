# Архив готовых роликов — Яндекс Диск (новые копии на Google Drive не класть)

Статус: показ с Яндекс Диска действует; копирование на Google Drive выключено 26.11.2026. Проверено: 26.11.2026.

## Показ роликов с Яндекс Диска (все проекты, решение владельца 26.11.2026)

- Сайт играет готовые ролики с Яндекс Диска. Google Drive и поток Supabase `drive-video` остаются запасным вариантом.
- Формат одинаковый для всех проектов. Каждый проект хранит список в своём `topview-video-archive.json`: у «Серёгиуса» в корне, у остальных в `projects/<id>/`. В записи (ключ = номер задачи Topview или короткий id) лежат `scene_id` (или `scene`), `project`, `yandex_path`, `yandex_public_key`, `yandex_verified_at`, `size_bytes`, `md5`, `sha256`, а при наличии ещё `file_id` / `drive_url`.
- Публичный доступ открыт только к отдельным файлам, папки не открыты. Ключ даёт прочитать один файл, это не секрет. Токены и `rclone.conf` в репозиторий не попадают.
- Страница (`video-source.js`) при каждом открытии берёт у `cloud-api.yandex.net/v1/disk/public/resources/download` свежую ссылку (живёт около 4 ч) и ставит её в `<video>`. Если Яндекс не ответил или ролик не открылся, страница берёт Supabase/Drive.
- Яндекс отвечает 403, если в запросе виден чужой Referer. Поэтому в `videos.html` и `film.html` обязательна строка `<meta name="referrer" content="no-referrer">`, её проверяют `scripts/validate_site.py` и `tests/test_yandex_video_links.py`.
- Новые ролики сначала раскладываются по правилу «Когда раскладывать» ниже (Topview — на wake со свободным слотом; ролики Grok — сразу). Понедельничная проверка (`ops/HANDOFF-CLEANUP.md` п. 11) докачивает пропущенное, сверяет md5 и sha256 и затем выполняет `python3 scripts/yandex_video_links.py publish --project <id> --remote "ya-api:<папка>" --write`. Скрипт публикует только совпавший файл. Ролики других проектов добавляются командой `python3 scripts/yandex_video_links.py import <manifest.json> --write`, записи в манифесте: `project`, `scene`, `yandex_public_key`, `yandex_path`, `task_id`.
- 26.11.2026 опубликованы и проверены по md5+sha256+размеру все 123 ролика «Серёгиуса» из `Нейровидео/Серёгиус/. Topview/<дата>`. 82 найдены по номеру задачи в имени файла, 41 по точному размеру (имена `*_video_edit_*`).
- Карточка сцены открывает `videos.html` и для записи только с `yandex_public_key`. Ролики, которых нет в телеметрии Topview, подписаны «📼 Ролик N»; копия, привязанная к успешной задаче, — «💾 MP4».

## Хранение (t935u, тот же день)

Одна схема для Серёгиуса, Кот-детектива, Котмонавтов, Роскосмоса, пародий и любого нового `projects/<id>/`. Понедельничная сверка — `ops/HANDOFF-CLEANUP.md`, п. 11.

- **Яндекс Диск**, исходное качество, без пережатия; перед записью сверить md5 и `ffprobe`. Имя: `S28_Seedance-2.0_<номер задачи>.mp4`.
- Ролики Topview: `Нейровидео/<Проект>/. Topview/<YYYY-MM-DD>/`.
- Ролики, сделанные Grok: `Нейровидео/<Проект>/.Грок/<YYYY-MM-DD>/`.
- **Box** — основное место только для Серёгиуса и только через браузер. На Google Drive ролики не класть: `.github/workflows/topview-video-archive.yml` отключён, индекс `topview-video-archive.json` не удалять. MP4 в публичный GitHub не класть.
- **Сайт** `промты.рудик.рф` показывает видео сцен с Яндекс Диска. Ссылка — на отдельный файл (`https://disk.yandex.ru/i/<ключ>`), не на папку. Запись архива: `project`, `scene`, `yandex_public_key`, `yandex_path`, `md5`. Страница роликов одна для любого проекта. У страницы, которая играет ролик, обязателен `<meta name="referrer" content="no-referrer">`. Пока у старой записи есть только `file_id` Drive и нет яндексовского ключа, страница играет эту прежнюю копию.
- **Жёлтая плашка** на сайте — только реальный сбой, не обычная задержка публикации (PR 1036, `status-freshness.js`).

## Когда раскладывать (26.11.2026, t950u–t952u)

- **Ролики Topview** раскладывать только на реальном wake робота со свободным слотом и до запуска новой сцены: на Яндекс в `Нейровидео/<Проект>/. Topview/<YYYY-MM-DD>/`, на сайт промтов, для «Серёгиуса» ещё на Box (только через браузер). Если все слоты заняты, раскладку не делать. Отдельной периодической проверки нет: не тратить лимит, пока слоты заняты.
- Инструмент: `/workspace/video-autosync` (`autosync.py pending` / `feed` / `run.sh`; для Серёгиуса ещё `box_pending` / `box-done`).
- **Ролики, которые Grok делает своим генератором**, раскладывать сразу после изготовления, не дожидаясь wake: `Нейровидео/<Проект>/.Грок/<YYYY-MM-DD>/` на Яндексе в исходном качестве и запись на сайт промтов.
- Понедельничная чистка (`ops/HANDOFF-CLEANUP.md` п. 11) — сверка, докачка и проверка качества, не замена своевременной раскладки.

## Сцена 90 «Реклама 2000-х со звёздными войнами» — своя папка (t1101u, 05.12.2026; t1108u, 06.12.2026)

По решению владельца (t1108u) папки пародий, реклам и заставок кинокомпаний лежат внутри `Нейровидео/Серёгиус/`. «Пародии» (включая «Заставки кинокомпаний») уже перенесены: `Нейровидео/Серёгиус/Пародии/`.

- Ролики сцены 90 (Wan 3.0, Topview) раскладываются **не** в общий `. Topview` «Серёгиуса», а в отдельную папку рекламы, в исходном качестве, имя `S90_Wan-3.0_<номер задачи>.mp4`. Пока идёт заливка исправленных роликов Grok, эта папка ещё на верхнем уровне: `Нейровидео/Реклама 2000-х со Звёздными войнами/. Topview/<YYYY-MM-DD>/`. После переноса канонический путь — `Нейровидео/Серёгиус/Реклама 2000-х со Звёздными войнами/. Topview/<YYYY-MM-DD>/`. Ролики Grok той же сцены — в `.Грок/<YYYY-MM-DD>/` той же папки. Перенос этой папки отложен, пока не закончится заливка исправленных роликов Grok.
- Правило «Когда раскладывать» не меняется: Topview — на wake робота со свободным слотом; Grok — сразу.
- Сайт играет файл Яндекса по `yandex_public_key` (запись в `topview-video-archive.json`, `scene_id` 90, `part` = подсцена); ссылка на отдельный файл, не на папку. Публичные `yadi.sk/i/…` при переносе папки не меняются.
- Настройка раскладки: `/workspace/video-autosync/autosync.py` — `SCENE_FOLDER[("seregius", 90)]` и папка в списке `PROJECTS["seregius"]`. После переноса оба значения должны указывать на `Серёгиус/Реклама 2000-х со Звёздными войнами`. Запросы запуска: `references/scenes/scene-90/launch/S90?-WAN30-request.json`; очередь — `S90A-WAN30…S90S-WAN30`.

**Status 13.10.2026: был OPERATIONAL, с 26.11.2026 остановлен.** End-to-end uploads with Drive checksum read-back verified (Scene 30, 78,644,925 B, and Scene 27, 78,611,053 B; Scene 25 added later by the schedule). GitHub Actions runs 38381306579 and 38381835331. Output link / scene ID / task ID are recorded in `topview-video-archive.json`. No Topview generation launched.

Still open (issue #16): two versions of one scene not yet shown; Drive links on the site are live ("💾 Drive N" in the slow table, "💾 MP4 N" in scene cards). Since 20.10.2026 they open `videos.html` (all copies by scene, button «📼 Ролики по сценам»; old `video.html` links redirect). It plays through the Supabase edge function `drive-video` (source `ops/supabase/drive-video/index.ts`, verify_jwt off, serves only file ids listed in this archive, passes Range through), because drive.usercontent answers 403 to any browser request with `Sec-Fetch-Site: cross-site`. Supabase free-plan egress is limited, so heavy rewatching counts against it. Why the Drive viewer fails: the Drive viewer cannot play these files because each MP4 is a new revision of a text seed file and Drive never builds a video preview for it (all 34: `hasThumbnail=false`, no `videoMediaMetadata`; bytes and md5 are fine, anonymous range request returns 206 video/mp4). **Upload slots are finite:** the service account cannot own new MP4 bytes (403 `storageQuotaExceeded`), so each video is written into one pre-created owner-owned placeholder listed in `topview-archive-seeds.json` (100 pool slots registered 13.10 13:21 MSK; 41 successful tasks were pending when documented). At 10 or fewer free slots the workflow opens the issue labelled `topview-archive-pool` (and closes it when more than 10 are free again); at 0 the run fails with "No preauthorized owner-owned Drive upload slots remain". Replenish only through the owner's Drive (folder `AI Film Generated Videos/Available Upload Slots`) and register the new IDs in the seeds file; do not weaken IAM or add keys. Full description: `NEW-CHAT-HANDOFF.md`, block "АВТОАРХИВ ГОТОВЫХ MP4 В DRIVE".

GitHub Actions workflow: `.github/workflows/topview-video-archive.yml`; program: `scripts/topview_video_archive.py`; verified index: `topview-video-archive.json`.

- Automatically checks on schedule at minute 17 and 47; does not run Topview generations.
- Takes only existing proven Scene↔task mapping from `topview-task-map.json.processed_tasks` and only terminal `success` tasks. Recent successes first; default 2 videos/run. Retry failures next run.
- Reads Topview task details using `TOPVIEW_API_KEY` / `TOPVIEW_UID`, downloads its `result.originVideo.url` privately on the runner. Never stores expiring signed URL in Git or logs.
- Uses existing keyless GitHub→Google WIF account with permission to `AI Film Prompts Master`; creates backup subfolder **AI Film Prompts Master/AI Film Generated Videos/Scene-NN**. Each video saved as `<Topview task ID>.mp4`, preserving retries as separate files. Parent folder is a location convenience, NOT an editable canon. Do not let archive data replace master / story.
- Upload via Google Drive resumable protocol, then independently verify name, scene parent, task ID, file size and Google Drive MD5 checksum against downloaded bytes. Only then save metadata (Drive ID, hashes, private link) to `topview-video-archive.json`. No binary video files in public GitHub.
- Idempotence: manifest prevents repeat download; Drive folder + filename lookup prevents duplicate upload if a run ended after upload but before index commit.
- Archive performs no deletion, owner approval, slow release, rerun, Scene ID creation or other editorial writes. An archived video is not an approved scene. Owner retains access permissions; never share archive folder publicly.
- Run manually in GitHub Actions → “Archive successful Topview videos to Drive” → “Run workflow”, or allow schedule. If Google Drive service accounts are not permitted to **create** files in the currently shared My Drive folder (storage quota/403), do **not** weaken IAM or add keys: select a compatible storage destination or authenticated user route and verify a real MP4 archive first.

To verify end-to-end: find run with both "Copy and verify completed videos" and "Commit verified archive index only" successful, inspect one `topview-video-archive.json` entry, open it under the user's Drive account and confirm playable MP4. Topview remains telemetry; no signed media URL belongs in public JSON.

## Google service-account quota workaround — tested

Google rejects brand-new MP4 **owned by the service account** in user My Drive with `403 storageQuotaExceeded`. Do not retry the creation route repeatedly. Instead, the authorized Drive user created **100 tiny user-owned reserve seed files** inside `AI Film Generated Videos/Available Upload Slots` (folder ID `1goC9h_OwvPfSffaYRTKcFjT8c2pAg2jv`). Their exact IDs are allowlisted in `topview-archive-seeds.json`. One was consumed by the second successful upload, and one earlier Scene 30 owner-created placeholder is registered by task ID; thus **two MP4 backups are confirmed**, 99 remaining slots. Every completed task automatically claims a seed by moving/renaming it into the scene folder and overwriting **that owner-owned file** with the MP4. Only the matching, allowlisted seed can be overwritten. Recovery after interrupted claim uses task ID stored in Drive appProperties; a finished upload is certified only after checksum verification. Never overwrite an unrelated Drive file.

**Finite capacity:** new videos consume one reserved slot each. A low-water GitHub issue opens at 10 or fewer, closes after refill. To replenish: via the owner's authenticated Google Drive connector, copy a small existing user-owned non-canonical file into the same private pool with new unique `reserved-slot-NNN.seed` names; add exact returned IDs to `topview-archive-seeds.json.pool_slots`. There is no unrestricted, endless service-account create in personal Drive without user OAuth, so do not claim infinite capacity. Scheduled scanner continues every 30 minutes; default two videos/batch. The pool requires periodic refill; videos remain in private Drive, not public GitHub.

**Why not GitHub storage (owner question 13.10):** the repository is public, so repo files/Releases/Pages would expose the private film; GitHub caps files at 100 MB (videos are ~79 MB) and the repo would grow to several GB; Actions artifacts expire (max 90 days). Drive stays the default; changing storage needs an explicit owner decision.
