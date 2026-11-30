/// Wire form of plans (schemas `GenerationParameters`, `PlanItem`,
/// `PlanStage`, `PlanWarning`, `Plan`, `OpenPlan`, `SavedPlan` of
/// spec/openapi.yaml). Decoding is for trusted stored copies only; a
/// malformed value throws ([TypeError] or [FormatException]).
library;

import 'enums.dart';
import 'exercise_json.dart';
import 'plan.dart';

/// `date-time` with an explicit offset: the moment in UTC.
String dateTimeToJson(DateTime t) => t.toUtc().toIso8601String();

/// Schema `SavedPlan`: id, `modifiedAt` and the fields of `Plan`.
JsonMap savedPlanToJson(SavedPlan p) => {
  'id': p.id,
  'modifiedAt': dateTimeToJson(p.modifiedAt),
  ...planContentToJson(p.content),
};

/// Inverse of [generationParametersToJson].
GenerationParameters generationParametersFromJson(Object? raw) {
  final m = raw! as JsonMap;
  final t = m['targetDuration']! as JsonMap;
  return GenerationParameters(
    targetDuration: TargetDuration(
      hours: t['hours']! as int,
      minutes: t['minutes']! as int,
    ),
    level: m['level']! as String,
    emphasis: m['emphasis']! as String,
    availableEquipment: [
      for (final e in m['availableEquipment']! as List<Object?>) e! as String,
    ],
    intensity: m['intensity']! as String,
  );
}

/// Inverse of [itemParametersToJson]. The mode is recognised by the key
/// `rounds`: present → [TimeParameters], absent → [RepetitionsParameters].
PlanItemParameters itemParametersFromJson(Object? raw) {
  final m = raw! as JsonMap;
  if (m.containsKey('rounds')) {
    return TimeParameters(
      rounds: m['rounds']! as int,
      intervalSeconds: m['intervalSeconds']! as int,
      restSeconds: m['restSeconds']! as int,
    );
  }
  return RepetitionsParameters(
    sets: m['sets']! as int,
    repetitions: m['repetitions']! as int,
    restSeconds: m['restSeconds']! as int,
    repetitionTimeSeconds: m['repetitionTimeSeconds']! as int,
  );
}

/// Inverse of [planItemToJson].
PlanItem planItemFromJson(Object? raw) {
  final m = raw! as JsonMap;
  return PlanItem(
    id: m['id']! as String,
    exerciseId: m['exerciseId']! as String,
    exerciseName: m['exerciseName']! as String,
    variant: variantFromJson(m['variant']),
    stage: enumFromJson(Stage.values, m['stage']),
    position: m['position']! as int,
    parameters: itemParametersFromJson(m['parameters']),
    estimatedDurationSeconds: m['estimatedDurationSeconds']! as int,
  );
}

/// Inverse of [stagesToJson]; the stored order of stages is kept.
List<PlanStage> stagesFromJson(Object? raw) => [
  for (final s in (raw! as List<Object?>).cast<JsonMap>())
    PlanStage(
      stage: enumFromJson(Stage.values, s['stage']),
      items: [
        for (final i in s['items']! as List<Object?>) planItemFromJson(i),
      ],
    ),
];

/// Inverse of [warningsToJson]; absent optional fields become `null`.
List<PlanWarning> warningsFromJson(Object? raw) => [
  for (final w in (raw! as List<Object?>).cast<JsonMap>())
    PlanWarning(
      code: enumFromJson(PlanWarningCode.values, w['code']),
      stage: w['stage'] == null ? null : enumFromJson(Stage.values, w['stage']),
      itemId: w['itemId'] as String?,
      attribute: w['attribute'] == null
          ? null
          : enumFromJson(WarningAttribute.values, w['attribute']),
    ),
];

/// Schema `GenerationParameters`.
JsonMap generationParametersToJson(GenerationParameters p) => {
  'targetDuration': {
    'hours': p.targetDuration.hours,
    'minutes': p.targetDuration.minutes,
  },
  'level': p.level,
  'emphasis': p.emphasis,
  'availableEquipment': p.availableEquipment,
  'intensity': p.intensity,
};

/// Schema `TimeParameters` or `RepetitionsParameters` by the class of [p].
JsonMap itemParametersToJson(PlanItemParameters p) => switch (p) {
  TimeParameters() => {
    'rounds': p.rounds,
    'intervalSeconds': p.intervalSeconds,
    'restSeconds': p.restSeconds,
  },
  RepetitionsParameters() => {
    'sets': p.sets,
    'repetitions': p.repetitions,
    'restSeconds': p.restSeconds,
    'repetitionTimeSeconds': p.repetitionTimeSeconds,
  },
};

/// Schema `PlanItem` with the copy of its variant.
JsonMap planItemToJson(PlanItem i) => {
  'id': i.id,
  'exerciseId': i.exerciseId,
  'exerciseName': i.exerciseName,
  'variant': variantToJson(i.variant),
  'stage': i.stage.wire,
  'position': i.position,
  'parameters': itemParametersToJson(i.parameters),
  'estimatedDurationSeconds': i.estimatedDurationSeconds,
};

/// Schema `PlanWarning`; `stage`, `itemId` and `attribute` are omitted when
/// `null`.
JsonMap planWarningToJson(PlanWarning w) => {
  'code': w.code.wire,
  'stage': ?w.stage?.wire,
  'itemId': ?w.itemId,
  'attribute': ?w.attribute?.wire,
};

/// Fields of schema `Plan`; `name` is written as `null` for an unnamed plan.
JsonMap planContentToJson(PlanContent c) => {
  'name': c.name,
  'generationParameters': generationParametersToJson(c.generationParameters),
  'targetDurationSeconds': c.targetDurationSeconds,
  'durationTolerance': {
    'minSeconds': c.durationTolerance.minSeconds,
    'maxSeconds': c.durationTolerance.maxSeconds,
  },
  'stages': stagesToJson(c.stages),
  'estimatedDurationSeconds': c.estimatedDurationSeconds,
  'warnings': warningsToJson(c.warnings),
};

/// Stages with their items (schema `PlanStage`), shared by plans and
/// executed plans.
List<JsonMap> stagesToJson(List<PlanStage> stages) => [
  for (final s in stages)
    {
      'stage': s.stage.wire,
      'items': [for (final i in s.items) planItemToJson(i)],
    },
];

/// Array of `PlanWarning`, in the order of [warnings].
List<JsonMap> warningsToJson(List<PlanWarning> warnings) => [
  for (final w in warnings) planWarningToJson(w),
];

/// Schema `OpenPlan`; `sourcePlanId` is `null` for a plan not yet saved.
JsonMap openPlanToJson(OpenPlan p) => {
  'id': p.id,
  'sourcePlanId': p.sourcePlanId,
  ...planContentToJson(p.content),
};
