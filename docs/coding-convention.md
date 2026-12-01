# Coding Convention

**Статус:** Актуальний на 01.12.2026 (ЛР-6, етап 1; рішення щодо лінтера й форматування та щодо розбіжностей глосарію ухвалено людиною 30.11.2026)
**Дата створення:** 30.11.2026
**Підготував:** кодинговий агент (Claude Code)
**Джерела:** рішення людини (ЛР-6, етап 1); `src/analysis_options.yaml`, `tests/analysis_options.yaml`; `src/pubspec.yaml`, `tests/pubspec.yaml`; `spec/srs.md` §3 (глосарій), §4.3–§4.4, §9.1 (CON-003); `spec/openapi.yaml` 1.1.0; контрольні логи `logs/app/control-lab6-*-20261130.*`; `logs/agent-session-lab6.md`

## 1. Обрана конвенція

**Effective Dart** — https://dart.dev/effective-dart. Застосовуються розділи:

| Розділ | Посилання |
|---|---|
| Style | https://dart.dev/effective-dart/style |
| Documentation | https://dart.dev/effective-dart/documentation |
| Usage | https://dart.dev/effective-dart/usage |
| Design | https://dart.dev/effective-dart/design |

Форматування — виключно `dart format` (стиль визначається версією мови з `environment.sdk` у `pubspec.yaml`, SDK 3.14.0).

**Обсяг:** `src/` (`bin/`, `lib/`) і `tests/` (`test/`, `tool/`). Не входять згенеровані `*.g.dart` (наразі `src/lib/src/data/database.g.dart`; у `src/analysis_options.yaml` виключено з аналізу).

## 2. Інструменти

| Інструмент | Команда (у `src/` і в `tests/`) | Призначення |
|---|---|---|
| Статичний аналіз | `dart analyze --fatal-infos` | analyzer і лінтер; info-зауваження вважаються помилками |
| Перевірка форматування | `dart format --output=none --set-exit-if-changed .` | код 1, якщо файл відформатовано не за стилем |
| Застосування форматування | `dart format .` | змінює файли |

## 3. Набір правил

Однаковий у `src/analysis_options.yaml` і `tests/analysis_options.yaml` (окрім `exclude` для `*.g.dart` у `src/`):

1. `include: package:lints/recommended.yaml` — офіційний набір, пакет `lints: 6.1.0` у `dev_dependencies` обох `pubspec.yaml` (точна версія, без `^`; `pubspec.lock` закомічено, CON-003). До 30.11.2026 набір не підключався.
2. Analyzer: `strict-casts`, `strict-inference`, `strict-raw-types`.
3. Додаткові правила проєкту (залишаються): `always_declare_return_types`, `avoid_dynamic_calls`, `avoid_print`, `directives_ordering`, `prefer_final_fields`, `prefer_final_locals`, `prefer_single_quotes`, `unawaited_futures`.

## 4. Результати «до» (30.11.2026, до змін)

Лише перевірка, файли не змінювалися.

| Перевірка | Каталог | Результат | Лог |
|---|---|---|---|
| `dart analyze --fatal-infos` | `src/` | No issues found, код 0 | `logs/app/control-lab6-analyze-before-src-20261130.log` |
| `dart analyze --fatal-infos` | `tests/` | No issues found, код 0 | `logs/app/control-lab6-analyze-before-tests-20261130.log` |
| `dart format --output=none --set-exit-if-changed .` | `src/` | 15 із 38 файлів потребують змін, код 1 | `logs/app/control-lab6-format-before-src-20261130.log` |
| `dart format --output=none --set-exit-if-changed .` | `tests/` | 23 із 25 файлів потребують змін, код 1 | `logs/app/control-lab6-format-before-tests-20261130.log` |

Висновок: 8 наявних правил не виявляли відхилень від Effective Dart, але форматування не відповідало `dart format`; `package:lints` у проєкті не було.

## 5. Підсумок експерименту з правилами Effective Dart

На копії проєкту (поза репозиторієм, до форматування) до `package:lints/recommended` додали 70 правил Style, Documentation, Usage і Design.

