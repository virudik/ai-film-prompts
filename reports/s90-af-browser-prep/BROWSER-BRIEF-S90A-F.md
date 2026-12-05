# Бриф браузерному агенту: запуск Topview S90A–S90F

Самодостаточный пакет на шесть подсцен. Запускать **по одной**, в порядке A→B→C→D→E→F. **Ничего кроме этих шести не создавать.** Танцы S28-A10/A11, музыку S49A/B, S62 и S89* не трогать.

Подготовка уже сделана в `virudik/ai-film-prompts` (очередь: сцена 90 стоит впереди S28-A10/A11, пакет `ops/pending-topview-launch.json`, reservation `FILM-20261205-S90A-F`). Этот агент только заполняет форму и нажимает Create. Claim/intent в ledger **не записаны заранее**: по `ops/LAUNCHER-ENTRY.md` один Create должен быть в том же непрерывном исполнении, что и проверка формы.

## Куда заходить

- Сайт: https://www.topview.ai/
- Доска: **My First Board**
- Точный URL формы: https://www.topview.ai/board/1a6244cf1ae747ef847d949a80d6133c?tool-type=video-edit&model-id=qwen-wan3.0-video
- `board_id`: `1a6244cf1ae747ef847d949a80d6133c`
- Аккаунт: тот же, где лежат генерации AI Film / Виталик Рудик. Не переключать workspace.

## Общие настройки на каждую подсцену (одинаковые)

- Инструмент: Video Edit / reference-to-video, режим **omni reference** (несколько изображений).
- Модель: **Wan 3.0** (`qwen-wan3.0-video`).
- Длительность: **30 с**.
- Разрешение: **720p**.
- Соотношение сторон: **16:9**.
- Количество: **1** ролик.
- Native audio / sound: **ON**.
- Биллинг: только **Unlimited**, видимая цена **0 кредитов**. Платный MCP / списание кредитов запрещены.
- `automatic_retry`: нет. Create нажимается **ровно один раз** на подсцену. Если форма не приняла, ошибка, кредиты не ноль — **остановиться**, не повторять Create, перейти к отчёту.

## Стоп-условия (не нажимать Create)

- На форме цена не 0, Unlimited не включён, или система предлагает списать кредиты.
- Модель не Wan 3.0, длительность не 30 с, разрешение не 720p, соотношение не 16:9, quantity не 1, звук выключен.
- Не все референсы загрузились, порядок слотов сбился, или попал чужой файл.
- Промт вставился не целиком (сверить длину и начало/конец с файлом промта).
- На доске уже видна задача с тем же промтом/именем этой подсцены — не дублировать, зафиксировать существующий task id.
- Слотов меньше, чем оставшихся подсцен в этом пакете: сделать только столько, сколько свободных слотов, не вытесняя чужие задачи.

## Как делать каждую подсцену

1. Открыть URL доски выше (или New / Video на My First Board) и выставить настройки из общего списка.
2. Загрузить изображения **строго в порядке @Image1, @Image2, …** с путей ниже (абсолютные пути на коробке). Не переименовывать слоты.
3. Вставить промт **целиком, без правок**, из указанного `.txt` (тот же текст, что в `references/scenes/scene-90/launch/S90X-WAN30-request.json` и в блоке ниже).
4. Ещё раз проверить: Wan 3.0, 30 с, 720p, 16:9, 1 шт., звук вкл., цена 0, Unlimited.
5. Если всё сходится — **один** клик Create. Дождаться, что задача появилась (status init/queue) и скопировать task id или URL.
6. Скриншот формы **после** Create (видны модель, 30 с, 720p, 16:9, Unlimited/0, слоты референсов, task id/URL если уже показан).
7. Только после этого переходить к следующей букве. Не запускать 90G–90S в этом заходе.

## Файлы референсов (коробка и репозиторий)

Корень репозитория на коробке: `/workspace/ai-film-prompts/`.

### S90A-WAN30 — 90A · Tide: «Вы всё ещё кипятите?» — Вейдер идёт к вам

- Промт (готовый текст): `/workspace/ai-film-prompts/reports/s90-af-browser-prep/prompts/S90A-WAN30.txt`
- Канонический SHA-256 промта: `c8c1abf8cf5d1dfc19d182c206b23f2f381308d639735a49cb77c3deb6983122` (6279 символов).
- Запрос: `references/scenes/scene-90/launch/S90A-WAN30-request.json`
- Референсы, в этом порядке:

  - **@Image1**: `/workspace/ai-film-prompts/references/scenes/scene-67/S67-Masha-R-tatooine-sheet.png`
    (в репо: `references/scenes/scene-67/S67-Masha-R-tatooine-sheet.png`, 137460 байт, sha256 `fe06ccb38f1d57bbccc5a654d2f6741e769c4d832c8cd642068958c325003a7d`)
  - **@Image2**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-vader.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-vader.png`, 171684 байт, sha256 `258e1fca136d37ae0a18d92b7ffc479e363b8ccea5ebdb978a190f79b9caa158`)
  - **@Image3**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-trooper.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-trooper.png`, 210349 байт, sha256 `f75acb6ae13d476baf782c6cb0be4eb9ea8d49ec977453d322dd4e4afc028f93`)
  - **@Image4**: `/workspace/ai-film-prompts/references/scenes/scene-90/S90A-tide-vader.png`
    (в репо: `references/scenes/scene-90/S90A-tide-vader.png`, 237876 байт, sha256 `b62d3a4e3b2b84d8583797f68604b68c2806e65c2ae36e2f586c1516478d394a`)

### S90B-WAN30 — 90B · Fairy: Вилларибо и Виллабаджо — джавы гуляют, у Джаббы всё ещё моют

