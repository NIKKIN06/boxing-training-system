/// Wire form of the current session and completed trainings (schemas
/// `ExecutedPlan`, `CurrentSession`, `CompletedTraining`,
/// `CompletedTrainingListItem` of spec/openapi.yaml). Decoding is for
/// trusted stored copies only.
library;

import 'exercise_json.dart';
import 'plan_json.dart';
import 'training.dart';

/// `format: date` — `YYYY-MM-DD`.
String localDateToJson(LocalDate d) =>
    '${d.year.toString().padLeft(4, '0')}-'
    '${d.month.toString().padLeft(2, '0')}-'
    '${d.day.toString().padLeft(2, '0')}';

/// Inverse of [localDateToJson] for stored values. Throws [FormatException]
/// when [raw] is not three numbers separated by `-`; the calendar validity
/// of the date is not checked.
LocalDate localDateFromJson(String raw) {
  final parts = raw.split('-');
  if (parts.length != 3) throw FormatException('Expected YYYY-MM-DD', raw);
  return LocalDate(
    int.parse(parts[0]),
    int.parse(parts[1]),
    int.parse(parts[2]),
  );
}

/// Schema `ExecutedPlan`.
JsonMap executedPlanToJson(ExecutedPlan p) => {
  'stages': stagesToJson(p.stages),
};

/// Inverse of [executedPlanToJson].
ExecutedPlan executedPlanFromJson(Object? raw) =>
    ExecutedPlan(stages: stagesFromJson((raw! as JsonMap)['stages']));

/// Schema `CurrentSession`.
JsonMap currentSessionToJson(CurrentSession s) => {
  'startedAt': dateTimeToJson(s.startedAt),
  'localStartDate': localDateToJson(s.localStartDate),
  'executedPlan': executedPlanToJson(s.executedPlan),
};

/// Schema `CompletedTraining`; `note` is written as `null` when absent.
JsonMap completedTrainingToJson(CompletedTraining t) => {
  'id': t.id,
  'startedAt': dateTimeToJson(t.startedAt),
  'localStartDate': localDateToJson(t.localStartDate),
  'executedPlan': executedPlanToJson(t.executedPlan),
  'note': t.note,
};