- `package:lints/recommended` + 8 наявних правил: **0 зауважень** у `src/` і `tests/` (на коді до форматування).
- 70 додаткових правил: спрацювало **11** (ще одне, `one_member_abstracts`, спрацювало 4 рази в `src/`, але застаріле й не розглядається):

| Правило | `src/` | `tests/` |
|---|---|---|
| `public_member_api_docs` | 449 | 0 |
| `lines_longer_than_80_chars` | 53 | 305 |
| `prefer_expression_function_bodies` | 17 | 0 |
| `avoid_catches_without_on_clauses` | 4 | 0 |
| `avoid_catching_errors` | 1 | 0 |
| `omit_local_variable_types` | 1 | 2 |
| `comment_references` | 0 | 10 |
| `avoid_redundant_argument_values` | 0 | 5 |
| `always_put_required_named_parameters_first` | 0 | 2 |
| `use_setters_to_change_properties` | 0 | 1 |
| `prefer_constructors_over_static_methods` | 0 | 1 |

Решта правил зауважень не дала. Кількості `lines_longer_than_80_chars` отримано до форматування. У репозиторії збережено лише лог `src/`: `logs/app/control-lab6-experiment-effective-dart-rules-src-20261130.log`; кількості для `tests/` взято з виводу того самого запуску в каталозі `tests/` копії.

**Рішення людини (30.11.2026): варіант A** — `package:lints/recommended` разом із наявними 8 правилами; **додаткові правила Effective Dart не вмикаються.**

**Причина:** `recommended` — офіційний мінімальний набір, дає 0 зауважень і потребує лише одного нового dev-пакета; додаткові правила є переважно рекомендаціями чи стилістикою (`public_member_api_docs` — 449 місць, `prefer_expression_function_bodies`), а правила про `catch` стосуються верхньорівневих обробників помилок, які рішенням людини не змінюються.

## 6. Результати «після» (30.11.2026)

Зміни: `dart format .` у `src/` і `tests/` (коміт `ff6e529`), підключення `package:lints` (коміт `9d94dae`).

| Перевірка | `src/` | `tests/` | Лог |
|---|---|---|---|
| `dart analyze --fatal-infos` | No issues found, код 0 | No issues found, код 0 | `logs/app/control-lab6-analyze-after-lints-{src,tests}-20261130.log` |
| `dart format --output=none --set-exit-if-changed .` | 0 змін, код 0 | 0 змін, код 0 | `logs/app/control-lab6-format-after-lints-{src,tests}-20261130.log` |

**Одне зауваження після підключення `lints`:** `tests/test/support/contract.dart:235`, `curly_braces_in_flow_control_structures`. Воно виникло через переформатування (`ff6e529` переніс оператор `if` на окремий рядок) і не було видно в експерименті до форматування. За дозволом людини додано фігурні дужки; умову й виклик `fail(...)` не змінено.

**Доказ, що тести не послаблено:** повні запуски `dart test` із JSON-звітом, порівняні скриптом (кількість, назви, статуси видимих тестів):

| Порівняння | Результат | Файли |
|---|---|---|
| до форматування → після форматування | 346 `success` → 346 `success`, IDENTICAL | `control-lab6-before-format-20261130.jsonl`, `control-lab6-after-format-20261130.jsonl`, `control-lab6-compare-format-20261130.log` |
| після форматування → після `lints` | 346 `success` → 346 `success`, IDENTICAL | `control-lab6-after-lints-20261130.jsonl`, `control-lab6-compare-lints-20261130.log` |

Усі файли — у `logs/app/`.

## 7. Відповідність глосарію

**Статус розділу:** Рішення людини 30.11.2026 (ЛР-6, етап 2). Нічого не перейменовано.