- Промт (готовый текст): `/workspace/ai-film-prompts/reports/s90-af-browser-prep/prompts/S90B-WAN30.txt`
- Канонический SHA-256 промта: `85a613cedb21a06489354b80d41447a8e5939aa071042442d814ef84bd62833b` (5727 символов).
- Запрос: `references/scenes/scene-90/launch/S90B-WAN30-request.json`
- Референсы, в этом порядке:

  - **@Image1**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-jawa.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-jawa.png`, 235264 байт, sha256 `ec1e80934359963c4d816b59af34c3f1e280607606ea6a24db13a576a85e2fd7`)
  - **@Image2**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-jabba.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-jabba.png`, 217813 байт, sha256 `7174bd307dabca5c4642106c2811e3d380180db151c50e73c26c80c2824a95fc`)
  - **@Image3**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-gamorrean.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-gamorrean.png`, 199509 байт, sha256 `419cc7dc66237b8f427e9f6ac4220793aa1f1d41747129796046756a54eb9c34`)
  - **@Image4**: `/workspace/ai-film-prompts/references/scenes/scene-90/S90B-fairy-jabba.png`
    (в репо: `references/scenes/scene-90/S90B-fairy-jabba.png`, 220180 байт, sha256 `c64d245c8fd36abb50ee16f36a0737b79c3ffae659e0b53b89bf1d2d025682be`)

### S90C-WAN30 — 90C · «Фруктовый сад»: «А я томат!» — Гридо в костюме помидора

- Промт (готовый текст): `/workspace/ai-film-prompts/reports/s90-af-browser-prep/prompts/S90C-WAN30.txt`
- Канонический SHA-256 промта: `c8724a624e71ddd85a971901a053b70da1456547b649a92d31c64d709427663b` (5589 символов).
- Запрос: `references/scenes/scene-90/launch/S90C-WAN30-request.json`
- Референсы, в этом порядке:

  - **@Image1**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-ewok.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-ewok.png`, 207104 байт, sha256 `7d9218cebdceec6c0c41ee12c1ef88b9718b0303223bcb9b17d76c6f3061534d`)
  - **@Image2**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-jawa.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-jawa.png`, 235264 байт, sha256 `ec1e80934359963c4d816b59af34c3f1e280607606ea6a24db13a576a85e2fd7`)
  - **@Image3**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-greedo.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-greedo.png`, 173148 байт, sha256 `3c03d70ec3fab45f6566b90c92a33cbcba1e5ab5c0feb95e7976212dd08a5e2f`)
  - **@Image4**: `/workspace/ai-film-prompts/references/scenes/scene-90/S90C-fruit-garden-greedo.png`
    (в репо: `references/scenes/scene-90/S90C-fruit-garden-greedo.png`, 231380 байт, sha256 `80e888a03976c8ab624dd0506b3a913e763fbed11824a76e39db77102bca4462`)

### S90D-WAN30 — 90D · МММ: «Я не халявщик, я партнёр!» — Лэндо и акции Облачного города

- Промт (готовый текст): `/workspace/ai-film-prompts/reports/s90-af-browser-prep/prompts/S90D-WAN30.txt`
- Канонический SHA-256 промта: `2f3d4d7a9b90c1345fbfb7093e5e9169ff60a4884f8df6c7ddb7edf2bdfa6575` (5306 символов).
- Запрос: `references/scenes/scene-90/launch/S90D-WAN30-request.json`
- Референсы, в этом порядке:

  - **@Image1**: `/workspace/ai-film-prompts/references/full/serega.jpg`
    (в репо: `references/full/serega.jpg`, 155182 байт, sha256 `0bed6618c2fe641eba5296119707604e982a5eacd544fd6e020a8b1518c426a9`)
  - **@Image2**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-lando.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-lando.png`, 181065 байт, sha256 `cecad49c58e80d25340b051b6bab4dcb143d6ff46e105f250968587108e9dfd7`)
  - **@Image3**: `/workspace/ai-film-prompts/references/scenes/scene-90/S90D-mmm-lando.png`
    (в репо: `references/scenes/scene-90/S90D-mmm-lando.png`, 190845 байт, sha256 `9e35afd30a83b3af120c7e0533a97f253c12970cacd91fb8b37f324e1a55d1ca`)

### S90E-WAN30 — 90E · Rondo: «Свежее дыхание облегчает понимание» — пластинка в маску Вейдера

- Промт (готовый текст): `/workspace/ai-film-prompts/reports/s90-af-browser-prep/prompts/S90E-WAN30.txt`
- Канонический SHA-256 промта: `4b17cb42fd81180602548d02939216b987ecf6d537b4756a7c45ddc41c2d694b` (5171 символов).
- Запрос: `references/scenes/scene-90/launch/S90E-WAN30-request.json`
- Референсы, в этом порядке:

  - **@Image1**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-vader.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-vader.png`, 171684 байт, sha256 `258e1fca136d37ae0a18d92b7ffc479e363b8ccea5ebdb978a190f79b9caa158`)
  - **@Image2**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-admiral.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-admiral.png`, 220636 байт, sha256 `0bfcb5f3e886f59f7f753cf2b237b907c3e6af41729e5761272ec510b0da5aa6`)
  - **@Image3**: `/workspace/ai-film-prompts/references/scenes/scene-90/S90E-rondo-vader.png`
    (в репо: `references/scenes/scene-90/S90E-rondo-vader.png`, 182725 байт, sha256 `f95c87c48004f703b8189acf338d63cf4917dc5e653d15192403ad5f03714626`)

### S90F-WAN30 — 90F · Stimorol: «Иногда лучше жевать, чем говорить» — Джа-Джа в сенате

- Промт (готовый текст): `/workspace/ai-film-prompts/reports/s90-af-browser-prep/prompts/S90F-WAN30.txt`
- Канонический SHA-256 промта: `fbbcb0e1e28216190f746fb6010a8fd40a9f50d108483db4c1d12994035fdb5d` (4788 символов).
- Запрос: `references/scenes/scene-90/launch/S90F-WAN30-request.json`
- Референсы, в этом порядке:

  - **@Image1**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-jarjar.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-jarjar.png`, 200266 байт, sha256 `3853d7827addd416be88e0c660827be5f0a7b510293c9b066c11d727ff864840`)
  - **@Image2**: `/workspace/ai-film-prompts/references/full/serega.jpg`
    (в репо: `references/full/serega.jpg`, 155182 байт, sha256 `0bed6618c2fe641eba5296119707604e982a5eacd544fd6e020a8b1518c426a9`)
  - **@Image3**: `/workspace/ai-film-prompts/references/scenes/scene-90/S90F-stimorol-jarjar.png`
    (в репо: `references/scenes/scene-90/S90F-stimorol-jarjar.png`, 216232 байт, sha256 `dde2b8cba593d4c50d2e90163130008308c757069c098c089f2375afd24beacc`)

