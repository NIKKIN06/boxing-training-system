# Верифікація документації проти фактичної системи

| Поле | Значення |
|---|---|
| Статус | Актуальний на 01.12.2026: розбіжності Р-1…Р-4 і Q-1 закрито рішенням людини 30.11.2026 (див. розділ 4); пункти «не перевірено» (розділ 5) лишаються. Оцінку й рішення FINAL-GATE дає людина |
| Дата | 30.11.2026 |
| Етап | ЛР-6, етап 6, кроки 8, 9, 10 |
| Перевіряльник | Claude Sonnet 5.5 (`claude-sonnet-5-5`). Документацію писала інша модель (Claude Opus 5.5, етапи 7–8 журналу) |
| Перевірено | `README.md` і `docs/user-guide.md` на HEAD `cb14f6b` гілки `docs/lab6` |
| Середовище | Чисте `git clone` HEAD у тимчасовий каталог поза репозиторієм (scratchpad), Dart SDK 3.14.0, macOS (arm64). Усі команди виконано в клоні, `dart pub get` з нуля |
| Докази | `logs/app/control-lab6-docverify-*` (перелік — у розділі 5) |
| Розбіжності | **Не виправлялися** ні в документації, ні в коді; перелік і пропозиції — розділ 4 |

Підсумок: команди й твердження `README.md` збігаються з фактичною поведінкою (крок 8); усі 27 операцій, шляхи, коди помилок і поля документів існують у `spec/openapi.yaml` і в коді (крок 9); усі 10 сценаріїв посібника на чистій базі дали очікувані статуси й ключові поля (крок 10). Знайдено **1 розбіжність** (низька) і кілька пунктів «не перевірено» з причиною.

## 1. Крок 8 — команди й твердження README.md

Позначення: «збігається» / «не збігається» / «не перевірено». Запуски сервера виконувалися у фоні; сигнали надсилалися командами `kill -INT` / `kill -TERM` (інтерактивного терміналу в сесії немає).

| № | Що перевірялося (розділ README) | Команда | Фактичний результат | Висновок |
|---|---|---|---|---|
| 8.1 | Залежності: Dart SDK 3.14.0 | `dart --version`; `grep sdk: src/pubspec.yaml tests/pubspec.yaml` | SDK 3.14.0; в обох `pubspec.yaml` `sdk: 3.14.0` | збігається |
| 8.2 | Встановлення | `cd src && dart pub get` | `Got dependencies!`, код 0 | збігається |
| 8.3 | Встановлення | `cd tests && dart pub get` | `Got dependencies!`, код 0 | збігається |
| 8.4 | `pubspec.lock` і `database.g.dart` закомічені | `git ls-files \| grep -E "pubspec.lock\|database.g.dart"` | `src/pubspec.lock`, `tests/pubspec.lock`, `src/lib/src/data/database.g.dart` | збігається |
| 8.5 | Регенерація коду | `cd src && dart run build_runner build` | Код 0, `Built with build_runner/aot in 15s; wrote 73 outputs`; `git status --short` у клоні — порожній, `git diff --stat` — порожній, тобто `database.g.dart` не змінився | збігається |
| 8.6 | Запуск за замовчуванням | `cd src && dart run bin/server.dart` | Рядок `listening host=127.0.0.1 port=8080`; `GET /dictionaries/training-levels` → 200; `lsof` — слухає `127.0.0.1:8080` | збігається |
| 8.7 | Значення за замовчуванням (`--db`, `--catalog`, `--log-dir`, `--log-file`) | вивід 8.6 і `ls` | У журналі `database=.data/boxing_api.sqlite catalog=assets/catalog/test-catalog.json`; створено `src/.data/boxing_api.sqlite`; журнал `../logs/app/api-20261130-222116.log` (формат `api-YYYYMMDD-HHMMSS.log`, місцевий час: 22:21 при UTC 20:21 у записах) | збігається |
| 8.8 | Журнал пишеться у файл і в stdout | вивід 8.6 і вміст файла журналу | Ті самі рядки в stdout і в файлі | збігається |
| 8.9 | Зупинка SIGINT | `kill -INT` процесу сервера | `stopping signal=SIGINT`, `stopped`; `dart run` код 0; порт 8080 вільний | збігається |
| 8.10 | Зупинка `Ctrl+C` у терміналі | — | Інтерактивного терміналу немає, перевірено лише сигнал SIGINT (8.9) | не перевірено (причина: немає інтерактивного терміналу) |
| 8.11 | Зупинка SIGTERM | `kill -TERM` | `stopping signal=SIGTERM`; код 0; порт вільний | збігається |
| 8.12 | Приклад «з усіма параметрами» | `dart run bin/server.dart --port=8080 --db=.data/boxing_api.sqlite --catalog=assets/catalog/test-catalog.json --log-dir=../logs/app --log-file=api-manual.log` | Запущено; `GET /exercises` → 200, 7 вправ; журнал `../logs/app/api-manual.log` створено; «catalog up to date» (база з 8.6) | збігається |
| 8.13 | `--db=:memory:` | `--db=:memory: --port=0 --log-file=api-mem.log` | `database=memory`; порт 0 прийнято (система призначила 56852) | збігається (що дані не зберігаються після зупинки, окремо не перевірялося — не перевірено) |
| 8.14 | Повторений параметр — діє останній | `--db=:memory: --port=8099 --port=0` | Порт `56861` (випадковий, тобто діє `0`, не `8099`) | збігається |
| 8.15 | Невідомий параметр → `Invalid arguments`, код 64 | `--bogus=1` | `Invalid arguments: Unknown option (--bogus=1)`, код 64 | збігається |
| 8.16 | Аргумент не у форматі `--параметр=значення` → 64 | `positional`; `--port` | `Invalid arguments: Expected --option=value (…)`, код 64 (обидва) | збігається |
| 8.17 | Неприпустимий порт → 64 | `--port=abc`, `--port=70000`, `--port=-1` | `Invalid arguments: Invalid port (…)`, код 64 (усі три) | збігається |
| 8.18 | Хост не налаштовується | `--host=0.0.0.0` | `Invalid arguments: Unknown option (--host=0.0.0.0)`, код 64 | збігається |
| 8.19 | Змінних середовища немає | `grep -n "Platform.environment\|fromEnvironment" -r lib bin` | Збігів немає | збігається |
| 8.20 | Помилка запуску: ERROR у журналі, код 1 (каталог вправ) | `--catalog=nonexistent.json --db=:memory:` | `ERROR app: catalog initialization failed … PathNotFoundException`, `ERROR server: startup aborted`; код 1; запис є й у файлі журналу | збігається |
| 8.21 | Помилка запуску: код 1 (зайнятий порт) | порт 8077 зайнято `python3 -I` сокетом; `--port=8077` | `ERROR server: startup failed … SocketException`; код 1 | збігається (README згадує «зокрема ініціалізації каталогу»; зайнятий порт — інший випадок тієї ж поведінки) |
| 8.22 | Запуск тестів | `cd tests && dart test` | `00:14 +346: All tests passed!`, код 0. У збереженому виводі відфільтровано рядки журналу застосунку (`INFO/WARNING/ERROR`) | збігається |
| 8.23 | `tests/dart_test.yaml`: `concurrency: 1`; залежність `boxing_api` з `path: ../src` | `cat`, `grep` | `concurrency: 1`; `boxing_api: path: ../src` | збігається |
| 8.24 | Розділ «Документація»: шляхи існують; версія контракту 1.1.0 | `[ -e … ]`, `grep "^  version:" spec/openapi.yaml` | Усі 7 шляхів (`spec/openapi.yaml`, `docs/api-reference/code/index.html`, `docs/user-guide.md`, `spec/srs.md`, `spec/addenda/`, `spec/acceptance.feature`, `spec/traceability.md`) існують; `version: 1.1.0` | збігається |
| 8.25 | Розділ «Структура»: `spec`, `tests`, `src`, `docs`, `logs` | `[ -d … ]` | Усі п'ять каталогів існують | збігається |
| 8.26 | «Порт 4010 зайнятий проксі Prism» | — | Це пояснення вибору порту за замовчуванням; перевіряти нічим (Prism у цьому середовищі не запускався) | не перевірено (причина: Prism не запускався) |

