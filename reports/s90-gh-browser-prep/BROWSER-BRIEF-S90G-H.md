# Бриф браузерному агенту: запуск Topview S90G и S90H

Самодостаточный пакет на **две** подсцены. Запускать **по одной**, в порядке G→H. **Ничего кроме этих двух не создавать.** S90A–F уже отправлены 05.12 (не дублировать). Танцы S28-A10/A11, музыку S49A/B, S62 и S89* не трогать.

Подготовка сделана в `virudik/ai-film-prompts` (очередь: сцена 90 впереди оставшихся танцев 28, политика `owner_policy_20261205_t1101u`). Этот агент только заполняет форму и нажимает Create в **бесплатном Unlimited**. Платный MCP / списание кредитов запрещены.

Свободных слотов на живом скане 06.12.2026 ~10:05 МСК: **2** (заняты S90C–F в статусе `init`; S90B success, S90A fail). Ровно два Create.

## Куда заходить

- Сайт: https://www.topview.ai/
- Доска: **My First Board**
- Точный URL формы: https://www.topview.ai/board/1a6244cf1ae747ef847d949a80d6133c?tool-type=video-edit&model-id=qwen-wan3.0-video
- `board_id`: `1a6244cf1ae747ef847d949a80d6133c`
- Аккаунт: тот же, где лежат генерации AI Film / Виталик Рудик. Не переключать workspace.

## Как включить безлимит (обязательно, иначе будут кредиты)

Корона на модели **не** значит, что запуск бесплатный. Unlimited включается **только в браузере**:

1. На форме справа от кнопки **«Создать»** нажать стрелку **«^»**.
2. В меню выбрать **«Безлимитный режим»** (не «Кредитный режим»).
3. На кнопке «Создать» не должно быть цены в кредитах. Видимая цена **0**.

Если цена не 0, Unlimited не выбран или система предлагает списать кредиты — **не нажимать Create**, сразу в отчёт.

## Общие настройки на каждую подсцену (одинаковые)

- Инструмент: Video Edit / reference-to-video, режим **omni reference** (несколько изображений).
- Модель: **Wan 3.0** (`qwen-wan3.0-video`).
- Длительность: **30 с**.
- Разрешение: **720p**.
- Соотношение сторон: **16:9**.
- Количество: **1** ролик.
- Native audio / sound: **ON**.
- Биллинг: только **Unlimited**, видимая цена **0 кредитов**.
- `automatic_retry`: нет. Create нажимается **ровно один раз** на подсцену. Если форма не приняла, ошибка, кредиты не ноль — **остановиться**, не повторять Create, перейти к отчёту.

## Стоп-условия (не нажимать Create)

- На форме цена не 0, Unlimited не включён, или система предлагает списать кредиты.
- Модель не Wan 3.0, длительность не 30 с, разрешение не 720p, соотношение не 16:9, quantity не 1, звук выключен.
- Не все референсы загрузились, порядок слотов сбился, или попал чужой файл.
- Промт вставился не целиком (сверить длину и начало/конец с файлом промта).
- На доске уже видна задача с тем же промтом/именем этой подсцены — не дублировать, зафиксировать существующий task id.
- Слотов меньше, чем оставшихся подсцен в этом пакете: сделать только столько, сколько свободных слотов, не вытесняя чужие задачи (сейчас должны быть ровно 2 свободных; S90C–F в `init` не отменять).

## Как делать каждую подсцену

1. Открыть URL доски выше и выставить настройки из общего списка. Включить **Безлимитный режим** стрелкой «^» справа от «Создать».
2. Загрузить изображения **строго в порядке @Image1, @Image2, …** с путей ниже (абсолютные пути на коробке). Не переименовывать слоты.
3. Вставить промт **целиком, без правок**, из указанного `.txt` (тот же текст, что в `references/scenes/scene-90/launch/S90X-WAN30-request.json`).
4. Ещё раз проверить: Wan 3.0, 30 с, 720p, 16:9, 1 шт., звук вкл., цена 0, Unlimited.
5. Если всё сходится — **один** клик Create. Дождаться, что задача появилась (status init/queue) и скопировать **task id** или URL.
6. Скриншот формы **после** Create (видны модель, 30 с, 720p, 16:9, Unlimited/0, слоты референсов, task id/URL если уже показан).
7. Только после этого переходить к следующей букве. Не запускать 90I–90S в этом заходе.

## Что вернуть в отчёте (обязательно)

По каждой подсцене:

- **task id** (предпочтительно) или состояние очереди, если id ещё не появился;
- скриншот после Create;
- подтверждение: Wan 3.0, 30 с, 720p, 16:9, quantity 1, Unlimited, цена 0, число референсов и их порядок;
- если Create не нажат — точная причина (стоп-условие), без повторного клика.

## Файлы референсов (коробка и репозиторий)

Корень репозитория на коробке: `/workspace/ai-film-prompts/`.

### S90G-WAN30 — 90G · «Домик в деревне»: тётя Беру наливает Люку синее молоко