## Что вернуть в отчёте

По каждой из шести подсцен (или по тем, что успели до стоп-условия):

- `item_id` (S90A-WAN30 … S90F-WAN30)
- `task_id` (boardTaskId) и/или URL вида `https://www.topview.ai/board/1a6244cf1ae747ef847d949a80d6133c?tool-type=video-edit&boardResultId=<task_id>`
- Время Create (UTC и МСК / Europe/Amsterdam)
- Подтверждение настроек: Wan 3.0, 30 с, 720p, 16:9, Unlimited, 0 кредитов, native audio on
- Скриншот формы после Create
- Если Create не нажимали: точная причина (кредиты не ноль, слот, рассинхрон формы и т.д.)

Не закрывать задачи, не менять очередь, не писать в git.

## Что сделать после отчёта (уже не браузерный агент, а исполнитель в репозитории)

Под общим замком `ops/canon-lock.json` (свой holder, CAS, `git pull --rebase` до и после):

1. Для каждой успешно созданной задачи: в `ops/topview-launch-queue.json` у пункта `S90X-WAN30` записать `state: submitted`, `task_id`, `claim`/receipt по образцу соседних submitted пунктов; один Create already happened — `max_new_submissions` не увеличивать, auto-retry не включать.
2. Положить квитанцию в `reports/topview-queue-2026-10-16/S90X-WAN30-<timestamp>Z.json` (как у предыдущих Wan 3.0 запусков): item_id, task_id, board_id, model, duration, resolution, aspect, credits 0, ui url, время.
3. В `ops/launcher-run-ledger.json` через `scripts/launcher_run_ledger.py` / тот же формат, что у рабочих запусков: один `provider_run_id` / execution batch, до 6 submissions, `consumed: true` после подтверждённого Create, `credits_spent: 0`. Не записывать intent задним числом так, будто Create ещё не было, и не открывать повторный Create.
4. Обновить `ops/pending-topview-launch.json`: `state: submitted` (или `partial`, если ушли не все шесть), проставить task_id по items, `updated_at`.
5. Обновить `ops/queue-readiness.json` (`python3 scripts/queue_readiness.py .`).
6. Коммит в `main`, замок освободить последним коммитом. Комментарий в чат/issue — со ссылками на task id.
7. Раскладка готовых роликов на Яндекс (когда дойдут): `Нейровидео/Серёгиус/Реклама 2000-х со Звёздными войнами/. Topview/<YYYY-MM-DD>/S90_Wan-3.0_<task_id>.mp4`, затем индекс и сайт, как в `ops/TOPVIEW-VIDEO-ARCHIVE.md`. Это отдельный цикл, не путать с Create.

## Полные тексты промтов

Ниже — точный текст для вставки. Не добавлять заголовок, не править пробелы.

### Промт S90A-WAN30

