# v1.7 candidate qualification

**771 browser checks** passed across nine suites, with four existing/new Node test files, syntax, standalone freshness and whitespace checks. Final deployment is a separate observation.

The initial full-run inventory retains its two timing-related stops. The sound suite was corrected to wait for an actual pulse overlap instead of sampling one fixed instant. Timing controls use the first scheduled beat of the round, including beats that have ended, and run without a second active lab. Actual tap timestamps allow one BPM of rounding tolerance between instrumentation and handler clock reads. Game timing windows were not widened. The final game run also covers a leading rest before a held chord.

Existing model/state/portability regression results and new audio/game results have separate report files. Tests validate software behavior and controlled inputs, not human rhythm ability, perceived soothing, physical iPad latency or medical effects. The implementation/source boundaries and references are in `../SOUND_AND_LEARNING.md`; layout stops and their corrections are retained under `../diagnostics/v1.7-layout/`.