## 2. Крок 9 — API-документація проти коду (скрипт)

Скрипт: `logs/app/control-lab6-docverify-verify-docs-script-20261130.py` (запуск `python3 -I`; `spec/openapi.yaml` перетворено на JSON засобом Ruby `YAML`, семантику не змінено). Вивід: `logs/app/control-lab6-docverify-api-check-20261130.log`. Підсумок скрипта: `failures = 0`; 187 перевірок «OK», 7 позначок «не код помилки» (див. нижче), 11 позначок «REVIEW» (пояснено нижче).

| № | Перевірка | Метод | Результат | Висновок |
|---|---|---|---|---|
| 9.1 | Кількість операцій `spec/openapi.yaml` = кількість реалізованих маршрутів | Підрахунок операцій у spec; підрахунок `route('МЕТОД','шлях','operationId')` у `routes.dart`; елементи const `operationIds` | **27 = 27 = 27**; без дублікатів | збігається |
| 9.2 | Множини (метод, шлях, operationId) у spec і в коді | Порівняння множин | Ідентичні (різниць немає в обидва боки) | збігається |
| 9.3 | Порядок `operationIds` у коді = порядок у spec | Порівняння списків | Збігається | збігається |
| 9.4 | `ErrorCode` у коді = `Error.code` у spec | Порівняння множин | 22 = 22, ідентичні | збігається |
| 9.5 | `operationId`, згадані в `README.md` | Витяг camelCase-токенів у зворотних лапках | README не називає жодної операції (посилається на `spec/openapi.yaml`) | збігається (нема що перевіряти) |
| 9.6 | `operationId`, згадані в `docs/user-guide.md` | Те саме | Згадано **27 з 27** операцій; усі існують у spec і в `operationIds` | збігається |
| 9.7 | Поля й параметри (camelCase), згадані в посібнику | Пошук серед ключів, імен параметрів і значень enum у spec | 22 токени (напр. `estimatedDurationSeconds`, `completedTrainingCount`, `dailyCounts`, `executedPlan`, `targetDuration`, `nameContains`, `videoUrl`) — усі знайдено | збігається |
| 9.8 | Інші ідентифікатори в зворотних лапках у посібнику (нижній регістр, з крапкою або дефісом: `items`, `stage`, `parameters.rounds`, `warm-up`, `level-beginner`, …) | Пошук серед ключів і значень enum у spec | 44 з 55 знайдено. 11 «REVIEW»: `test-1`, `ex-1`…`ex-4`, `ex-6`…`ex-9` — ідентифікатори тестового каталогу (існують у `src/assets/catalog/test-catalog.json`, підтверджено в кроці 10); `location` — HTTP-заголовок (у spec — `Location`); `null` — літерал JSON. Фактичні ознаки не розійшлися | збігається (11 пояснено, не розбіжності) |
| 9.9 | Шляхи й методи в посібнику | Витяг `МЕТОД /шлях` і `$B/шлях` з `curl`; шлях зіставляється з шаблоном spec, метод — зі spec і з маршрутами `routes.dart` | 30 перевірок (усі шляхи й пари метод + шлях, зокрема `PUT`/`DELETE /training-plans/{planId}`, `DELETE /current-session`, `PUT /exercises/{exerciseId}`) — усі є у spec і в маршрутах | збігається |
| 9.10 | Коди помилок у посібнику й README (UPPER_SNAKE) | Пошук у `Error.code` spec, `ErrorCode`, `PlanWarning.code`, `ErrorDetail.constraint` (приклади spec) і `Constraint` у коді | 30 кодів знайдено: усі 22 значення `Error.code`/`ErrorCode` згадано в посібнику й усі існують; ще 8 — `FILTER_MISMATCH` (`PlanWarning.code`) і 7 значень `constraint` (`MINIMUM`, `MIN_LENGTH`, `NOT_AFTER_TO`, `NOT_AFTER_TODAY`, `REQUIRED_WITH_FROM`, `TOTAL_GREATER_THAN_ZERO`, `WITHIN_VARIANT_RANGE`). 7 токенів — не коди: `HHMMSS`, `YYYYMMDD` (маска імені журналу), `DELETE` (HTTP-метод), `EX_ID`, `OPEN_ID` (змінні оболонки), `README`, `TEST` | збігається |
| 9.11 | Пари «HTTP-код + `code`» у таблицях помилок сценаріїв | Для кожного рядка перевірено, що пара є серед відповідей операцій сценарію у spec (з розгортанням `$ref` на `components/responses` і прикладів); для рядків з колонкою «Операція» — що пара є саме в цієї операції | 52 перевірки, усі збігаються (зокрема `409 NO_CURRENT_SESSION` для `completeTraining`, `404 NO_CURRENT_SESSION` для `abortCurrentSession`, `409 OPEN_PLAN_SOURCE_MISMATCH` для `overwriteTrainingPlan`) | збігається |
| 9.12 | Doc-коментарі «Throws [DomainError] …» → коди існують | Витяг абзаців від «Throws [DomainError]» до кінця абзацу в `src/**/*.dart` (без `*.g.dart`) | 28 коментарів (збігається з текстовим підрахунком 28), 62 згадки коду: 61 — у `ErrorCode`, 1 (`INVALID_JSON`, `body_reader.dart:24`) — у `Constraint`. Невідомих кодів немає | збігається |