```text
Mode: reference-to-video | Duration: 30s | Resolution: 720p | Aspect ratio: 16:9 | FPS: 24 | Native audio: on
Optimized for Wan 3.0 / Seedance 2.5 | Photoreal 2000s Russian TV-commercial parody starring live-action Star Wars characters

REFERENCES / AUTHORITY:
@Image1 = references/scenes/scene-67/S67-Masha-R-tatooine-sheet.png — MASHA R identity reference — exact face and age only; scene wardrobe from the lock below.
@Image2 = references/scenes/scene-90/characters/S90-char-vader.png — DARTH VADER individual appearance reference — design, face/mask, body and costume of this one character only.
@Image3 = references/scenes/scene-90/characters/S90-char-trooper.png — STORMTROOPERS individual appearance reference — design, face/mask, body and costume of this one character only.
@Image4 = references/scenes/scene-90/S90A-tide-vader.png — staging still of subscene 90A ONLY — set, props, light and placement; not a literal first frame; faces come from the individual references.
Individual character references outrank the staging still for face, mask, body, proportions and costume. The staging still sets location, props, light and placement only and is not a literal first frame. Images are references, not frames to show in sequence: do not animate a slideshow or a collage; generate real continuous motion.

CHARACTER APPEARANCE / IDENTITY LOCK:
MASHA R: the same adult woman as her face reference — exact face and age, long wavy copper-red hair with bangs, fair skin. Scene wardrobe (not from the sheet): a faded floral 2000s cotton house robe, hair in a scrunchie, rubber gloves, house slippers. Not Masha F, not Masha Laguna. One woman only, no beautifying, no face blending.
DARTH VADER: towering armoured figure, glossy black helmet with an angular faceplate, triangular mouth grille and dark eye lenses, black cape, chest control box with small red/green/blue lights, belt boxes, black gloves and boots. Face never shown. Slow heavy mechanical breathing, deep calm voice, regal unhurried moves.
STORMTROOPERS: classic glossy white-and-black plastic armour, rounded helmets with black eye lenses and grille, white utility belts, black body glove at the joints. Identical squad, helmets always on, faces never shown. Slightly clumsy.
Each character exists exactly once unless the story names a group (troopers, Jawas). No face blending, no swapped identities, no extra limbs.

SCENE / SPACE:
A narrow 2000s Soviet panel-block stairwell with chipped green-painted walls, a bare bulb, mailboxes, then Masha's tiny kitchen: gas stove, a huge white enamel laundry tub boiling greyish sheets, steam, wooden laundry tongs, floral oilcloth on the table.

LOOK / 2000s AD STYLE:
A loving parody of a Russian TV commercial from the late 1990s–2000s, shot like a real ad of that era on Betacam: soft SD texture, gentle VHS grain and slight colour bleed, warm over-bright studio key light, saturated product colours, confident simple framing, and a short end packshot on a clean gradient with a sparkle. Fused with photoreal live-action Star Wars production design: practical costumes, real latex creatures and animatronics, weathered props. Cinematic, thought-out light, colour and composition; alive eyes, real emotions, physical comedy with specific funny details. Never a cartoon, never glossy CG.

PRODUCT HANDLING:
The product is the real branded pack (an orange-and-white detergent box with a bright concentric spiral, the front clearly reading Tide). Brand lettering is allowed: it must be sharp, correctly spelled and fully legible on the pack, and the brand is also named by the voice-over.

START STATE:
Stairwell, Vader one step below Masha's padded brown door, finger raised to the doorbell, the trooper column behind him on the stairs. Door still closed.

STORY FLOW:
0–7s — SETUP. Vader climbs the last steps of the narrow stairwell with slow regal strides, cape brushing peeling paint; six stormtroopers follow in a tight column, helmets bumping the low ceiling pipe. He presses the doorbell: a cheap two-tone «ding-dong», his breathing hisses.
7–14s — Masha R opens the padded door in a floral house robe and yellow rubber gloves; behind her the kitchen is fogged with steam from a huge enamel tub of boiling greyish sheets. Vader slowly lifts one greyish pillowcase off the drying rack between two gloved fingers.
14–21s — DEVELOPMENT. The nearest trooper holds the pillowcase against his own gleaming white chest plate: dull grey against dazzling white, a tiny sparkle pings on the armour. Masha hides the wooden tongs behind her back, guilty. Vader, deep and calm: «Вы всё ещё кипятите?» Masha nods slowly.
21–26s — PAYOFF. Vader turns his helmet straight to the lens: «Тогда мы идём к вам!» The whole squad marches in single file into the tiny kitchen; the last trooper bonks his helmet on the door frame with a hollow plastic «tok», freezes, straightens and follows.
26–30s — PACKSHOT. Hard cut to a clean blue-to-white studio gradient: the orange-and-white detergent box turns slowly with a sparkle; one white trooper glove gives a thumbs-up into frame. Announcer: «Тайд».

END STATE:
Packshot: the detergent box on the gradient with one trooper glove thumbs-up. Nobody speaks after «Тайд».

CAMERA / LIGHT / PERFORMANCE:
Handheld «reportage» camera like the original 2000s ad, slightly fish-eye in the stairwell, then a clean locked studio packshot. Warm tungsten stairwell, cool steamy kitchen window light, armour highlights blooming in the VHS look. Russian speech is lip-synced only on the assigned speaker; masks and helmets do not deform when speaking.

AUDIO:
Vader: «Вы всё ещё кипятите?» … «Тогда мы идём к вам!» — deep, calm, clear Russian through the mask, mechanical breathing between lines. Masha does not speak. Announcer: «Тайд». Doorbell, boiling bubbles, armour clatter, the helmet «tok». Light upbeat 2000s ad jingle bed, no lyrics.

NEGATIVE:
no lightsaber, no blasters fired, no violence, no Masha F, no extra women, no misspelled or garbled brand lettering, no subtitles. No cartoon, no collage, no freeze-frame slideshow, no watermark, no extra limbs, no identity drift, no repeated action loop.

FRAME FILL / NO BARS:
Full 16:9 landscape edge-to-edge. No letterboxing, pillarboxing, black bars, decorative borders or empty margins.
```

### Промт S90B-WAN30