- Промт (готовый текст): `/workspace/s90-launch-brief/prompts/S90G-WAN30.txt`
- Канонический SHA-256 промта: `bf18e9dc8372936bfd229d8b6c27b48111c69e11e545e643ca4fa00011ae7ad3` (5099 символов).
- Запрос: `references/scenes/scene-90/launch/S90G-WAN30-request.json`
- Длительность: **30 с**, сторона: **16:9**, разрешение: **720p**, модель: **Wan 3.0**.
- Референсы, в этом порядке:

  - **@Image1**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-beru.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-beru.png`, 187333 байт, sha256 `75feac51ed049d51599a6aa0c254459788f1244bd3a7f780a63a0bac3e0afc42`)
    AUNT BERU individual appearance reference — design, face/mask, body and costume of this one character only.
  - **@Image2**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-luke.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-luke.png`, 234209 байт, sha256 `c7ae400985f78f637e4d693c265afaa1238eec15a371e686daca64811eb415a5`)
    LUKE SKYWALKER individual appearance reference — design, face/mask, body and costume of this one character only.
  - **@Image3**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-bantha.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-bantha.png`, 231903 байт, sha256 `31c3b417ec313c335338cf2c920e5a6ad325787a9d2f27916a055b64e87a4ec6`)
    BANTHA individual appearance reference — design, face/mask, body and costume of this one character only.
  - **@Image4**: `/workspace/ai-film-prompts/references/scenes/scene-90/S90G-domik-beru.png`
    (в репо: `references/scenes/scene-90/S90G-domik-beru.png`, 216954 байт, sha256 `67e4f6f1a966e587915e9c04544a1ff8adc6de37f71c8c3e1bc6bf23c09a5dc4`)
    staging still of subscene 90G ONLY — set, props, light and placement; not a literal first frame; faces come from the individual references.

### S90H-WAN30 — 90H · Twix: «Сделай паузу — скушай Twix» — Хан Соло после карбонита

- Промт (готовый текст): `/workspace/s90-launch-brief/prompts/S90H-WAN30.txt`
- Канонический SHA-256 промта: `c5ee19a7b23d57edb7420171f0a841dfdec3707f715d7d2bb1274a26e673aca7` (4972 символов).
- Запрос: `references/scenes/scene-90/launch/S90H-WAN30-request.json`
- Длительность: **30 с**, сторона: **16:9**, разрешение: **720p**, модель: **Wan 3.0**.
- Референсы, в этом порядке:

  - **@Image1**: `/workspace/ai-film-prompts/references/scenes/scene-10/S10-Image2-han-source.png`
    (в репо: `references/scenes/scene-10/S10-Image2-han-source.png`, 100973 байт, sha256 `3c11beef148b905050b4bc8a6aef808363959321130480cd6c8963bd20023296`)
    HAN SOLO individual appearance reference (the owner's Han from the Серёгиус scene-10 sheet) — design, face/mask, body and costume of this one character only.
  - **@Image2**: `/workspace/ai-film-prompts/references/scenes/scene-90/characters/S90-char-leia.png`
    (в репо: `references/scenes/scene-90/characters/S90-char-leia.png`, 210331 байт, sha256 `f482170f6127421a8ebeee87ef711dcc655372c6b380186e05e8298f779f143c`)
    PRINCESS LEIA individual appearance reference — design, face/mask, body and costume of this one character only.
  - **@Image3**: `/workspace/ai-film-prompts/references/scenes/scene-90/S90H-twix-han.png`
    (в репо: `references/scenes/scene-90/S90H-twix-han.png`, 205910 байт, sha256 `9826268e721a3e9290ad7c0017b4498c6974e719d7dee70bd4c146f2134865d0`)
    staging still of subscene 90H ONLY — set, props, light and placement; not a literal first frame; faces come from the individual references.

## Контекст, не для повторного Create

S90A–F уже ушли на доску 05.12.2026 23:44–23:50 МСК (Unlimited, 0 кредитов, Wan 3.0, 30 с, 16:9, 720p):

| Подсцена | task id | status на 06.12 ~10:05 МСК | имя |
|---|---|---|---|
| S90A-WAN30 | `ea7f9250a0aa4237a493dfb5fb4f7a7d` | **fail**, код 7000 IPInfringementSuspect, media[2] (reference_image, @Image3 штурмовик). Повторять нельзя (`automatic_retry: false`, правило 7000). | 261205_0001_video_edit_7239 |
| S90B-WAN30 | `4d8b0b33f1ce46598f4b33486c95efde` | **success**, 0 кредитов; ролик на Яндексе | 261205_0002_video_edit_5182 |
| S90C-WAN30 | `741d79c3554642ce99532de842ed057b` | **init** (в очереди Unlimited) | 261205_0003_video_edit_1564 |
| S90D-WAN30 | `d19ab72376bc441bb53e79bd511c71fd` | **init** | 261205_0004_video_edit_8557 |
| S90E-WAN30 | `adaa059e3d68496d91c851318d7fc6a9` | **init** | 261205_0005_video_edit_4167 |
| S90F-WAN30 | `4c719d7afb1c4dd6aaac4644c5b755f3` | **init** | 261205_0006_video_edit_3642 |
