/// Storage ports. Persistent data — Drift / SQLite (CON-001, REQ-NF-002, REQ-NF-003);
/// open plans and the current session — memory only (ADD-002 D-29; stage 1, decision 4).
library;

import '../domain/catalog.dart';
import '../domain/exercise.dart';
import '../domain/plan.dart';
import '../domain/training.dart';

/// A write to the persistent storage was not completed; the previous state
/// stays in effect (REQ-NF-003, AC-NF-003).
final class StorageWriteException implements Exception {
  const StorageWriteException(this.operation, this.cause);

  final String operation;
  final Object cause;

  @override
  String toString() => 'StorageWriteException($operation): $cause';
}

/// Source of the supplied versioned catalog (SRS §4.4; T-57).
abstract interface class CatalogSource {
  /// Reads the catalog: version, placeholder flag, dictionaries and initial
  /// exercises. Throws on an unreadable or malformed source.
  Future<CatalogData> load();
}

/// Catalog exercises: initial and custom (SRS §4.3.1).
///
/// Every write is atomic: it completes in full or throws
/// [StorageWriteException] and changes nothing.
abstract interface class ExerciseRepository {
  /// All stored exercises, deprecated included; filtering is done by the
  /// caller.
  Future<List<Exercise>> findAll();

  /// The exercise with [id] (deprecated too), or `null`.
  Future<Exercise?> findById(String id);

  /// Stores a new exercise with its variants.
  Future<void> insert(Exercise exercise);

  /// Replaces the stored exercise with the same id, variants included.
  Future<void> update(Exercise exercise);

  /// Version of the installed supplied catalog, `null` before the first start.
  Future<String?> installedCatalogVersion();

  /// Installs [version] in one transaction (D-06): the supplied initial
  /// exercises replace the stored initial ones by id; stored initial
  /// exercises missing from [initial] are kept and marked deprecated; custom
  /// exercises are not touched. Returns the ids marked deprecated.
  Future<List<String>> installCatalog(String version, List<Exercise> initial);
}

/// Saved training plans (REQ-F-011).
///
/// Writes are atomic as in [ExerciseRepository]: in full or
/// [StorageWriteException] with no change.
abstract interface class TrainingPlanRepository {
  /// Summaries of all saved plans, newer `modifiedAt` first (D-16).
  Future<List<SavedPlanSummary>> findAllSummaries();

  /// The saved plan with [id], or `null`.
  Future<SavedPlan?> findById(String id);

  /// Stores a new plan.
  Future<void> insert(SavedPlan plan);

  /// Replaces the stored plan with the same id.
  Future<void> update(SavedPlan plan);

  /// Removes the plan with [id]; copies in the history are not affected
  /// (SRS §4.5).
  Future<void> delete(String id);
}

/// Completed trainings (REQ-F-013, REQ-F-014).
///
/// Records are never changed after [insert] (D-20).
abstract interface class CompletedTrainingRepository {
  /// Summaries of all records, newer `startedAt` first (AC-F-014).
  Future<List<CompletedTrainingSummary>> findAllSummaries();

  /// The record with [id], or `null`.
  Future<CompletedTraining?> findById(String id);

  /// Records whose local start date lies in `[from; to]`, both bounds
  /// included (AC-F-015).
  Future<List<CompletedTraining>> findByLocalStartDate(
    LocalDate from,
    LocalDate to,
  );

  /// Stores one record in full or throws [StorageWriteException] and stores
  /// nothing (AC-NF-003).
  Future<void> insert(CompletedTraining training);
}

/// Open plans in memory (ADD-002 D-30).
///
/// Lost on restart (D-29); no write can fail.
abstract interface class OpenPlanStore {
  /// The open plan with [id], or `null`.
  OpenPlan? findById(String id);

  /// Adds [plan] or replaces the open plan with the same id.
  void put(OpenPlan plan);
}

/// The only current session, in memory (REQ-F-012).
///
/// Lost on restart (D-18).
abstract interface class CurrentSessionStore {
  /// The current session, or `null` when there is none.
  CurrentSession? get();

  /// Sets the current session; `null` closes it.
  void set(CurrentSession? session);
}