```text
Mode: reference-to-video | Duration: 30s | Resolution: 720p | Aspect ratio: 16:9 | FPS: 24 | Native audio: on
Optimized for Wan 3.0 / Seedance 2.5 | Photoreal 2000s Russian TV-commercial parody starring live-action Star Wars characters

REFERENCES / AUTHORITY:
@Image1 = references/scenes/scene-90/characters/S90-char-jawa.png — JAWAS individual appearance reference — design, face/mask, body and costume of this one character only.
@Image2 = references/scenes/scene-90/characters/S90-char-jabba.png — JABBA THE HUTT individual appearance reference — design, face/mask, body and costume of this one character only.
@Image3 = references/scenes/scene-90/characters/S90-char-gamorrean.png — GAMORREAN GUARD individual appearance reference — design, face/mask, body and costume of this one character only.
@Image4 = references/scenes/scene-90/S90B-fairy-jabba.png — staging still of subscene 90B ONLY — set, props, light and placement; not a literal first frame; faces come from the individual references.
Individual character references outrank the staging still for face, mask, body, proportions and costume. The staging still sets location, props, light and placement only and is not a literal first frame. Images are references, not frames to show in sequence: do not animate a slideshow or a collage; generate real continuous motion.

CHARACTER APPEARANCE / IDENTITY LOCK:
JAWAS: small knee-height hooded creatures in rough sand-brown robes, two glowing yellow eyes inside a dark hood and no visible face, leather bandoliers, tiny gloved hands, quick chattering high-pitched voices.
JABBA THE HUTT: enormous slug-like crime lord, olive-brown wrinkled glistening skin, wide toad-like mouth, large amber reptilian eyes with slit pupils, small stubby arms, thick tail; he rests on a raised dais; deep rumbling Huttese-accented voice. Practical animatronic look, never cartoon.
GAMORREAN GUARD: hulking green pig-faced guard, small eyes, short tusks and snout, leather-and-fur harness, heavy belly, rough grunting voice.
Each character exists exactly once unless the story names a group (troopers, Jawas). No face blending, no swapped identities, no extra limbs.

SCENE / SPACE:
Two contrasting Tatooine locations: a Jawa camp beside a rusty sandcrawler at golden sunset with a bonfire and gleaming pans hung like gongs; and Jabba's hot stone palace kitchen with torchlight, a giant burnt cauldron-sized frying pan crusted with black grease, buckets of grey water.

LOOK / 2000s AD STYLE:
A loving parody of a Russian TV commercial from the late 1990s–2000s, shot like a real ad of that era on Betacam: soft SD texture, gentle VHS grain and slight colour bleed, warm over-bright studio key light, saturated product colours, confident simple framing, and a short end packshot on a clean gradient with a sparkle. Fused with photoreal live-action Star Wars production design: practical costumes, real latex creatures and animatronics, weathered props. Cinematic, thought-out light, colour and composition; alive eyes, real emotions, physical comedy with specific funny details. Never a cartoon, never glossy CG.

PRODUCT HANDLING:
The product is the real branded pack (a small green dish-soap bottle with a white cap, the label clearly reading Fairy). Brand lettering is allowed: it must be sharp, correctly spelled and fully legible on the pack, and the brand is also named by the voice-over.

START STATE:
Golden sunset at the Jawa camp: Jawas mid-dance around the bonfire, clean pans swinging. Jabba's kitchen not yet shown.

STORY FLOW:
0–7s — SETUP. Golden Tatooine sunset at a Jawa camp beside a rusty sandcrawler: a dozen Jawas dance in a ring around a bonfire, banging spotless shining frying pans like gongs, eyes glowing yellow. Announcer: «В Вилларибо давно продолжается праздник…»
7–15s — DEVELOPMENT. Hard cut to Jabba's stuffy torchlit palace kitchen: two sweating Gamorrean guards scrub a gigantic burnt frying pan crusted with black grease; their brushes squeak and slip. Announcer: «…а в Виллабаджо всё ещё моют посуду». Jabba on his dais drums his stubby fingers and rumbles impatiently.
15–23s — A single Jawa peeks around the doorway, waddles in and squeezes ONE drop from a small green bottle onto the grease. The grease ring flees outward, one sponge stroke clears a glowing streak, then the whole pan flashes clean.
23–27s — PAYOFF. The pan now shines like a mirror; Jabba leans in, sees his own huge face reflected, flinches back with a startled gurgle. One Gamorrean bursts into happy tears and hugs the little Jawa, lifting it off the floor.
27–30s — PACKSHOT. Clean green-to-white studio gradient: the green bottle beside the mirror-bright pan, a sparkle. Announcer: «Фейри».

END STATE:
Packshot: the green bottle and the shining pan on the gradient.

CAMERA / LIGHT / PERFORMANCE:
Classic 1990s/2000s split-world ad cutting: warm orange sunset vs. greasy green-brown torchlight; slow push-in on the drop, glossy macro on the grease ring, locked packshot. Russian speech is lip-synced only on the assigned speaker; masks and helmets do not deform when speaking.

AUDIO:
Announcer only, warm and amused Russian: «В Вилларибо давно продолжается праздник, а в Виллабаджо всё ещё моют посуду.» … «Фейри». Jawa chatter («Утини!»), pan gongs, scrubbing squeaks, Gamorrean grunts, Jabba rumble. Festive Spanish-guitar-like bed, no lyrics.

NEGATIVE:
no misspelled or garbled brand lettering, no subtitles, no human cooks, no violence, no extra Hutts. No cartoon, no collage, no freeze-frame slideshow, no watermark, no extra limbs, no identity drift, no repeated action loop.

FRAME FILL / NO BARS:
Full 16:9 landscape edge-to-edge. No letterboxing, pillarboxing, black bars, decorative borders or empty margins.
```

### Промт S90C-WAN30

