# Validation and boundaries · v1.2

The current expansion adds editable cellular rules, explicit population settings, a playable harmonic instrument, Mr E, colored legends, a visible Pan/brush palette and bounded CSV observation recording. Prior [v1.1 qualification](VALIDATION-v1.1.md) and its [runtime hashes](qualification-v1.1.json) remain separately retained.

## Current checks

Fourteen pure-engine tests cover all nine neighbor counts for birth/survival, atomic rejection of invalid counts, known default Conway behavior, different presets, exact birth/survivor/death reconciliation and reset behavior, along with seeded maps, solver and ecological rules. Ecological contrasts exercise reproduction energy/maturity thresholds, feeding gain, starvation and predation loss accounting.

The current browser suites include the existing 48 baseline checks and 72 expansion checks, plus 88 lab checks across desktop, tablet and phone touch contexts. Lab checks use real Web Audio oscillators to observe three-voice drones, slider/root retuning while visual phase is paused, touch and computer-key hold/release, and Escape mute. They check matching legend colors, one active named palette tool, safe Pan by default, actual brush placement, editable complementary rules, focused help, shared rule links and downloaded CSV contents. CSVs retain the settings and measured values at observation time, rather than claiming a full-state replay.

These are headless Chromium checks, not physical iPad/Safari qualification or human listening validation. Mitchell’s earlier report that sliding #5’s settings could be played musically motivated the dedicated instrument controls. No broader listening or device result is inferred from that report.

The standalone document embeds Mr E, keys, engines and appearance without runtime requests. It is exercised over HTTP and then with networking disabled. Direct downloaded-file launch remains NOT_RUN here because of the earlier Cloud browser policy denial; that record is retained in v1.1.

## First stops and separate corrections

- The initial new starvation fixture left edible food beside an animal whose energy had been forced below zero. Feeding occurs before starvation, so the animal recovered and the assertion failed. The fixture now removes food before asserting starvation; the product update order was unchanged.
- Context help initially moved a single paragraph from above one control to another during pointer focus. A checkbox tap failed to take effect. Separate fixed help anchors and a fixed-height top hint stopped that movement. A follow-up baseline then exposed help being inserted inside a paired-button row, moving the Force contradiction button during its tap. Help now attaches after the whole button/seed group. These were interaction defects in the unshipped draft; the resulting checks passed after the separate layout corrections.
- The first and follow-up browser diagnostics are retained under [diagnostics](diagnostics/v1.2-baseline-first.txt), including the [second baseline](diagnostics/v1.2-baseline-second.txt) and [initial rule-control stop](diagnostics/v1.2-lab-first.txt). They identify those observations, not a full archived pre-repair source revision.

## Limits

The ecological rates are illustrative, not fitted to real species. The standing-wave formula is a chosen dimensionless construction. Recorded settings and finite tests do not establish every possible composition, seed or device. No new handoff occurred; Imp is not an activity log for these changes.
