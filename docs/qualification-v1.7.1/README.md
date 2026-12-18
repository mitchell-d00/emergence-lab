# v1.7.1 user-journey smoke test and repairs

On 18 December 2026, Mitchell requested a human-style smoke test of all features and ergonomics, then specifically asked for the cellular purr to sound cat-like. Al performed an **AI-operated live user-journey walkthrough**, followed by controlled Chromium checks. This is not a human-participant study or a physical iPad/Safari listening result.

## Live starting point and observed stops

The initial live site served main `89d7b661935001ec961f08dfa0a9052157f99e5b`. All nine existing browser suites passed (771 checks), as did the four Node test files. The walkthrough still exposed issues beyond their coverage:

- Value-bearing slider labels contained an `output` before the slider. Without an explicit `for`, their accessible label attached to that output, leaving 37 sliders unnamed.
- Changing experiments could retain a notice about the previous experiment's sound, world or contradiction. The footer also still identified v1.5.
- After focusing a direction-pad button, the world keyboard handler ignored arrow keys and WASD because it excluded buttons.
- A four-beat count-in could briefly display five before its future audio-clock anchor.
- A live eight-step demo omitted six notes. Its [original exported report](initial-live-demo.json) records six **missed scheduling windows**, yet the screen described every omission as a voice-budget failure. Audio scheduling depended on visual frame callbacks.
- Selecting Purr-like in cells preserved the ordinary musical register. A controlled three-cell garden in the developing candidate produced about 330 Hz carriers. A low-register preset was needed for a rumble. The candidate capture, before the startup correction, also exposed a bug: each new purr modulator began at the oscillator default of 440 Hz and glided toward 25 Hz. The [initial purr capture](initial-purr-capture.json) retains intermediate values from newly started modulators alongside the actual carrier pitches.

## Walkthrough coverage

| Area | Live UI walkthrough | Repeatable checks |
| --- | --- | --- |
| Cellular music | Two-step blinker discovery, sound toggle, capture row, purr voice and composer settings | Rules, brushes, palettes, sound events, scales, voices and actual purr audio |
| Flocking/ecology | Wetland selection, food brush, canvas placement and stepping | Pan/brush switching, walls, food, niches, populations, ecology settings and touch |
| Seeded worlds | Hint, enlarged window, direction pad, restore view and maze selection | Walking, touch gestures, pinch/pan, discoveries, goals, saved progress and layout |
| Tile solver | Step, rewind, force a real contradiction, inspect conflict and recover | Pins, shape palette, constraints, rewind/random state, backtracking and portable files |
| Harmonics/instrument | Wave and pulse together, direct Hz, String pad, demo, follow practice and beat-game start/stop | Tuning, all voices, held/slide/multitouch keys, emergency stop, presets and tone-seeded shapes |
| Teaching games | Demo export, one correctly prompted follow note, beat-game controls | Self-playing lighted notes, chords, timed positive/negative controls, scores and result exports |
| Save/load | Downloaded a harmonic experiment and loaded it paused and silent | Validated snapshots across the models, rejected malformed files, preserved model/view state |
| Comparison | Froze A/B; changed X from 2 to 1.5; executed 60/60 ticks with separate results | Deterministic comparisons, unchanged main model, reports and bounds |
| Observations | Captured and downloaded a two-row CSV | Recorder limits, row settings, export and visibility behavior |
| Discoverability/portability | Mr E, descriptions, named palettes, play view and export controls | Desktop/tablet/phone overflow, appearance options, local JavaScript API and offline standalone over HTTP |

The table distinguishes direct UI interactions from scripted coverage. It does not mean every possible combination of settings was tested. Browser-extension metadata errors were separate from the application; the controlled checks record application page errors.

## Repairs

1. Explicitly associate all 37 slider labels with their controls. Keep the existing visible labels and values.
2. Replace stale cross-experiment notices, identify v1.7.1, retain keyboard walking after direction-pad focus, and bound count-in text by the selected meter.
3. Schedule audio from a short timer against the AudioContext clock independently of visual frames. Preserve visibility-related suspension and emergency mute. Describe each omitted demo step by its recorded reason. This cannot guarantee playback during arbitrary main-thread blocking or browser suspension.
4. Set a new purr modulator's frequency before starting it. Add **Cat-like purr garden**: low one-octave notes, 25 Hz amplitude modulation at 75% depth, fuller low overtones, long soft envelopes, slow phrases and surviving-cell events. The preset changes sound settings; cells and rules stay unchanged. Choosing only the voice still retains the user's pitches.

## Retained evidence and scope

`baseline-runs.json` and `baseline-browser-checks.json` retain the earlier passing runs. `initial-live-demo.json` and `initial-purr-capture.json` remain failures/diagnostics; they are not replaced by later results. The first two usability harness stops were navigation/setup mistakes (a closed metronome section, then trying hidden experiment tabs in instrument-only view). Those logs remain separate. The purr diagnostic was extended to inspect settled and initial oscillator frequencies rather than misclassifying a newly gliding modulator as a carrier.

Final regression: **806 browser checks passed across eleven suites**, plus all four Node test files, standalone freshness and whitespace checks. [Run inventory](runs.json), [summary](qualification.json), [source hashes](source-hashes.json), [slow-render controls](usability-qa.json) and [actual purr capture](purr-voice-qa.json) remain separate records. The slow-render control deliberately delays visual frame callbacks by 450 ms and checks actual scheduled demo playback. It measures a software boundary, not physical touch or speaker latency. The purr recordings tap the application's actual post-compressor Web Audio output; they are not microphone recordings or a listening study. Cat resemblance and the iPad's bass response still require listening.

Source/build verification and deployment/readback are separate observations. No direct `file:` or physical iPad/Safari qualification is added by these checks.

## Live wording follow-up

The full 806-check source is retained at `c8131c0fc2ad6a554b64be1330a3de69de329a11` and in `source-hashes.json`. Live readback then exposed two remaining generic sound messages: cellular sound referred to instrument keys, and the help paragraph always said pentatonic after a different scale was chosen. A wording-only follow-up makes the cellular notice and scale/voice explanation accurate, with an updated app cache key. Algorithms, sound settings and controls are unchanged by that follow-up. Its source/build and live readback are separate from the full-run snapshot.