**Рішення людини (30.11.2026):**
1. Розбіжності № 1–8 (7.2): не перейменовувати; відповідність зафіксовано в цьому розділі. Логери (№ 7) не змінювати й окремо не описувати.
2. Розбіжності № 9–10 (7.2): тести не змінювати; залишаються як зауваження.
3. Питання до специфікації (7.5): глосарій не доповнювати, терміни не об'єднувати (зміна SRS можлива лише через адендум). Обидва питання відкладено.
**Еталон:** `spec/srs.md` v1.2, розділ 3 (глосарій), з уточненнями §4.3–§4.4; `spec/openapi.yaml` 1.1.0.
**Метод:** ідентифікатори витягнуто скриптами (Python `-I`), не вручну: типи, enum і публічні методи `src/` (без `*.g.dart`), імена логерів, схеми й поля `spec/openapi.yaml`, кількість входжень у `src/`, `tests/` і контракті. Виводи: `logs/app/control-lab6-glossary-ids-20261130.log`, `logs/app/control-lab6-glossary-counts-20261130.log`. Відповідність оцінено за значенням (код англійською, глосарій українською).

**Як тести залежать від імен.** `tests/` працюють через HTTP: від імен залежать лише значення «на дроті» (шляхи, поля, значення enum, коди помилок, `operationId`). З бібліотеки `package:boxing_api` тести імпортують тільки інфраструктуру: `App`, `AppConfig`, `LogSink`, `Clock`, `RandomSource`, `operationIds` (`tests/test/support/test_app.dart`, `fake_clock.dart`, `seeded_random.dart`). Доменні класи Dart тести не використовують, тому їх перейменування не ламає тести, але змінює публічний API бібліотеки (усі доменні файли експортуються з `src/lib/boxing_api.dart`).

### 7.1. Термін глосарію → код → контракт → тести