```text
Mode: reference-to-video | Duration: 30s | Resolution: 720p | Aspect ratio: 16:9 | FPS: 24 | Native audio: on
Optimized for Wan 3.0 / Seedance 2.5 | Photoreal 2000s Russian TV-commercial parody starring live-action Star Wars characters

REFERENCES / AUTHORITY:
@Image1 = references/scenes/scene-90/characters/S90-char-ewok.png — EWOK individual appearance reference — design, face/mask, body and costume of this one character only.
@Image2 = references/scenes/scene-90/characters/S90-char-jawa.png — JAWAS individual appearance reference — design, face/mask, body and costume of this one character only.
@Image3 = references/scenes/scene-90/characters/S90-char-greedo.png — GREEDO individual appearance reference — design, face/mask, body and costume of this one character only.
@Image4 = references/scenes/scene-90/S90C-fruit-garden-greedo.png — staging still of subscene 90C ONLY — set, props, light and placement; not a literal first frame; faces come from the individual references.
Individual character references outrank the staging still for face, mask, body, proportions and costume. The staging still sets location, props, light and placement only and is not a literal first frame. Images are references, not frames to show in sequence: do not animate a slideshow or a collage; generate real continuous motion.

CHARACTER APPEARANCE / IDENTITY LOCK:
EWOK: small furry forest creature about child height, warm brown fur, big glossy dark eyes, short snout, a little leather hood. Real fur costume, not cartoon.
JAWAS: small knee-height hooded creatures in rough sand-brown robes, two glowing yellow eyes inside a dark hood and no visible face, leather bandoliers, tiny gloved hands, quick chattering high-pitched voices.
GREEDO: film-look Rodian bounty hunter — bumpy olive-green skin, two very large round glossy black faceted eyes, a short tapering tapir-like snout with a small mouth, small horn-like bumps on the forehead and head, olive padded vest with ribbed shoulders, gun holster; thin green fingers. Deadpan.
Each character exists exactly once unless the story names a group (troopers, Jawas). No face blending, no swapped identities, no extra limbs.

SCENE / SPACE:
A bright 2002-style children's TV ad set: painted cardboard fruit trees and a picket fence in front of a painted Tatooine dune backdrop with two suns, wooden fruit crates, soft high-key studio light.

LOOK / 2000s AD STYLE:
A loving parody of a Russian TV commercial from the late 1990s–2000s, shot like a real ad of that era on Betacam: soft SD texture, gentle VHS grain and slight colour bleed, warm over-bright studio key light, saturated product colours, confident simple framing, and a short end packshot on a clean gradient with a sparkle. Fused with photoreal live-action Star Wars production design: practical costumes, real latex creatures and animatronics, weathered props. Cinematic, thought-out light, colour and composition; alive eyes, real emotions, physical comedy with specific funny details. Never a cartoon, never glossy CG.

PRODUCT HANDLING:
The product is the real branded pack (a juice carton printed with painted fruit, the front clearly reading ФРУКТОВЫЙ САД). Brand lettering is allowed: it must be sharp, correctly spelled and fully legible on the pack, and the brand is also named by the voice-over.

START STATE:
The painted garden set, the Ewok in a purple plum costume stepping to the front mark; the Jawa waiting at the side; Greedo hidden behind a fruit crate.

STORY FLOW:
0–6s — SETUP. A bright high-key children's-ad garden set with cardboard trees and a painted two-sun Tatooine backdrop. An Ewok in a round shiny purple plum costume waddles to the front mark and proudly declares: «Я слива лиловая, спелая, садовая!»
6–12s — A Jawa in a fluffy orange apricot costume, yellow eyes glowing from the hood that pokes out of the top, hops forward: «А я абрикос, на юге рос!» and points behind at the two painted suns.
12–20s — DEVELOPMENT. A beat of silence. Behind a wooden fruit crate Greedo slowly rises in a huge perfectly round glossy red tomato costume with a green leafy star on top of his green head. Totally deadpan: «А я томат!»
20–26s — PAYOFF. The Ewok and the Jawa slowly turn and stare at him — his head is bright green. Greedo calmly straightens the leafy star and blinks his big black eyes. One real red tomato rolls into frame and bumps his foot.
26–30s — PACKSHOT. All three stand together beside a painted-fruit juice carton on a sunny gradient. Children-like chorus: «Вместе мы — Фруктовый сад!»

END STATE:
All three costumed characters together with the juice carton.

CAMERA / LIGHT / PERFORMANCE:
Locked 2002 children's-ad camera at the eye level of the small characters, slight push-in on each speaker; bright soft studio light, saturated fruit colours, gentle SD softness. Russian speech is lip-synced only on the assigned speaker; masks and helmets do not deform when speaking.

AUDIO:
Ewok: «Я слива лиловая, спелая, садовая!» — Jawa: «А я абрикос, на юге рос!» — Greedo: «А я томат!» Each line once, clear Russian, small-creature voices; Greedo flat and serious. Final chorus: «Вместе мы — Фруктовый сад!» Light bouncy jingle, no other lyrics.

NEGATIVE:
no human children, no blasters, no violence, no misspelled or garbled brand lettering, no subtitles, no extra fruits speaking. No cartoon, no collage, no freeze-frame slideshow, no watermark, no extra limbs, no identity drift, no repeated action loop.

FRAME FILL / NO BARS:
Full 16:9 landscape edge-to-edge. No letterboxing, pillarboxing, black bars, decorative borders or empty margins.
```

### Промт S90D-WAN30

```text
Mode: reference-to-video | Duration: 30s | Resolution: 720p | Aspect ratio: 16:9 | FPS: 24 | Native audio: on
Optimized for Wan 3.0 / Seedance 2.5 | Photoreal 2000s Russian TV-commercial parody starring live-action Star Wars characters

REFERENCES / AUTHORITY:
@Image1 = references/full/serega.jpg — SEREGA identity reference — exact face and age only; scene wardrobe from the lock below.
@Image2 = references/scenes/scene-90/characters/S90-char-lando.png — LANDO CALRISSIAN individual appearance reference — design, face/mask, body and costume of this one character only.
@Image3 = references/scenes/scene-90/S90D-mmm-lando.png — staging still of subscene 90D ONLY — set, props, light and placement; not a literal first frame; faces come from the individual references.
Individual character references outrank the staging still for face, mask, body, proportions and costume. The staging still sets location, props, light and placement only and is not a literal first frame. Images are references, not frames to show in sequence: do not animate a slideshow or a collage; generate real continuous motion.

CHARACTER APPEARANCE / IDENTITY LOCK:
SEREGA: exactly the man of his model sheet — mature pale face with its real proportions, balding crown with sparse light-brown hair at the sides, faint short stubble, broad familiar build; his long deep-plum Chancellor robe with folded collar and broad sash. One Serega only, no age shift, no added beard, no face blending.
LANDO CALRISSIAN: charming smooth-talking man of about 45, thin neat moustache, short wavy dark hair, warm confident smile; light-blue high-collared shirt, dark trousers and a sweeping blue cape with a golden-yellow lining.
Each character exists exactly once unless the story names a group (troopers, Jawas). No face blending, no swapped identities, no extra limbs.

SCENE / SPACE:
A sleek white curved lounge in Cloud City with a huge round window onto sunset-pink clouds and a landing platform, a low white table with a cheap 1990s Soviet tea set and a box of chocolates.

LOOK / 2000s AD STYLE:
A loving parody of a Russian TV commercial from the late 1990s–2000s, shot like a real ad of that era on Betacam: soft SD texture, gentle VHS grain and slight colour bleed, warm over-bright studio key light, saturated product colours, confident simple framing, and a short end packshot on a clean gradient with a sparkle. Fused with photoreal live-action Star Wars production design: practical costumes, real latex creatures and animatronics, weathered props. Cinematic, thought-out light, colour and composition; alive eyes, real emotions, physical comedy with specific funny details. Never a cartoon, never glossy CG.

PRODUCT HANDLING:
The product is the real branded pack (a glossy printed share certificate with an ornate guilloche border, a small portrait of Lando, the headline «МММ» and the word «БИЛЕТ» clearly readable). Brand lettering is allowed: it must be sharp, correctly spelled and fully legible on the pack, and the brand is also named by the voice-over.

START STATE:
Cloud City lounge, Lando pouring tea into Serega's cup at the low white table; Serega seated, arms folded. The window shows an empty platform and pink clouds.

STORY FLOW:
0–7s — SETUP. A curved white Cloud City lounge glowing with sunset through a giant round window. Lando, cape swept back, pours tea from a cheap Soviet teapot into Serega's cup; Serega sits in his deep-plum Chancellor robe, arms folded, sceptical.
7–14s — Lando, beaming, holds up a glossy share certificate: «Я честно заработал на газовых шахтах. Купил акции Облачного города. Теперь у меня есть доля!» Serega squints: «Лёня… А ты не халявщик?»
14–22s — DEVELOPMENT. Lando rises, flourishes his blue-and-gold cape, hand on heart, chin up: «Я не халявщик. Я партнёр!» Serega slowly nods, impressed, and sips his tea.
22–27s — PAYOFF. Behind Lando, through the round window, a white Imperial shuttle silently folds its wings and lands on the platform; a row of stormtrooper silhouettes marches out. Lando's smile freezes, his teacup rattles on the saucer.
27–30s — PACKSHOT. The glossy Cloud City share certificate on a warm gold gradient, a sparkle. Announcer with reverb: «МММ».

END STATE:
Packshot: the share certificate on the gold gradient.

CAMERA / LIGHT / PERFORMANCE:
1994-style kitchen-sitcom framing: two-shot over the table, simple shot/reverse shot, warm sunset key from the window, slightly soft VHS image; the shuttle reveal racks focus from Lando to the window. Russian speech is lip-synced only on the assigned speaker; masks and helmets do not deform when speaking.

AUDIO:
Lando: «Я честно заработал на газовых шахтах. Купил акции Облачного города. Теперь у меня есть доля!» … «Я не халявщик. Я партнёр!» Serega: «Лёня… А ты не халявщик?» Clear Russian, each line once. Announcer: «МММ». Teacup clinks, distant shuttle hum. Soft optimistic synth bed.

NEGATIVE:
no Vader, no shooting, no extra speakers, no misspelled or garbled brand lettering, no subtitles, no face blending between Lando and Serega. No cartoon, no collage, no freeze-frame slideshow, no watermark, no extra limbs, no identity drift, no repeated action loop.

FRAME FILL / NO BARS:
Full 16:9 landscape edge-to-edge. No letterboxing, pillarboxing, black bars, decorative borders or empty margins.
```