Обмеження перевірки (не розбіжності): скрипт перевіряє, що позначення існують і що пари (HTTP-код, `code`) допустимі за контрактом; семантику кожного опису в посібнику перевірено фактичними запитами в кроці 10. Умови, за яких код повертається, у spec для частини операцій не конкретизовано (напр. `400` для `listExercises`).

## 3. Крок 10 — команди `docs/user-guide.md` на чистій базі

Умови: сервер із конфігурацією за замовчуванням, база `src/.data/boxing_api.sqlite` створена з нуля (каталог `.data` видалено перед запуском), тестовий каталог `test-1`, 30.11.2026 22:2x (місцевий час). Повний вивід кожного запиту — `logs/app/control-lab6-docverify-guide-run-20261130.log`. Журнали сервера — `…-guide-server-{1..5}-20261130.log`.

Примітки до методу: (а) команди з плейсхолдерами `<…>` виконано з підстановкою ідентифікаторів із відповідей (ідентифікатор брався з виводу попереднього запиту, не вигадувався); (б) до кожного запиту доданий `-i` для показу статусу й `location`; (в) понад команди посібника виконано запити на помилки з його таблиць — вони позначені «(помилка)»; (г) перший прогін сценаріїв 1–3 було зіпсовано помилкою перенаправлення виводу в самого агента (вивід втрачено, база мала одну зайву вправу): сервер зупинено, базу видалено, прогін виконано заново з чистого стану — у доказах лише повторний прогін.

### Сценарій 1. Каталог із фільтром (`listExercises`)

| № | Запит | Фактично | Очікується за посібником | Результат |
|---|---|---|---|---|
| 10.1.1 | `GET /dictionaries/training-levels` (§1.4, `getDictionary`) | 200; `{"dictionary":"training-levels","values":[{"id":"level-beginner",…},…]}` (3 значення) | Довідник; значення `level-beginner` | збігається |
| 10.1.2 | `GET /exercises` | 200, `{"items":[…]}`, 7 вправ: `ex-1`, `ex-2`, `ex-3`, `ex-4`, `ex-6`, `ex-7`, `ex-8`; у кожної `id`, `name`, `type`, `origin`; `ex-9` відсутня | 200; усі незастарілі (7); `id`, `name`, `type`, `origin`; початкові вправи як у §1.2 | збігається |
| 10.1.3 | `GET /exercises?stage=warm-up&level=level-beginner` | 200; `ex-1`, `ex-3`, `ex-8` | 200; `ex-1`, `ex-3`, `ex-8` | збігається |
| 10.1.4 | `level=level-unknown` (помилка) | 422 `UNKNOWN_DICTIONARY_VALUE`, `details: [{field: level, constraint: DICTIONARY_VALUE}]` | 422 `UNKNOWN_DICTIONARY_VALUE`; `details` вказує поле | збігається |
| 10.1.5 | `400 BAD_REQUEST` для `listExercises` | Не відтворено: умова, за якої `listExercises` повертає 400, у посібнику й у spec не названа | «Некоректний запит» | не перевірено (причина: умова не задана) |

### Сценарій 2. Пошук за назвою (`listExercises`, `nameContains`)

| № | Запит | Фактично | Очікується | Результат |
|---|---|---|---|---|
| 10.2.1 | `nameContains=удар` | 200; `ex-6` «[TEST] Прямий удар» | 200; `ex-6` | збігається |
| 10.2.2 | `nameContains=удар&type=single-punch` | 200; `ex-6` | Поєднання з фільтром | збігається |
| 10.2.3 | `nameContains= УДАР ` (верхній регістр, пробіли) | 200; `ex-6` | Регістр не враховується, пробіли відкидаються | збігається |
| 10.2.4 | `nameContains=   ` (лише пробіли) | 200; увесь каталог (7) | Повертається весь каталог | збігається |
| 10.2.5 | `nameContains=Застарі` (назва застарілої `ex-9`) | 200, `{"items":[]}`; `GET /exercises/ex-9` → 200 (вправа читається за id) | Застарілі вправи не знаходяться; «немає збігів» — `{"items":[]}` | збігається |
| 10.2.6 | `nameContains=скакал` (після сценарію 3) | 200; власна вправа `custom-…` «Стрибки на скакалці» | Власні вправи знаходяться | збігається |

