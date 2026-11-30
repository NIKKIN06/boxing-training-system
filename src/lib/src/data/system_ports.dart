/// Production implementations of the non-deterministic ports, wired only in the
/// composition root (stage 1, decision 5).
library;

import 'dart:math';

import '../ports/system_ports.dart';

/// [Clock] of the device: [DateTime.now] in local time.
final class SystemClock implements Clock {
  const SystemClock();

  @override
  DateTime now() => DateTime.now();
}

/// [RandomSource] over [Random]; not cryptographically secure.
final class SystemRandomSource implements RandomSource {
  /// Uses [random] when given (a seeded source), otherwise an unseeded
  /// [Random].
  SystemRandomSource([Random? random]) : _random = random ?? Random();

  final Random _random;

  @override
  int nextInt(int max) => _random.nextInt(max);
}

/// `<prefix>-<32 hex digits>` from a secure random source, without extra
/// packages (T-57, human decision 3: custom exercises use `custom-`).
///
/// Uniqueness is probabilistic (128 random bits); collisions are not checked.
final class RandomIdGenerator implements IdGenerator {
  /// Uses [random] when given, otherwise [Random.secure].
  RandomIdGenerator([Random? random]) : _random = random ?? Random.secure();

  final Random _random;

  static const Map<EntityKind, String> prefixes = {
    EntityKind.customExercise: 'custom',
    EntityKind.variant: 'var',
    EntityKind.openPlan: 'open',
    EntityKind.planItem: 'item',
    EntityKind.trainingPlan: 'plan',
    EntityKind.completedTraining: 'training',
  };

  /// 16 random bytes → 32 hex digits.
  static const int _idBytes = 16;
  static const int _byteValues = 256;

  @override
  String newId(EntityKind kind) {
    final buffer = StringBuffer('${prefixes[kind]}-');
    for (var i = 0; i < _idBytes; i++) {
      buffer.write(
        _random.nextInt(_byteValues).toRadixString(16).padLeft(2, '0'),
      );
    }
    return buffer.toString();
  }
}