### Промт S90E-WAN30

```text
Mode: reference-to-video | Duration: 30s | Resolution: 720p | Aspect ratio: 16:9 | FPS: 24 | Native audio: on
Optimized for Wan 3.0 / Seedance 2.5 | Photoreal 2000s Russian TV-commercial parody starring live-action Star Wars characters

REFERENCES / AUTHORITY:
@Image1 = references/scenes/scene-90/characters/S90-char-vader.png — DARTH VADER individual appearance reference — design, face/mask, body and costume of this one character only.
@Image2 = references/scenes/scene-90/characters/S90-char-admiral.png — IMPERIAL ADMIRAL individual appearance reference — design, face/mask, body and costume of this one character only.
@Image3 = references/scenes/scene-90/S90E-rondo-vader.png — staging still of subscene 90E ONLY — set, props, light and placement; not a literal first frame; faces come from the individual references.
Individual character references outrank the staging still for face, mask, body, proportions and costume. The staging still sets location, props, light and placement only and is not a literal first frame. Images are references, not frames to show in sequence: do not animate a slideshow or a collage; generate real continuous motion.

CHARACTER APPEARANCE / IDENTITY LOCK:
DARTH VADER: towering armoured figure, glossy black helmet with an angular faceplate, triangular mouth grille and dark eye lenses, black cape, chest control box with small red/green/blue lights, belt boxes, black gloves and boots. Face never shown. Slow heavy mechanical breathing, deep calm voice, regal unhurried moves.
IMPERIAL ADMIRAL: thin nervous officer of about 50, receding grey hair, olive-grey Imperial officer tunic with a rank plaque of coloured tiles and a cap, white-gloved hands that tremble slightly.
Each character exists exactly once unless the story names a group (troopers, Jawas). No face blending, no swapped identities, no extra limbs.

SCENE / SPACE:
The grey-and-black bridge of an Imperial Star Destroyer: crew pits with blinking consoles, a wide angled viewport onto the starfield, cool blue-white ceiling light.

LOOK / 2000s AD STYLE:
A loving parody of a Russian TV commercial from the late 1990s–2000s, shot like a real ad of that era on Betacam: soft SD texture, gentle VHS grain and slight colour bleed, warm over-bright studio key light, saturated product colours, confident simple framing, and a short end packshot on a clean gradient with a sparkle. Fused with photoreal live-action Star Wars production design: practical costumes, real latex creatures and animatronics, weathered props. Cinematic, thought-out light, colour and composition; alive eyes, real emotions, physical comedy with specific funny details. Never a cartoon, never glossy CG.

PRODUCT HANDLING:
The product is the real branded pack (a small round silver tin of white mint tablets with a frosty blue band, the lid clearly reading Rondo). Brand lettering is allowed: it must be sharp, correctly spelled and fully legible on the pack, and the brand is also named by the voice-over.

START STATE:
The bridge, Vader looming over the admiral by the viewport, mid-breath; the admiral at attention with his cap straight.

STORY FLOW:
0–7s — SETUP. On the cool grey bridge of a Star Destroyer, Vader looms over the thin admiral and gives an order, but his words drown in heavy mechanical breathing: «Адмирал… кх-х-х… ш-ш-ш… немедленно… кх-х-х…» Crew heads in the pits turn.
7–14s — The admiral sweats: «Простите, милорд?» Vader leans closer and repeats louder; a gust of hissing breath knocks the admiral's cap sideways.
14–21s — DEVELOPMENT. With trembling white gloves the admiral produces a small round silver tin and clicks it open. Vader flips open a tiny service flap under his mouth grille; the admiral drops one white mint tablet inside and snaps back to attention.
21–26s — PAYOFF. Vader's breath turns into a crisp minty whistle; a puff of frost blooms on the viewport glass. Clear and calm: «Адмирал… сделайте мне чаю.» The admiral exhales with huge relief and straightens his cap.
26–30s — PACKSHOT. The silver tin of mints on a frosty blue gradient with an icy sparkle. Announcer: «Рондо. Свежее дыхание облегчает понимание».

END STATE:
Packshot: the silver mint tin on the frosty blue gradient.

CAMERA / LIGHT / PERFORMANCE:
Late-1990s comedy-ad framing: low heroic angle on Vader, tight close-ups on the sweating admiral, macro on the mint dropping; cool blue key, warm console accents, frost glints. Russian speech is lip-synced only on the assigned speaker; masks and helmets do not deform when speaking.

AUDIO:
Vader: garbled first order, then clearly «Адмирал… сделайте мне чаю.» Admiral: «Простите, милорд?» Announcer: «Рондо. Свежее дыхание облегчает понимание». Heavy breathing turning into a minty whistle, tin click, bridge hum. Light mischievous jingle.

NEGATIVE:
no Force choke, no violence, no lightsaber, no other speakers, no misspelled or garbled brand lettering, no subtitles. No cartoon, no collage, no freeze-frame slideshow, no watermark, no extra limbs, no identity drift, no repeated action loop.

FRAME FILL / NO BARS:
Full 16:9 landscape edge-to-edge. No letterboxing, pillarboxing, black bars, decorative borders or empty margins.
```