### Сценарій 3. Власна вправа (`createExercise`, `getExercise`)

| № | Запит | Фактично | Очікується | Результат |
|---|---|---|---|---|
| 10.3.1 | `POST /exercises` (тіло з посібника) | 201; `location: /exercises/custom-04cf…`; `origin: "custom"`, `deprecated: false`, `variants[0].id = var-3560…`; введені дані збережено | 201, `location: /exercises/custom-…`, `origin: custom`, `deprecated: false`, `var-…` | збігається |
| 10.3.2 | `GET /exercises/$EX_ID` | 200, ті самі дані | 200 з тими самими даними | збігається |
| 10.3.3 | Порожня назва (помилка) | 422 `VALIDATION_FAILED`, `details: [{field: name, constraint: MIN_LENGTH}]` | 422 `VALIDATION_FAILED`, `name` / `MIN_LENGTH` | збігається |
| 10.3.4 | Некоректний JSON (помилка) | 400 `BAD_REQUEST`, `details: [{field: body, constraint: INVALID_JSON}]` | 400 `BAD_REQUEST` | збігається |
| 10.3.5 | `GET /exercises/no-such-id` (помилка) | 404 `NOT_FOUND` | 404 `NOT_FOUND` | збігається |
| 10.3.6 | `PUT /exercises/ex-1` (`updateExercise` для початкової вправи) | 403 `INITIAL_EXERCISE_READ_ONLY` | `403 INITIAL_EXERCISE_READ_ONLY` | збігається |
| 10.3.7 | Збереження власної вправи після перезапуску сервера | Після зупинки й повторного запуску `GET /exercises/$EX_ID` → 200, `origin: custom`; вправа в переліку | Вправа зберігається після перезапуску | збігається |

### Сценарій 4. Формування плану (`generatePlan`, `getOpenPlan`)

| № | Запит | Фактично | Очікується | Результат |
|---|---|---|---|---|
| 10.4.1 | `POST /plan-generations` (1 год, початківець, техніка, мішок, середня інтенсивність) | 201; `open-b1de…`; `targetDurationSeconds: 3600`; `durationTolerance: {minSeconds: 3240, maxSeconds: 3960}`; 3 етапи (`warm-up`, `main`, `cool-down`) по 1 елементу; `estimatedDurationSeconds: 3240`; `name: null`, `sourcePlanId: null`; `warnings: []` | 201; `3600`, допуск ±10 % (3240–3960), три етапи, `estimatedDurationSeconds`, `name: null`, `sourcePlanId: null`; на тестовому каталозі нижня межа допуску (54 хв на 60) | збігається (3240 с = 54 хв) |
| 10.4.2 | `GET /open-plans/$OPEN_ID` | 200, той самий план | 200 той самий план | збігається |
| 10.4.3 | Ціль 0 год 0 хв (помилка) | 422 `VALIDATION_FAILED`, `{field: targetDuration, constraint: TOTAL_GREATER_THAN_ZERO}` | 422 `VALIDATION_FAILED`; `targetDuration` / `TOTAL_GREATER_THAN_ZERO` | збігається |
| 10.4.4 | Некоректний JSON (помилка) | 400 `BAD_REQUEST` | 400 `BAD_REQUEST` | збігається |
| 10.4.5 | Ціль 1 хв (помилка, спроба отримати «неможливо») | 422 `PLAN_GENERATION_IMPOSSIBLE`, `reasons: [{code: MIN_VOLUME_ABOVE_UPPER_BOUND}]` | 422 `PLAN_GENERATION_IMPOSSIBLE`; причини у відповіді | збігається |
| 10.4.6 | `503 GENERATION_SEARCH_LIMIT_REACHED`, `500 GENERATION_FAILED` | Не відтворювалися: потрібні технічний ліміт часу пошуку й збій генератора | 503 / 500 за таблицею | не перевірено (причина: потрібне втручання в систему; покриваються автотестами) |

### Сценарій 5. Ручне редагування (`addOpenPlanItem`, `updateOpenPlanItem`; також `deleteOpenPlanItem`)

| № | Запит | Фактично | Очікується | Результат |
|---|---|---|---|---|
| 10.5.1 | `POST /open-plans/$OPEN_ID/items` (власна вправа в `warm-up`, `rounds 2`) | 201; `location: /open-plans/open-b1de…/items/item-43e3…`; елемент у `warm-up` з `position: 1` (останній); план `estimatedDurationSeconds: 3540`; `warnings: [{code: FILTER_MISMATCH, itemId: item-43e3…, attribute: availableEquipment}]` | 201, `location …/items/item-…`; елемент останній в етапі; тривалість перерахована; `FILTER_MISMATCH` (потрібна скакалка, доступний лише мішок), додавання не заборонено | збігається |
| 10.5.2 | `PATCH …/items/$ITEM_ID` `{"parameters":{"rounds":4}}` | 200; `rounds: 4`; тривалість елемента 300 → 660 с, плану 3540 → 3900; інші елементи без змін (1980 і 330 с) | 200; тривалість елемента й плану перераховується, інші не змінюються | збігається |
| 10.5.3 | `rounds: 9` (помилка) | 422 `VALIDATION_FAILED`, `{field: parameters.rounds, constraint: WITHIN_VARIANT_RANGE}` | 422; `parameters.rounds` / `WITHIN_VARIANT_RANGE` | збігається |
| 10.5.4 | Некоректний JSON; неіснуючі відкритий план і елемент (помилки) | 400 `BAD_REQUEST`; 404 `NOT_FOUND`; 404 `NOT_FOUND` | 400; 404; 404 | збігається |
| 10.5.5 | Невідома вправа; варіант іншої вправи; застаріла `ex-9` (помилки) | 422 `EXERCISE_NOT_FOUND`; 422 `VARIANT_NOT_FOUND`; 422 `EXERCISE_DEPRECATED` | 422 тих самих кодів | збігається |
| 10.5.6 | `DELETE /open-plans/{id}/items/{itemId}` (`deleteOpenPlanItem`, згадано в посібнику без команди) | 200, відкритий план без елемента (4 елементи видалено по черзі; етапи порожні, `warnings`: 3 × `STAGE_EMPTY`, `DURATION_OUT_OF_TOLERANCE`) | Операція згадана як «також» | збігається (опис відповіді в посібнику відсутній — див. Р-3) |