| Термін глосарію | `src/` (класи, enum, методи, логер) | `spec/openapi.yaml` | `tests/` | Оцінка |
|---|---|---|---|---|
| Вправа | `Exercise`, `ExerciseInput`, `CatalogService.{list,create,get,update}Exercise`; логер `catalog` | `Exercise`, `ExerciseInput`, `/exercises`, `listExercises` … `updateExercise` | `test/exercises/`, `ropeExerciseInput()` | відповідає |
| Тип вправи (проста / окремий удар / комбінація) | `ExerciseType.{simple, singlePunch, combination}` | `ExerciseType`: `simple`, `single-punch`, `combination`; поле `type` | значення на дроті | відповідає |
| Комбінація | `ExerciseType.combination` | `combination` | так | відповідає |
| Етап тренування (розминка / основна / заминка) | `Stage.{warmUp, main, coolDown}` | `Stage`: `warm-up`, `main`, `cool-down`; поля `stage`, `allowedStages` | `stagesOf()`, `stageItems()` | відповідає |
| Тренувальний блок | `PlanStage` (етап з упорядкованими `items`) | `PlanStage`, поле `stages` | — | за значенням відповідає, але слово «блок» у коді не вживається (див. 7.2, № 1) |
| Засіб виконання | `VariantFields.executionMeans`, `DictionaryName.executionMeans` | `executionMeans`, `execution-means` | так | відповідає |
| Обладнання | `equipment`; доступне — `GenerationParameters.availableEquipment` | `equipment`, `availableEquipment` | так | відповідає |
| Характер навантаження; ЗФП; СФП | `LoadCharacter.{generalPhysical, specialPhysical, notApplicable}`, `loadCharacter` | `LoadCharacter`: `general-physical`, `special-physical`, `not-applicable` | значення на дроті | відповідає (абревіатури розгорнуто) |
| Варіант виконання | `Variant`, `VariantInput`, `VariantFields`, `TimeVariantFields`, `RepetitionsVariantFields`, `EntityKind.variant` | `Variant`, `TimeVariant`, `RepetitionsVariant`, `VariantInput`, `variantId` | так | відповідає (без слова «execution», див. 7.2, № 8) |
| Елемент плану | `PlanItem`, `PlanItemCreate/Replace/Patch`, `EntityKind.planItem`; методи `*OpenPlanItem`, `*ExecutedPlanItem` | `PlanItem`, `PlanItem*Request`, `itemId`, `/items/{itemId}` | `itemById()`, `allItems()` | відповідає |
| Раунд | `rounds` | `rounds` | так | відповідає |
| Підхід | `sets` | `sets` | так | відповідає |
| Повторення | `repetitions`, `ExecutionMode.repetitions` | `repetitions`, `Mode`: `repetitions` | так | відповідає |
| Відпочинок | `restSeconds` | `restSeconds`, `RestRange` | так | відповідає |
| Акцент тренування | `GenerationParameters.emphasis`; теги вправи — `Exercise.emphases`; `DictionaryName.emphases` | `emphasis`, `emphases` | так | відповідає |
| План тренування | збережений: `SavedPlan`, `SavedPlanSummary`, `TrainingPlanService`, `TrainingPlanRepository`, `EntityKind.trainingPlan`; вміст: `PlanContent`; логер `plans` | `SavedPlan`, `Plan`, `TrainingPlanListItem`, `/training-plans`, `listTrainingPlans` … `deleteTrainingPlan` | `test/training_plans/` | розбіжність імен (7.2, № 2, 3) |
| Відкритий план | `OpenPlan`, `OpenPlanService`, `OpenPlanStore`, `sourcePlanId`, `openSavedPlan` | `OpenPlan`, `/open-plans`, `openSavedPlan`, `getOpenPlan`, `renameOpenPlan` | `test/open_plans/` | відповідає |
| Виконаний план | `ExecutedPlan`, `CurrentSession.executedPlan`, `{update,delete}ExecutedPlanItem` | `ExecutedPlan`, `executedPlan`, `/current-session/executed-plan/…` | так | відповідає |
| Поточне заняття | `CurrentSession`, `CurrentSessionService`, `CurrentSessionStore`; `start/get/abortCurrentSession`; логер `trainings` | `CurrentSession`, `/current-session` | `test/current_session/` | відповідає («session» = заняття); логер — 7.2, № 7 |
| Завершене тренування | `CompletedTraining`, `CompletedTrainingSummary`, `CompletedTrainingService`, `completeTraining`; логер `trainings` | `CompletedTraining`, `CompletedTrainingListItem`, `/completed-trainings`, `completeTraining` | `test/completed_trainings/` | відповідає; клас списку — 7.2, № 3 |
| Цільова тривалість | `TargetDuration`, `targetDuration`, `PlanContent.targetDurationSeconds` | `TargetDuration`, `targetDuration`, `targetDurationSeconds` | `targetSeconds()` | відповідає |
| Орієнтовна тривалість | `estimatedDurationSeconds` (`PlanItem`, `PlanContent`) | `estimatedDurationSeconds` | `expectedItemDuration()`, `expectedPlanDuration()` | відповідає |
| Аналітика | `Analytics`, `AnalyticsPeriod`, `DailyCount`, `ExerciseFrequency`, `AnalyticsService.getAnalytics`; логер `trainings` | `Analytics`, `/analytics`, `getAnalytics` | `test/analytics/` | відповідає |
| MVP | — | — | — | відповідника не потребує (не доменна сутність) |

### 7.2. Розбіжності

Позначки: **[контракт]** — зачіпає `spec/openapi.yaml` (зміна контракту, потребує адендума й рішення людини); **[API бібл.]** — змінює публічний API `package:boxing_api`; без позначки — внутрішнє ім'я.