### Промт S90F-WAN30

```text
Mode: reference-to-video | Duration: 30s | Resolution: 720p | Aspect ratio: 16:9 | FPS: 24 | Native audio: on
Optimized for Wan 3.0 / Seedance 2.5 | Photoreal 2000s Russian TV-commercial parody starring live-action Star Wars characters

REFERENCES / AUTHORITY:
@Image1 = references/scenes/scene-90/characters/S90-char-jarjar.png — JAR JAR BINKS individual appearance reference — design, face/mask, body and costume of this one character only.
@Image2 = references/full/serega.jpg — SEREGA identity reference (plays the Serega role) — exact face and figure only; wardrobe from the lock below.
@Image3 = references/scenes/scene-90/S90F-stimorol-jarjar.png — staging still of subscene 90F ONLY — set, props, light and placement; not a literal first frame; faces come from the individual references.
Individual character references outrank the staging still for face, mask, body, proportions and costume. The staging still sets location, props, light and placement only and is not a literal first frame. Images are references, not frames to show in sequence: do not animate a slideshow or a collage; generate real continuous motion.

CHARACTER APPEARANCE / IDENTITY LOCK:
JAR JAR BINKS: tall lanky Gungan, orange-brown amphibian skin, long floppy ear-flaps hanging from his head, duck-bill-like snout, eyes on short stalks, loose brown vest and trousers; flappy gestures and a squeaky clumsy voice.
SEREGA (plays the Serega role): the real Serega from his model sheet — balding pale man, high forehead, thin pale-blond hair at the sides, pale blue-grey eyes, calm deadpan face — in a deep black hooded Sith robe with the hood pushed back; his fingers can crackle with blue-white Force lightning. Quiet calm voice.
Each character exists exactly once unless the story names a group (troopers, Jawas). No face blending, no swapped identities, no extra limbs.

SCENE / SPACE:
The vast Galactic Senate dome: hundreds of floating disc-shaped senator pods in tiers, warm amber light from the centre, dust in the light beams.

LOOK / 2000s AD STYLE:
A loving parody of a Russian TV commercial from the late 1990s–2000s, shot like a real ad of that era on Betacam: soft SD texture, gentle VHS grain and slight colour bleed, warm over-bright studio key light, saturated product colours, confident simple framing, and a short end packshot on a clean gradient with a sparkle. Fused with photoreal live-action Star Wars production design: practical costumes, real latex creatures and animatronics, weathered props. Cinematic, thought-out light, colour and composition; alive eyes, real emotions, physical comedy with specific funny details. Never a cartoon, never glossy CG.

PRODUCT HANDLING:
The product is the real branded pack (a slim chewing-gum pack in deep blue and silver, the front clearly reading STIMOROL). Brand lettering is allowed: it must be sharp, correctly spelled and fully legible on the pack, and the brand is also named by the voice-over.

START STATE:
The Senate dome, Jar Jar's pod rising from its tier, Jar Jar at its rail with ears flapping; Serega's pod at the centre.

STORY FLOW:
0–7s — SETUP. The vast Senate dome. Jar Jar's pod floats up; he grips the rail, ears flapping: «Моя… большой речь! Моя хотеть сказать… про-по-зиция…»
7–14s — He stumbles, rambles faster, arms windmilling; across the tiers senators drop their heads into their hands, one yawns, one alien plugs its ear-holes.
14–21s — DEVELOPMENT. The Chancellor's pod glides alongside. Serega, with a fatherly smile, holds out one stick of gum between two fingers.
21–26s — PAYOFF. Jar Jar pops it in, chews, eyes roll up in bliss — silence. The whole Senate exhales in unison «фу-ух», and dozens of pods glide calmly back to their places.
26–30s — PACKSHOT. A slim blue-and-silver gum pack on a cool gradient, a sparkle. Announcer: «Иногда лучше жевать, чем говорить. Стиморол».

END STATE:
Packshot: the gum pack on the gradient.

CAMERA / LIGHT / PERFORMANCE:
Grand sweeping crane shots of the dome cut with tight comic close-ups; warm amber key, haze beams, crisp packshot. Russian speech is lip-synced only on the assigned speaker; masks and helmets do not deform when speaking.

AUDIO:
Jar Jar: «Моя… большой речь! Моя хотеть сказать… про-по-зиция…» in squeaky clumsy Russian, then only chewing. Serega silent. The Senate: one collective «фу-ух». Announcer: «Иногда лучше жевать, чем говорить. Стиморол». Pod hum, murmurs.

NEGATIVE:
no Force lightning here, no violence, no misspelled or garbled brand lettering, no subtitles, no extra speeches. No cartoon, no collage, no freeze-frame slideshow, no watermark, no extra limbs, no identity drift, no repeated action loop.

FRAME FILL / NO BARS:
Full 16:9 landscape edge-to-edge. No letterboxing, pillarboxing, black bars, decorative borders or empty margins.
```

