# Cycle of life in tone — v1.9 qualification

User requirement: preserve the enchanting original birth-only tinkling, then add opt-in gardens and companion notes for births, survivors and deaths; optionally derive musical tempo from birth activity and add an independently voiced beat.

The default remains birth-only, garden `main`, counter `off`, manual 90 BPM and beat off. The simulation engines and snapshot format are unchanged. Each part can choose a separate sound/register garden, while retaining the shared root and scale. Three switches and quick mixes cover all seven nonempty event combinations. Voice/companion/level controls are expandable; the controls live beside the measured event counters rather than inside the long sidebar.

## Recorded checks

- [35 new Chromium/Web Audio checks](life-orchestra-qa.json): default permission/settings, seven real event mixes, independent gardens, in-scale companions and exact scheduled-frequency readouts, purr modulation, quick mixes, optional voiced beat without event notes, turning beat off, bounded activity/manual tempo, silent save/load, legacy opt-out defaults, module boundaries, tablet/phone touch labels and portable edition.
- [76 continuity and combined-view checks](audio-continuity-qa.json) passed on this candidate.
- [Node tests](final-node.log) passed across five files, covering simulation engines, musical mappings, contracts, procedural state and lessons.
- The existing usability suite passed with 47 labeled value-bearing sliders and no horizontal overflow on its three emulated viewports.
- Both generated-artifact freshness checks passed. The configured GitHub checks rerun against the containing commit; merge/deployment and live checks are separate observations.

[Default comparison](default-parity.json) preserves the previous musical module at source `12585daf95d2566452490a6e84ddc09ea9ac699e`. All 122,976 sampled single-melody pitch cases matched it and every legacy musical default matched. Reproduce offline with `node docs/qualification-v1.9/compare-default.cjs`. This is equality of the tested mappings/defaults, not a calibrated listening comparison.

[Exact source files](source-hashes.json) identify the candidate used for the recorded browser checks. The API's `lastScheduled` records are scheduling observations, not microphone measurements; they include note names/frequencies, source generation and audio-clock onset. Audio remains gesture-enabled and budget-bounded.

## Limits

Birth rate here estimates latest births × configured generation speed; it is not a wall-clock census under rendering lag. The declared exponential mapping targets 40–180 BPM with a 0.8-second easing time constant and does not affect cells or their rules. Zero actual events schedule no event note. The independent beat is explicitly optional synthetic audio and may continue while the grid is paused. Old experiment files receive off/default values for new features and load paused/silent.

Physical iPad/Safari, calibrated acoustic output and subjective musical quality were not tested. The visible Cloud browser check confirmed independent part selection, birth tempo, an independent flute beat and return to birth-only mode. Screenshots are emulated viewports. No new general scientific or health claim is made.

Packaging follow-up: the first packaged comparison command used a path one directory too high and stopped with `MODULE_NOT_FOUND` before running any comparison. The corrected `../../music.js` path was then executed from this checked-in package and reproduced all 122,976 matches. This was a replay-script packaging fault; the original comparison result came from the separately executed workspace script.
