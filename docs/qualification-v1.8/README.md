# v1.8 · Continuous sound, event voices and Art + keys

20 December 2026. Author-directed engineering qualification; no new human
participants, acoustic calibration or health-effect claim.

## What changed

- Main, instrument and keyboard volume reach 100%; all still start at 20%.
- Tempo changes retain already sounding note envelopes and the near-term queued
  beat. Selecting a garden retunes cell voices without cancelling their tails.
  Event switches stay selected unless a preset explicitly supplies that switch.
- Births, survivors and deaths have independent voice overrides and levels.
  Main-voice inheritance and individual overrides follow the Pendulums bob-control
  pattern. Presets preserve those overrides. The bounded note budget rotates
  among enabled, nonempty event types; no cell events are invented.
- Art + keys keeps the sculpture, keyboard and live controls together. Ratio/Hz,
  brightness, voice, tempo and volume controls share the existing instrument.
  Freezing the sculpture does not mute its sound. The keyboard remains visible
  while its settings scroll. Closing the view preserves playback; Escape stops it.
- Stop/mute, page hiding and silent experiment loading keep their explicit
  boundaries. Scored practice still stops on tempo change; selected sound layers
  continue rather than being muted as a side effect.

`engine.js`, `fieldkit.js`, `music.js`, `guide.js`, `lessons.js`, the bounded
connection bridge and operation contracts are unchanged. Runtime changes are
in the UI/audio controller and presentation; the portable builds and connection
manifest are regenerated.

## First observations and repair

The baseline audio controller at `f440d645ff5871667ada5a199854e0bc5a32b412`
has the same tree as main `9e853030c1e4461cabb92b0fe817374c2687ad5f`.
[The retained probe](baseline-sound-cutoffs.json) observed a tempo change
rescheduling three active pulse carriers to stop immediately; the cell-tempo
change stopped one active source; the garden transition stopped two and reset
the selected survival switch. Audio permission itself still said enabled.
These are one authored software observation, not population estimates.

The controller had explicitly stopped pulse/cell groups during those control
updates. The repair preserves sounding envelopes, keeps a queued beat, retimes
the next unscheduled beat, and updates timbre/filter/relative-level controls
without rebuilding the active voices. The same control probe after the first
repair observed zero forced stops in those three transitions and retained the
survival switch. The permanent regression suite covers those boundaries.

The first combined-view smoke run caught a checkbox event-order defect:
input synchronization restored the old value before the change handler read it.
That miss remains in [the first report](first-combined-checkbox-stop.json) and [exception log](first-combined-checkbox-stop.log).
The mirror now commits on input before shared synchronization.

The legacy accessibility check then found ambiguous X-harmonic slider names,
and still expected the former 37 slider controls. The
[original stop](first-usability-stop.log) is retained. Sculpture mirrors now
have distinct accessible names; all 46 current value-bearing sliders retain
explicit associated labels. The same legacy keyboard-adjustment check passes.
An intermediate phone harness also tried to click a deliberately hidden duplicate
control after the compact layout changed; the final harness uses the visible
equivalent and retains the functional assertion.

## Checks and scope

- [72 audio/combined-view checks](audio-continuity-qa.json): all nine shared
  voices, nonzero PCM, tempo continuity, mute and permission boundaries, all
  listening presets, event voice routing, level muting, per-event purr modulation,
  old/new experiment-file compatibility, unity gain at 100%, direct Hz and ratios,
  visible sculpture updates, touch glissando and held notes, responsive layouts,
  Escape and the offline single-file view.
- Existing usability checks: associated names/labels, keyboard slider changes,
  slow-render demo scheduling, emergency stop and other module navigation.
- Existing purr and performance/API checks passed; the exact final local run list
  is [retained here](local-run-summary.json).
- The connected-workspace regression passed 22/22 authored checks using the real
  lab and native MPLPB runtime. Permissions, source support, withholding, export,
  stale/withdrawn/missing and partial-import controls remain in that suite.
- The instrument-panel, discovery, tone-studio and music-game suites passed
  during development. GitHub CI reruns the full configured set on the submitted
  candidate. Five Node test files and both generated-build freshness checks pass.

[Source hashes](source-hashes.json) identify the exact final local runtime and
test files. CI and the PR identify the containing commit and later publication.
The desktop, tablet, phone and landscape runs use Chromium and touch emulation.
They do not establish physical iPad/Safari behavior, subjective timbre quality,
calibrated acoustic output or every possible combination of settings. An optional direct `file://` navigation check was [blocked by this Cloud browser policy before execution](file-route-not-run.json); no bypass was attempted. The served self-contained edition and offline-no-runtime-request checks remain separate passes.

## Reproduce

```sh
node --test tests/engine.test.cjs tests/fieldkit.test.cjs tests/music.test.cjs tests/lessons.test.cjs tests/connections.test.cjs
python build.py --check
python build_connections.py --check
python tests/audio_continuity_qa.py
python tests/usability_qa.py
python tests/purr_voice_qa.py
python tests/performance_api_qa.py
python tests/connections_qa.py
```

Use the pinned browser dependencies from `.github/workflows/checks.yml`.
`python tests/audio_continuity_qa.py --base https://mitchell-d00.github.io/emergence-lab/`
checks the deployed UI separately. Nabu's owner-published registry must approve
the regenerated manifest digest before its public connection route is current.

## Emulated-screen captures

[Phone](art-keys-phone.png) · [Tablet](art-keys-tablet.png). These show the combined viewport; they are not physical-device or acoustic measurements.

A later live UI check found an untested art-side voice-selector race. See the [retained failure and separate repair](sculpture-voice-followup/README.md); the initial 72-check result and source hashes above describe the original candidate.