| № | У коді | У глосарії / контракті | Пропозиція | Ризик для тестів / API |
|---|---|---|---|---|
| 1 | `PlanStage` (етап плану з елементами) | «Тренувальний блок» = один із трьох етапів зі списком елементів; «Етап тренування» → `Stage` | Не перейменовувати; у doc-коментар `PlanStage` додати «тренувальний блок (SRS §3)» | Немає: зміна лише коментаря |
| 2 | Збережений план: `SavedPlan`, `SavedPlanSummary` поряд із `TrainingPlanService`, `TrainingPlanRepository`, `EntityKind.trainingPlan` | «План тренування»; у контракті змішано: схема `SavedPlan`, але `TrainingPlanListItem`, шляхи й `operationId` — `training-plans` / `*TrainingPlan*` | Варіант А (рекомендовано): не перейменовувати, зафіксувати в документі «`SavedPlan` = збережений план тренування». Варіант Б: уніфікувати до `TrainingPlan` | А — немає. Б: **[контракт]** якщо змінювати схему `SavedPlan`; **[API бібл.]** для класів Dart; тести не зачіпає, поки не змінюються шляхи й поля |
| 3 | `ExerciseSummary`, `SavedPlanSummary`, `CompletedTrainingSummary` | Схеми `ExerciseListItem`, `TrainingPlanListItem`, `CompletedTrainingListItem`; терміна в глосарії немає | Перейменувати класи Dart за іменами схем або залишити й зіставити в doc-коментарях | **[API бібл.]** (класи експортуються); тести не використовують; контракт не змінюється |
| 4 | `PlanContent` | Схема `Plan`; глосарій «План тренування» | Залишити (`Plan` у Dart неоднозначне поряд з `OpenPlan` / `SavedPlan`); у doc-коментар — «схема `Plan`» | **[API бібл.]** при перейменуванні; тести — ні |
| 5 | `ExecutionMode` | Схема `Mode` (поле `mode`); SRS §4.3.2 «режим виконання», у глосарії терміна немає | Не змінювати контракт; код уже ближчий до SRS. Зіставлення — у doc-коментарі (вже є «schema `Mode`») | Перейменування схеми — **[контракт]**, лише `$ref`, значення на дроті й тести не змінюються; класу — **[API бібл.]** |
| 6 | `ParametersInput` (один клас для двох схем); `ParameterRange` (один клас для трьох) | Схеми `PlanItemParametersInput` / `ExecutedPlanItemParametersInput`; `CountRange` / `IntervalRange` / `RestRange` | Залишити (однакова структура); зіставлення у doc-коментарях | **[API бібл.]** при перейменуванні; тести — ні |
| 7 | Логери `plans` (генерація, відкритий і збережений план) і `trainings` (поточне заняття, завершені тренування, аналітика) | «Поточне заняття» і «Аналітика» — окремі терміни, не «тренування» | Варіант А: залишити й описати склад логерів у документації. Варіант Б: окремі логери `session`, `analytics` | Тести імена логерів не перевіряють (grep); Б змінює формат логів і ламає порівняння з контрольними логами `control-*` (за кількістю рядків на логер) |
| 8 | `Variant`, `VariantInput`, `VariantFields` | «Варіант виконання»; схеми `Variant`, `VariantInput` | Не перейменовувати (збігається з контрактом) | Перейменування — **[контракт]** (схеми) і **[API бібл.]** |
| 9 | `tests/test/support/test_app.dart:140` — власний клас `CatalogData` | Однойменний публічний клас `CatalogData` з `src/lib/src/domain/catalog.dart:24`, імпортується через `package:boxing_api` у тому ж файлі | Розв'язати колізію (перейменувати тестовий клас або `hide CatalogData` в імпорті); тести змінюються лише за рішенням людини | Зараз компілюється (локальне ім'я затіняє імпорт), але при використанні класу бібліотеки в тестах можлива плутанина; зміна тесту — рішення людини |
| 10 | `repetitionParams()` у `tests/test/support/flows.dart` | Схема `RepetitionsParameters`, поле `repetitions` | Залишити; лише зауваження до узгодженості | Зміна тесту — рішення людини; на поведінку не впливає |

**Що зачіпає контракт `spec/openapi.yaml`:** № 2 (варіант Б, схема `SavedPlan`), № 5 (схема `Mode`), № 8. Рекомендація агента — для них контракт не змінювати. Решта перейменувань (№ 2 Б для Dart, № 3, 4, 6) змінюють лише публічний API бібліотеки `package:boxing_api`; тестів не зачіпають.

### 7.3. Терміни глосарію без відповідника в коді

- **Тренувальний блок** — окремого ідентифікатора немає; за значенням це `PlanStage` (7.2, № 1).
- **MVP** — не доменна сутність, відповідник не потрібен.

### 7.4. Ідентифікатори доменної області без терміна в глосарії