### Сценарій 6. Збереження й повторне відкриття (`renameOpenPlan`, `saveNewTrainingPlan`, `listTrainingPlans`, `getTrainingPlan`, `openSavedPlan`; також `overwriteTrainingPlan`, `deleteTrainingPlan`)

| № | Запит | Фактично | Очікується | Результат |
|---|---|---|---|---|
| 10.6.1 | `GET /training-plans` до збереження | 200, `{"items":[]}` | Порожній перелік — `{"items":[]}` | збігається |
| 10.6.2 | `PATCH /open-plans/$OPEN_ID` `{"name":"Мій план на годину"}` | 200; `name` змінено | 200, `name` змінено | збігається |
| 10.6.3 | `POST /training-plans` `{"openPlanId":…}` | 201; `plan-cb06…`; `name`, `modifiedAt`, `generationParameters`, ті самі 4 елементи (зі ручним елементом і `warnings: FILTER_MISMATCH` — збереження не заблоковано) | 201; `plan-…`; назва, `modifiedAt`, параметри формування, ті самі етапи й елементи; попередження не блокують | збігається |
| 10.6.4 | Збереження без назви (другий відкритий план) | 201; `name: "План від 30.11.2026 22:25"` (місцевий час: 22:25) | Назва «План від ДД.ММ.РРРР ГГ:ХХ» | збігається |
| 10.6.5 | `GET /training-plans` | 200; записи `id`, `name`, `modifiedAt`; при двох планах новіший першим | Записи `id`, `name`, `modifiedAt`, новіші першими | збігається |
| 10.6.6 | `GET /training-plans/$PLAN_ID` | 200; той самий план, 4 елементи | 200 | збігається |
| 10.6.7 | `POST /open-plans` `{"sourcePlanId":…}` (`openSavedPlan`) | 201; новий `open-9dd6…` ≠ попереднього; `sourcePlanId = plan-cb06…`; та сама назва й ті самі елементи | 201; новий `id`, `sourcePlanId` = id збереженого, та сама назва й елементи | збігається |
| 10.6.8 | `POST /training-plans` для вже збереженого відкритого плану (помилка) | 409 `OPEN_PLAN_ALREADY_SAVED` (для `open-b1de…` і для `open-9dd6…`) | 409 `OPEN_PLAN_ALREADY_SAVED` | збігається |
| 10.6.9 | `PATCH` назви `open-9dd6…`, потім `PUT /training-plans/$PLAN_ID` `{"openPlanId":…}` (`overwriteTrainingPlan`) | 200; збережений план має нову назву «Мій план на годину (ред.)», `modifiedAt` оновлено; `id` той самий; у переліку один запис | «Зміни … записуються поверх збереженого» (опис без очікуваного статусу) | збігається (статус 200 у посібнику не вказано — див. Р-3) |
| 10.6.10 | `PUT` з відкритим планом іншого збереженого плану (помилка) | 409 `OPEN_PLAN_SOURCE_MISMATCH` | 409 `OPEN_PLAN_SOURCE_MISMATCH` | збігається |
| 10.6.11 | `PUT`: відкритий план без елементів | 422 `PLAN_EMPTY` | 422 `PLAN_EMPTY` | збігається |
| 10.6.12 | `PUT` до неіснуючого збереженого плану; з неіснуючим відкритим (помилки) | 404 `NOT_FOUND`; 422 `OPEN_PLAN_NOT_FOUND` | `404 NOT_FOUND` (перезапис); `422 OPEN_PLAN_NOT_FOUND` (перезапис) | збігається |
| 10.6.13 | `DELETE /training-plans/{planId}` (`deleteTrainingPlan`) | 204 без тіла; `GET` цього плану → 404 `NOT_FOUND`; повторний `DELETE` → 404 `NOT_FOUND`; у переліку лишився один план | «відповідь `204`»; 404 для неіснуючого | збігається |
| 10.6.14 | `POST /open-plans` з неіснуючим `sourcePlanId`; `GET /training-plans/plan-nope`; `PATCH /open-plans/open-nope`; `POST /training-plans` з `open-nope` (помилки) | 422 `PLAN_NOT_FOUND`; 404 `NOT_FOUND`; 404 `NOT_FOUND`; 422 `OPEN_PLAN_NOT_FOUND` | Відповідні рядки таблиці | збігається |
| 10.6.15 | Після перезапуску сервера | `GET /training-plans` — збережений план на місці; `GET /open-plans/$OPEN_ID` → 404 `NOT_FOUND`; `GET /current-session` → 404 `NO_CURRENT_SESSION`; `POST /training-plans` з `$OPEN_ID` → 422 `OPEN_PLAN_NOT_FOUND`; `POST /current-session` з `$OPEN2_ID` → 422 `OPEN_PLAN_NOT_FOUND`; `POST /open-plans` зі збереженого → 201 | Збережений план і власні вправи на місці; відкритий план — `404 NOT_FOUND`; заняття немає — `404 NO_CURRENT_SESSION` | збігається |
| 10.6.16 | `500 STORAGE_WRITE_FAILED` (збереження, перезапис, видалення) | Не відтворювалося: потрібен збій запису | 500 | не перевірено (причина: потрібне втручання в систему; покриваються автотестами) |

