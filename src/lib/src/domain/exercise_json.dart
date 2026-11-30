/// Wire form of exercises, variants and dictionaries (schemas `Exercise`,
/// `Variant`, `Dictionary` of spec/openapi.yaml).
///
/// Used for trusted data only: the supplied catalog resource (T-57) and
/// stored copies. Requests are decoded with validation by the HTTP layer.
/// A malformed value throws [FormatException] (a non-object, a non-array or
/// an unknown enumeration value) or [TypeError] (a missing field or a field
/// of another type).
library;

import 'catalog.dart';
import 'enums.dart';
import 'exercise.dart';

/// A decoded JSON object.
typedef JsonMap = Map<String, Object?>;

/// Schemas `CountRange` / `IntervalRange` / `RestRange`.
JsonMap rangeToJson(ParameterRange range) => {
  'min': range.min,
  'max': range.max,
  'recommended': range.recommended,
};

/// Fields of schema `TimeVariantFields` or `RepetitionsVariantFields`: only
/// the parameters of the mode of [fields].
JsonMap variantFieldsToJson(VariantFields fields) => {
  'executionMeans': fields.executionMeans,
  'equipment': fields.equipment,
  'mode': fields.mode.wire,
  ...switch (fields) {
    TimeVariantFields() => {
      'rounds': rangeToJson(fields.rounds),
      'intervalSeconds': rangeToJson(fields.intervalSeconds),
      'restSeconds': rangeToJson(fields.restSeconds),
    },
    RepetitionsVariantFields() => {
      'sets': rangeToJson(fields.sets),
      'repetitions': rangeToJson(fields.repetitions),
      'restSeconds': rangeToJson(fields.restSeconds),
      'repetitionTimeSeconds': fields.repetitionTimeSeconds,
    },
  },
};

/// Schema `Variant`: the id and the fields of its mode.
JsonMap variantToJson(Variant variant) => {
  'id': variant.id,
  ...variantFieldsToJson(variant.fields),
};

/// Schema `Exercise`; absent video fields are written as `null`.
JsonMap exerciseToJson(Exercise e) => {
  'id': e.id,
  'name': e.name,
  'description': e.description,
  'origin': e.origin.wire,
  'type': e.type.wire,
  'allowedStages': [for (final s in e.allowedStages) s.wire],
  'allowedLevels': e.allowedLevels,
  'allowedIntensities': e.allowedIntensities,
  'emphases': e.emphases,
  'loadCharacter': e.loadCharacter.wire,
  'variants': [for (final v in e.variants) variantToJson(v)],
  'videoUrl': e.videoUrl,
  'videoAuthorName': e.videoAuthorName,
  'authorPageUrl': e.authorPageUrl,
  'deprecated': e.deprecated,
};

/// Schema `Dictionary`.
JsonMap dictionaryToJson(Dictionary d) => {
  'dictionary': d.name.wire,
  'values': [
    for (final v in d.values) {'id': v.id, 'name': v.name},
  ],
};

/// The value of [values] with the wire form [raw] of a trusted copy; an
/// unknown value throws [FormatException].
T enumFromJson<T extends WireEnum>(List<T> values, Object? raw) {
  final value = raw is String ? fromWire(values, raw) : null;
  if (value == null) throw FormatException('Unknown value', raw);
  return value;
}

JsonMap _map(Object? raw) {
  if (raw is Map<String, Object?>) return raw;
  throw FormatException('Expected an object', raw);
}

List<String> _strings(Object? raw) {
  if (raw is List<Object?>) return [for (final s in raw) s! as String];
  throw FormatException('Expected an array', raw);
}

ParameterRange _range(Object? raw) {
  final m = _map(raw);
  return ParameterRange(
    min: m['min']! as int,
    max: m['max']! as int,
    recommended: m['recommended']! as int,
  );
}

/// Inverse of [variantFieldsToJson]; the class is chosen by `mode`.
VariantFields variantFieldsFromJson(JsonMap m) {
  final mode = enumFromJson(ExecutionMode.values, m['mode']);
  final means = m['executionMeans']! as String;
  final equipment = _strings(m['equipment']);
  return switch (mode) {
    ExecutionMode.time => TimeVariantFields(
      executionMeans: means,
      equipment: equipment,
      rounds: _range(m['rounds']),
      intervalSeconds: _range(m['intervalSeconds']),
      restSeconds: _range(m['restSeconds']),
    ),
    ExecutionMode.repetitions => RepetitionsVariantFields(
      executionMeans: means,
      equipment: equipment,
      sets: _range(m['sets']),
      repetitions: _range(m['repetitions']),
      restSeconds: _range(m['restSeconds']),
      repetitionTimeSeconds: m['repetitionTimeSeconds']! as int,
    ),
  };
}

/// Inverse of [variantToJson].
Variant variantFromJson(Object? raw) {
  final m = _map(raw);
  return Variant(id: m['id']! as String, fields: variantFieldsFromJson(m));
}

/// Inverse of [exerciseToJson]; `deprecated` is required.
Exercise exerciseFromJson(Object? raw) {
  final m = _map(raw);
  return Exercise(
    id: m['id']! as String,
    name: m['name']! as String,
    description: m['description']! as String,
    origin: enumFromJson(Origin.values, m['origin']),
    type: enumFromJson(ExerciseType.values, m['type']),
    allowedStages: [
      for (final s in _strings(m['allowedStages']))
        enumFromJson(Stage.values, s),
    ],
    allowedLevels: _strings(m['allowedLevels']),
    allowedIntensities: _strings(m['allowedIntensities']),
    emphases: _strings(m['emphases']),
    loadCharacter: enumFromJson(LoadCharacter.values, m['loadCharacter']),
    variants: [
      for (final v in m['variants']! as List<Object?>) variantFromJson(v),
    ],
    videoUrl: m['videoUrl'] as String?,
    videoAuthorName: m['videoAuthorName'] as String?,
    authorPageUrl: m['authorPageUrl'] as String?,
    deprecated: m['deprecated']! as bool,
  );
}

/// Inverse of [dictionaryToJson].
Dictionary dictionaryFromJson(Object? raw) {
  final m = _map(raw);
  return Dictionary(
    name: enumFromJson(DictionaryName.values, m['dictionary']),
    values: [
      for (final v in m['values']! as List<Object?>)
        DictionaryValue(
          id: _map(v)['id']! as String,
          name: _map(v)['name']! as String,
        ),
    ],
  );
}