Поняття є в SRS (§4–§5, REQ-F), але не в розділі 3. Перелік — для рішення людини, чи доповнювати глосарій (зміна `spec/` — лише за вказівкою людини).

| Ідентифікатор(и) | Поняття в SRS | Джерело в SRS |
|---|---|---|
| `Origin.{initial, custom}`, `origin`, `EntityKind.customExercise` | походження вправи: початкова / користувацька | §4.3.1 |
| `deprecated`, `ErrorCode.exerciseDeprecated` | застаріла вправа | §4.3.1, D-06 |
| `CatalogService`, `CatalogData`, `CatalogSource`, `catalogVersion`, `installCatalog`, логер `catalog` | каталог, версія каталогу | §3 (у визначенні «Вправа»), §4.4 |
| `placeholder` | плейсхолдер `[TEST]` | §4.4, D-01 |
| `Dictionary`, `DictionaryValue`, `DictionaryName`, `getDictionary` | спільний довідник | §4.4 |
| `level`, `allowedLevels`, `DictionaryName.trainingLevels` | рівень підготовки | §4.3.1, §4.3.3 |
| `intensity`, `allowedIntensities`, `DictionaryName.intensities` | інтенсивність | §4.3.1, §4.3.3 |
| `ExecutionMode.{time, repetitions}` / схема `Mode` | режим виконання | §4.3.2 |
| `ParameterRange` (`min`, `max`, `recommended`) | мінімальні, максимальні, рекомендовані параметри | §4.3.2, D-08 |
| `intervalSeconds` | тривалість інтервалу | §4.3.2 |
| `repetitionTimeSeconds` | орієнтовний час одного повторення | §4.3.2, D-08 |
| `GenerationParameters`, `generatePlan`, `PlanGenerator`, `PlanGenerationService` | параметри формування; генератор | §4.3.3, §4.4, §5.1 |
| `position` | позиція в межах етапу | §4.3.4 |
| `DurationTolerance` (`minSeconds`, `maxSeconds`) | допустиме відхилення | §5.6 |
| `PlanWarning`, `PlanWarningCode`, `WarningAttribute` | попередження плану | AC-F-010 |
| `ImpossibilityReason`, `ImpossibilityReasonCode`, `ErrorCode.planGenerationImpossible` | неможливість формування | §5.7, REQ-F-009 |
| `localStartDate`, `LocalDate`, `startedAt` | дата й час початку; локальна дата початку | §4.3.5 |
| `note` | текстова примітка | §4.3.5 |
| `AnalyticsPeriod`, `DailyCount`, `ExerciseFrequency` | період аналітики; кількість за днями; частота використання вправ | §3 (у визначенні «Аналітика»), REQ-F-015, REQ-F-016 |

Інфраструктурні імена (`App`, `AppConfig`, `Services`, `LogNames`, `LogSink`, `BodyReader`, `RequestDecoder`, `ResponseEncoder`, `Drift*Repository`, `InMemory*Store`, `Clock`, `RandomSource`, `IdGenerator`, `DomainError`, `ErrorCode`, `Constraint`) до доменної області не належать і глосарієм не покриваються.

### 7.5. Питання до специфікації

Обидва питання **відкладено** (рішення людини 30.11.2026): глосарій не доповнюється, терміни не об'єднуються; зміна SRS можлива лише через адендум.

1. Чи доповнювати глосарій SRS термінами з 7.4 (щонайменше: походження, застаріла вправа, каталог, довідник, рівень підготовки, інтенсивність, режим виконання, параметри формування, допустиме відхилення)? Зміна `spec/` — лише за рішенням людини.
2. «Етап тренування» і «Тренувальний блок» у MVP позначають одне й те саме (§3). Чи потрібні обидва терміни, чи зафіксувати відповідність `Stage` / `PlanStage`?

## 8. Статус

Рішення щодо лінтера й форматування та щодо розбіжностей 7.2 ухвалено людиною 30.11.2026 (див. §1–§7). Станом на 01.12.2026 документ відображає ці рішення; оцінку й рішення FINAL-GATE дає людина.