### Сценарій 7. Початок заняття (`startCurrentSession`, `getCurrentSession`)

| № | Запит | Фактично | Очікується | Результат |
|---|---|---|---|---|
| 10.7.1 | `GET /current-session` до початку | 404 `NO_CURRENT_SESSION` | 404 `NO_CURRENT_SESSION` | збігається |
| 10.7.2 | `POST /current-session` `{"openPlanId":"$OPEN2_ID"}` | 201; `location: /current-session`; `startedAt: 2026-11-30T20:25:44.160904Z` (UTC, `Z`); `localStartDate: 2026-11-30` (= сьогоднішня локальна дата); `executedPlan` — копія відкритого плану (4 елементи) | 201, `location: /current-session`; `startedAt` UTC із `Z`; `localStartDate` — сьогодні; `executedPlan` — копія | збігається |
| 10.7.3 | `GET /current-session` | 200, ті самі дані | 200 | збігається |
| 10.7.4 | Збережений план після початку заняття | `name` і `modifiedAt` без змін | «початок заняття не зберігає план» | збігається |
| 10.7.5 | Повторний `POST /current-session` (помилка) | 409 `SESSION_ALREADY_ACTIVE`; наявне заняття лишилося (`GET` → 200) | 409 `SESSION_ALREADY_ACTIVE`; наявне не змінюється | збігається |
| 10.7.6 | Порожній відкритий план; неіснуючий відкритий план (помилки) | 422 `PLAN_EMPTY`; 422 `OPEN_PLAN_NOT_FOUND` | 422 тих самих кодів | збігається |

### Сценарій 8. Завершення або припинення (`updateExecutedPlanItem`, `completeTraining`, `abortCurrentSession`; також `deleteExecutedPlanItem`)

| № | Запит | Фактично | Очікується | Результат |
|---|---|---|---|---|
| 10.8.1 | `PATCH /current-session/executed-plan/items/$EXEC_ITEM_ID` `rounds: 6` (максимум варіанта — 5) | 200; `rounds: 6` (понад максимум — прийнято); у збереженому й відкритому плані `rounds` лишилося `4` | 200; значення може перевищувати максимум (D-19); збережений план не змінюється | збігається |
| 10.8.2 | `rounds: 0` (помилка) | 422 `VALIDATION_FAILED`, `{field: parameters.rounds, constraint: MINIMUM}` | 422; `parameters.rounds` / `MINIMUM` | збігається |
| 10.8.3 | Неіснуючий елемент (помилка) | 404 `NOT_FOUND` | 404 `NOT_FOUND` | збігається |
| 10.8.4 | `DELETE /current-session` (`abortCurrentSession`) | 204 без тіла; `GET /current-session` → 404; `GET /completed-trainings` → `{"items":[]}`; `GET /analytics` → `completedTrainingCount: 0` | 204 без тіла; запис в історії не створюється; аналітика не змінюється; API не запитує підтвердження | збігається |
| 10.8.5 | Повторний `DELETE /current-session` (помилка) | 404 `NO_CURRENT_SESSION` | `404 NO_CURRENT_SESSION` для `abortCurrentSession` | збігається |
| 10.8.6 | Новий `POST /current-session`; `PATCH` `rounds: 6`; `DELETE …/executed-plan/items/{itemId}` (`deleteExecutedPlanItem`) | Заняття 201; `rounds` 6; повторне видалення вже видаленого елемента → 404 `NOT_FOUND` (статус першого видалення в цьому прогоні не зафіксовано; у частині C кроку видалення елементів → 200) | Операція згадана як «також»; `404 NOT_FOUND` для відсутнього елемента | збігається |
| 10.8.7 | `POST /completed-trainings` `{"note":"Було важко, але зробив усе."}` | 201; `location: /completed-trainings/training-2907…`; `id training-…`; `note` збережено; `startedAt`, `localStartDate`; виконаний план з фактичними значеннями (`rounds: 6`, 3 елементи — без видаленого) | 201; `training-…`, `note`, `startedAt`, `localStartDate`, виконаний план із фактичними значеннями | збігається |
| 10.8.8 | Після завершення: `GET /current-session`; повторний `POST /completed-trainings` | 404 `NO_CURRENT_SESSION`; 409 `NO_CURRENT_SESSION` (дубліката немає) | Поточного заняття немає; `409 NO_CURRENT_SESSION` при повторному запиті | збігається |
| 10.8.9 | `POST /completed-trainings` без заняття (помилка) | 409 `NO_CURRENT_SESSION` | 409 `NO_CURRENT_SESSION` | збігається |
| 10.8.10 | Завершення з порожнім виконаним планом | 422 `EXECUTED_PLAN_EMPTY`; заняття лишилось поточним (`GET` → 200); `DELETE /current-session` для порожнього плану → 204 | 422 `EXECUTED_PLAN_EMPTY`; заняття залишається поточним | збігається |
| 10.8.11 | Завершення без тіла (`POST /completed-trainings` без `-d`); некоректний JSON | 201, `note: null`; 400 `BAD_REQUEST` | «тіло необов'язкове», `note` (або `null`); 400 для некоректного JSON | збігається |
| 10.8.12 | `500 STORAGE_WRITE_FAILED` для `completeTraining` | Не відтворювалося | 500; заняття лишається поточним | не перевірено (причина: потрібне втручання в систему; покриваються автотестами) |

### Сценарій 9. Історія (`listCompletedTrainings`, `getCompletedTraining`)

| № | Запит | Фактично | Очікується | Результат |
|---|---|---|---|---|
| 10.9.1 | `GET /completed-trainings` | 200; записи `id`, `startedAt`; при двох записах новіший першим | 200, записи `id`, `startedAt`, новіші першими | збігається |
| 10.9.2 | `GET /completed-trainings/$TRAINING_ID` | 200; `id`, `note`, `startedAt`, `localStartDate`, `executedPlan` з фактичними значеннями | 200: `note`, `startedAt`, `localStartDate`, виконаний план із фактичними значеннями | збігається |
| 10.9.3 | `GET /completed-trainings/training-nope` (помилка) | 404 `NOT_FOUND` | 404 `NOT_FOUND` | збігається |
| 10.9.4 | `PUT`, `PATCH`, `DELETE /completed-trainings/{id}` | 404 (маршрутів немає) | «операцій редагування й видалення немає» | збігається |

