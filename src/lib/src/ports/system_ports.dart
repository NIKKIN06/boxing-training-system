/// Non-deterministic dependencies. Implementations are substituted only in the
/// composition root; no test endpoints or headers (stage 1, decision 5).
library;

/// Source of the current time (BDD-040: the search clock is substituted).
abstract interface class Clock {
  /// The current moment in local time; the local date of the device is
  /// derived from it (D-21).
  DateTime now();
}

/// Source of randomness for plan generation.
abstract interface class RandomSource {
  /// Uniform integer in `[0, max)`.
  int nextInt(int max);
}

/// Kind of a generated identifier.
enum EntityKind {
  /// Custom exercise; ids use the `custom-` prefix (T-57, human decision 3).
  customExercise,

  /// Variant of a custom exercise; stable within the exercise (ADD-002 D-33).
  variant,
  openPlan,
  planItem,
  trainingPlan,
  completedTraining,
}

/// Generator of new entity identifiers.
abstract interface class IdGenerator {
  /// A new identifier for an entity of [kind]. Callers do not check it for
  /// collisions, so an implementation must not repeat an issued identifier.
  String newId(EntityKind kind);
}
