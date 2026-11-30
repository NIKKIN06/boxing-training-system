# Coding Convention

**Статус:** Чернетка (ЛР-6, етап 1; рішення щодо лінтера й форматування ухвалено людиною 30.11.2026)
**Дата створення:** 30.11.2026
**Підготував:** кодинговий агент (Claude Code)
**Джерела:** рішення людини (ЛР-6, етап 1); `src/analysis_options.yaml`, `tests/analysis_options.yaml`; `src/pubspec.yaml`, `tests/pubspec.yaml`; `spec/srs.md` §9.1 (CON-003); контрольні логи `logs/app/control-lab6-*-20261130.*`; `logs/agent-session-lab6.md`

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

## 7. Статус

Чернетка. Розділи про глосарій і doc-коментарі додаються на наступних етапах.