### Сценарій 10. Аналітика (`getAnalytics`)

| № | Запит | Фактично | Очікується | Результат |
|---|---|---|---|---|
| 10.10.1 | `GET /analytics` | 200; `period: {from: 2026-11-01, to: 2026-11-30}`; `completedTrainingCount: 1`; `dailyCounts` — 30 записів (кожен день періоду, дні без занять — `count: 0`; для `2026-11-30` — `count: 1`); `exerciseFrequencies` з `trainingCount` | 200; `period`, `completedTrainingCount`, `dailyCounts` для кожного дня (дні без занять — 0), `exerciseFrequencies`; за замовчуванням «сьогодні й 29 попередніх днів» | збігається (1–30 листопада = 30 днів: сьогодні і 29 попередніх) |
| 10.10.2 | `GET /analytics?from=2026-11-30&to=2026-11-30` | 200; `period` з однієї дати; `completedTrainingCount: 1`; `dailyCounts` — 1 запис; `exerciseFrequencies` — 3 вправи, `trainingCount: 1` | 200; вибраний період | збігається |
| 10.10.3 | Припинене заняття (10.8.4) | До завершення `completedTrainingCount: 0` — припинене не враховано; після двох завершених тренувань — `2`, `exerciseFrequencies` відповідає виконаним планам | «Враховуються лише завершені тренування; припинені не враховуються» | збігається |
| 10.10.4 | `from=2026-11-20&to=2026-11-10` (помилка) | 422 `INVALID_PERIOD`, `{field: from, constraint: NOT_AFTER_TO}` | 422 `INVALID_PERIOD`; `from` / `NOT_AFTER_TO` | збігається |
| 10.10.5 | Лише `from=2026-11-20` (помилка) | 422 `INVALID_PERIOD`, `{field: to, constraint: REQUIRED_WITH_FROM}` | 422 `INVALID_PERIOD`; `to` / `REQUIRED_WITH_FROM` | збігається |
| 10.10.6 | Лише `to=2026-11-20` (помилка) | 422 `INVALID_PERIOD`, `{field: from, constraint: REQUIRED}` | «задано лише одну дату (`to` / `REQUIRED_WITH_FROM`)» | **не збігається** (див. Р-1) |
| 10.10.7 | `to=2026-12-31` (майбутнє; помилка) | 422 `END_DATE_IN_FUTURE`, `{field: to, constraint: NOT_AFTER_TODAY}` | 422 `END_DATE_IN_FUTURE`; `to` / `NOT_AFTER_TODAY` | збігається |
| 10.10.8 | `from=garbage&to=2026-11-20` (помилка) | 400 `BAD_REQUEST` (без `details`) | 400 `BAD_REQUEST`, «некоректний запит» | збігається |

### Підсумок кроку 10

Усі 27 операцій контракту, названі в посібнику, виконано хоча б один раз із очікуваним статусом (зокрема `abortCurrentSession` — 10.8.4, `overwriteTrainingPlan` — 10.6.9, `deleteTrainingPlan` — 10.6.13). Назви операцій і полів у посібнику збігаються з фактичними (крок 9, п. 9.6–9.9; відповіді кроку 10). Аналіз журналів сервера: `…-guide-server-1-…` — 181 INFO, 48 WARNING, 0 ERROR; `…-2-…` — 17 / 4 / 0; `…-3-…` — 19 / 0 / 0; `…-4-…` — 7 / 0 / 0; `…-5-…` — 0 ERROR. Усі WARNING — `domain error` із кодом і статусом, що збігаються з відповідями (напр. `operationId=getCurrentSession code=NO_CURRENT_SESSION status=404`); ERROR немає, винятків немає. Кожен очікуваний у цьому кроці помилковий запит відображений як WARNING із тим самим кодом.

## 4. Розбіжності й пропозиції

Нічого не виправлено. Рішення — за людиною.

| ID | Де | Що розходиться | Серйозність | Пропозиція |
|---|---|---|---|---|
| Р-1 | `docs/user-guide.md`, сценарій 10, таблиця помилок, рядок `422 INVALID_PERIOD` | У посібнику: «задано лише одну дату (`to` / `REQUIRED_WITH_FROM`)». Фактично: лише `from` → `details: [{field: to, constraint: REQUIRED_WITH_FROM}]` (збігається з прикладом `ErrorInvalidPeriodOnlyOne` у spec); лише `to` → `details: [{field: from, constraint: REQUIRED}]` (10.10.6). Контракт приклад для «лише `to`» не містить | Низька (код і HTTP-статус збігаються; відрізняється лише `details` для одного з двох випадків) | Змінити формулювання на «задано лише `from` (`to` / `REQUIRED_WITH_FROM`) або лише `to` (`from` / `REQUIRED`)» **або** прибрати конкретні `details` з цього рядка. Другий варіант безпечніший, бо контракт значення для «лише `to`» не фіксує (див. питання Q-1) |
| Р-2 | `docs/user-guide.md`, шапка | Статус «Чернетка» і рядок «На цьому етапі команди не виконувалися; фактична перевірка — ЛР-6, кроки 8 і 10» застаріли після виконання кроку 10. `README.md` статусу не має | Низька (формальна) | Після рішення людини про прийняття змінити статус і рядок «Перевірка команд» на «Перевірено 30.11.2026, `docs/doc-verification.md`»; пункти «не перевірено» залишити з причинами (розділ 5) |
| Р-3 | `docs/user-guide.md`, сценарії 5 і 6, «також»-операції | Для `deleteOpenPlanItem` і `overwriteTrainingPlan` посібник не вказує очікуваний статус і тіло відповіді (фактично: `deleteOpenPlanItem` → 200 з відкритим планом; `overwriteTrainingPlan` → 200 зі збереженим планом, `modifiedAt` оновлено). Для `deleteTrainingPlan` — вказано 204 (збігається) | Низька (не розбіжність: відсутня інформація) | Додати по одному реченню: «`deleteOpenPlanItem` — `200`, повертає відкритий план; `overwriteTrainingPlan` — `200`, повертає збережений план». Перед цим звірити з `spec/openapi.yaml` |
| Р-4 | `docs/user-guide.md`, §3 (плейсхолдери) | Команди містять `export EX_ID=<id вправи з відповіді>` тощо: вони не виконуються дослівно; ідентифікатори доводиться витягувати вручну | Інформаційна | За бажанням додати приклад витягу (`… \| jq -r .id`), де `jq` необов'язковий (посібник уже згадує `jq` у §1.3) |

