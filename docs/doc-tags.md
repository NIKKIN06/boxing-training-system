# Теги й конструкції документації Dart у проєкті

**Статус:** Актуальний на 30.11.2026 (створено на ЛР-6, етап 3, крок 4; посилання перевірено `dart doc` на ЛР-6, етап 4, крок 5)
**Дата створення:** 30.11.2026
**Підготував:** кодинговий агент (Claude Code)
**Обсяг:** `src/lib/` і `src/bin/`, без згенерованого `*.g.dart` (37 файлів)
**Джерела:** Effective Dart: Documentation (https://dart.dev/effective-dart/documentation); код на HEAD гілки `docs/lab6` після коміту doc-коментарів; підрахунок — `logs/app/control-lab6-docs-constructs-20261130.log` (скрипт `doc_constructs.py`, Python `-I`)

У документі описано лише конструкції, які справді трапляються в коді проєкту. Нижче окремо названо поширені конструкції, яких у коді немає.

## 1. Використані конструкції

| Конструкція | Призначення | Рядків | Файлів |
|---|---|---|---|
| `///` — doc-коментар | Документує наступне оголошення: бібліотеку, клас, функцію, метод, конструктор, поле. Перше речення — короткий підсумок, далі після порожнього `///` — подробиці | 833 | 37 |
| `library;` з doc-коментарем над ним | Коментар над директивою `library;` — це документація бібліотеки (файлу): її призначення, вимоги SRS, обмеження | 37 | 37 |
| Порожній рядок `///` | Розділяє абзаци: підсумок відокремлюється від деталей, винятків і обмежень | 55 | 20 |
| `[ім'я]` — посилання на ідентифікатор | Посилання на параметр, поле, клас, функцію в області видимості (`[write]`, `[DomainError]`, `[StorageWriteException]`). `dart doc` перетворює його на гіперпосилання | 160 | 32 |
| `[Клас.член]` | Посилання на член іншого класу (`[CatalogSource.load]`, `[PlanGenerator.generate]`, `[Random.secure]`, `[DateTime.now]`) | 4 | 3 |
| `` `код` `` — Markdown inline code | Ідентифікатори, яких немає в області видимості Dart: `operationId`, назви схем `spec/openapi.yaml`, поля на дроті, значення, шляхи (`` `Location: /training-plans/{planId}` ``) | 277 | 34 |
| Нумерований список Markdown `1.` | Послідовність кроків алгоритму | 5 | 1 |
| Маркований список Markdown `-` | Перелік правил або варіантів обробки; продовження пункту — з відступом у два пробіли | 12 | 3 |
| Doc-коментар перед анотацією | Коментар ставиться над метаданими (`@DataClassName`, `@DriftDatabase`), а не між анотацією й оголошенням | — | 1 |
| Успадкування документації `@override` | Реалізація інтерфейсу без власного `///` показується в `dart doc` із документацією методу інтерфейсу; тому контракт описано в портах (`ports/`), а не повторено в реалізаціях (`data/`) | — | — |

Коди помилок `DomainError` записуються у тексті великими літерами так, як вони передаються на дроті (`NOT_FOUND`, `STORAGE_WRITE_FAILED`). Вони не беруться в лапки, бо фраза «Throws [DomainError] …» уже вказує, що це значення `ErrorCode.wire`.

## 2. Приклади з коду проєкту

### 2.1. Документація бібліотеки і посилання `[ім'я]`

`src/lib/src/application/storage_write.dart:1–11`:

```dart
/// Mapping of a failed persistent write to the contract (REQ-NF-003,
/// AC-NF-003).
library;

import '../domain/domain_error.dart';
import '../domain/enums.dart';
import '../ports/repositories.dart';

/// Runs [write]; a [StorageWriteException] (already logged at ERROR by the
/// storage) becomes 500 STORAGE_WRITE_FAILED, and the previous state stays.
Future<T> guardStorageWrite<T>(Future<T> Function() write) async {
```

Коментар над `library;` описує файл і вимоги, з яких він виведений. `[write]` посилається на параметр, `[StorageWriteException]` — на клас з імпортованого файлу.

### 2.2. Абзаци: підсумок → винятки; inline code для `operationId`

`src/lib/src/application/training_plan_service.dart:74–80`:

```dart
  /// operationId `overwriteTrainingPlan` (D-16, REV-009): the open plan must
  /// come from [planId]; an empty name gets the default name of this save.
  ///
  /// Throws [DomainError] OPEN_PLAN_NOT_FOUND, NOT_FOUND (unknown [planId]),
  /// OPEN_PLAN_SOURCE_MISMATCH, PLAN_EMPTY or STORAGE_WRITE_FAILED (the
  /// stored plan stays unchanged).
  Future<SavedPlan> overwriteTrainingPlan(
```

Перший абзац — призначення і контракт використання. Після порожнього `///` іде абзац із винятками та станом після помилки. `operationId` стоїть у `` ` ` ``: це ім'я з `spec/openapi.yaml`, а не ідентифікатор Dart.

### 2.3. Маркований список Markdown

`src/lib/src/http/middleware.dart:20–30`:

```dart
/// Runs [inner] as the operation [operationId] and maps exceptions:
/// - [DomainError] → its contract status and an `Error` body, WARNING with the
///   code and the field paths of `details` (never field values);
/// - [UnimplementedError] (T-10 stub) → 501 without a body, WARNING;
/// - any other exception → 500 without a body, ERROR with the stack trace and
///   [safeErrorDescription] (type and SQLite code, never the exception text).
///
/// 501 is not part of spec/openapi.yaml: it marks a not yet implemented
/// operation of the skeleton. No error `code` outside the contract is sent
/// (stage 1, decision 7).
Handler operation(String operationId, Handler inner) {
```

Нумерований список (`1.` … `5.`) за тими самими правилами використано в коментарі бібліотеки `src/lib/src/application/plan_generator.dart:5–22` (кроки алгоритму генерації).

### 2.4. Посилання на член класу і doc-коментар конструктора

`src/lib/src/data/system_ports.dart:29–35`:

```dart
/// `<prefix>-<32 hex digits>` from a secure random source, without extra
/// packages (T-57, human decision 3: custom exercises use `custom-`).
///
/// Uniqueness is probabilistic (128 random bits); collisions are not checked.
final class RandomIdGenerator implements IdGenerator {
  /// Uses [random] when given, otherwise [Random.secure].
  RandomIdGenerator([Random? random]) : _random = random ?? Random.secure();
```

Конструктор документовано, бо він має логіку (вибір джерела випадковості). `[Random.secure]` — посилання на іменований конструктор класу з `dart:math`.

## 3. Конструкції, яких у коді немає

Скрипт не знайшов у `src/` (0 входжень):

- блокових doc-коментарів `/** … */` (Effective Dart рекомендує `///`);
- блоків коду з ` ``` ` усередині doc-коментарів;
- Markdown-посилань `[текст](url)`, заголовків `#`, виділення `**…**` / `_…_`;
- директив `dart doc` `{@template}` / `{@macro}` і `@nodoc`.

## 4. Обмеження

- Розв'язання посилань `[ім'я]` перевірено командою `dart doc --output ../docs/api-reference/code` у `src/` (30.11.2026, Dart SDK 3.14.0): `Found 0 warnings and 0 errors`, код виходу 0, нерозв'язаних посилань немає; вивід — `logs/app/control-lab6-dartdoc-20261130.log`. `dart doc` документує й перевіряє лише публічну бібліотеку `boxing_api` (`src/lib/boxing_api.dart`): 16 файлів `src/lib/src/`, які вона експортує (з `http/routes.dart` — лише `operationIds`), і лише публічні елементи.
- Поза перевіркою `dart doc` (посилання в них **не перевірено** інструментом; для посилань, доданих на кроці 4 етапу 3, імпорт цілі перевірено `grep`): `src/bin/server.dart`; 19 неекспортованих файлів `src/lib/src/` — `application/plan_generator.dart`, `application/storage_write.dart`, `data/` (5 файлів), `domain/analytics_rules.dart`, `exercise_json.dart`, `exercise_validation.dart`, `plan_json.dart`, `plan_rules.dart`, `training_json.dart`, `http/` (крім `routes.dart`, 5 файлів), `ports/repositories.dart`; решта `http/routes.dart`; приватні елементи. Приклади 2.1, 2.3 і 2.4 належать до цих файлів. Там, де ціль не імпортована (`DomainError` у `http/routes.dart`), замість посилання використано `` `DomainError` ``.
- Правило лінтера `comment_references`, яке перевіряє посилання, не ввімкнено (рішення людини, етап 1 ЛР-6).