### Рішення людини (30.11.2026) і статус розбіжностей

| ID | Статус | Рішення | Внесено в `docs/user-guide.md` |
|---|---|---|---|
| Р-1 | Закрито | Виправити за фактичною поведінкою: лише `from` → `to` / `REQUIRED_WITH_FROM`; лише `to` → `from` / `REQUIRED` | Сценарій 10, рядок `422 INVALID_PERIOD` |
| Р-2 | Закрито | Статус «Перевірено 30.11.2026, `docs/doc-verification.md`»; прибрати примітки «команди не виконувалися» і «в ЛР-5 не виконувалися» | Шапка; сценарії 6 і 8 |
| Р-3 | Закрито | Дописати статус і тіло відповіді за кроком 10 | Сценарій 5: `deleteOpenPlanItem` → `200`, відкритий план; сценарій 6: `overwriteTrainingPlan` → `200`, збережений план |
| Р-4 | Закрито | Додати одне речення про `<…>`; команди не переписувати | §1.3 |
| Q-1 | Закрито без змін `spec/` | ADD-002 D-35 вимагає лише `422 INVALID_PERIOD`, `details` не регламентує; фактична поведінка відповідає D-35 | — |

Пункти «не перевірено» (розділ 5) лишаються «не перевірено» з указаними причинами.

### Питання до специфікації (до рішення людини; Q-1 закрито — див. вище)

- **Q-1.** `spec/openapi.yaml` містить приклад `INVALID_PERIOD` лише для випадку «задано лише одну дату» з `{field: to, constraint: REQUIRED_WITH_FROM}`. Реалізація для «лише `to`» повертає `{field: from, constraint: REQUIRED}`. Чи є це очікуваною поведінкою (D-35), чи контракт має симетричний приклад? Агент нічого не змінював.

### Спостереження поза документацією (не розбіжності)

- Рядок стану HTTP у відповідях з нестандартним статусом має вигляд `HTTP/1.1 422 Status 422` (шаблонна reason-phrase); у README і посібнику цього тексту немає, код статусу правильний.
- Ідентифікатори елементів плану (`item-…`) зберігаються при збереженні плану, повторному відкритті й початку заняття; тому `EXEC_ITEM_ID` у сценарії 7 збігається з `ITEM_ID` у сценарії 5. Посібник каже взяти його з `executedPlan`, що теж правильно.

## 5. Що не перевірено

| Пункт | Причина |
|---|---|
| `Ctrl+C` у терміналі (8.10) | Немає інтерактивного терміналу; перевірено сигнал SIGINT командою `kill -INT` (8.9) |
| Що `--db=:memory:` не зберігає дані після зупинки (8.13) | Окремо не перевірялося |
| Пояснення про порт 4010 і Prism (8.26) | Prism у цьому середовищі не запускався |
| `400 BAD_REQUEST` для `listExercises` (10.1.5) | Умова не названа ні в посібнику, ні в spec |
| `503 GENERATION_SEARCH_LIMIT_REACHED`, `500 GENERATION_FAILED`, `500 STORAGE_WRITE_FAILED` (10.4.6, 10.6.16, 10.8.12) | Потрібне втручання в систему (збій запису, ліміт пошуку); покриваються автотестами |
| Перевірка `dart doc` посилань у неекспортованих файлах | Поза обсягом кроків 8–10 (рішення людини 30.11.2026, журнал, етап 7) |

## 6. Докази (`logs/app/`)

| Файл | Зміст |
|---|---|
| `control-lab6-docverify-install-src-20261130.log`, `…-install-tests-…` | Крок 8: `dart pub get` |
| `control-lab6-docverify-build-runner-20261130.log` | Крок 8: `build_runner build`, `git status`, `git diff --stat` |
| `control-lab6-docverify-run-default-20261130.log` | Крок 8: запуск за замовчуванням, SIGINT |
| `control-lab6-docverify-run-allparams-20261130.log` | Крок 8: приклад з усіма параметрами, SIGTERM, `--db=:memory:` |
| `control-lab6-docverify-invalid-args-20261130.log` | Крок 8: код 64 |
| `control-lab6-docverify-config-claims-20261130.log` | Крок 8: код 1, повторений параметр, зайнятий порт, пошук змінних середовища |
| `control-lab6-docverify-readme-facts-20261130.log` | Крок 8: `pubspec`, шляхи, `--host`, значення за замовчуванням |
| `control-lab6-docverify-tests-20261130.log` | Крок 8: `dart test` (без рядків журналу застосунку) |
| `control-lab6-docverify-verify-docs-script-20261130.py`, `…-api-check-20261130.log` | Крок 9: скрипт і його вивід |
| `control-lab6-docverify-guide-run-20261130.log` | Крок 10: усі запити й відповіді |
| `control-lab6-docverify-guide-server-{1..5}-20261130.log` | Крок 10: журнали сервера |
