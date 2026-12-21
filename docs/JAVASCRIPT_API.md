# JavaScript experiment API · v1.0

[Worked script](examples/glider-api.js) · [Initial experiment](examples/glider-initial.experiment.json) · [After four generations](examples/glider-after-four.experiment.json) · [A/B report](examples/glider-survival-comparison.json) · [Retained execution](examples/execution.json)

Use `window.EmergenceLab` in the loaded lab or single-file edition. A browser-capable AI can call it through its page execution tools; a person can use the browser console. It is a browser-local interface. Open an experiment file in the touch UI to continue the same model.

```js
const lab = window.EmergenceLab;
lab.describe(); // methods, five modules, UI setting IDs/options, bounds and units
lab.pause();

// Make a new experiment without replacing the visible one.
const garden = lab.create({
  module: 'life',
  seed: 'a-small-journey',
  rules: {birth: [3], survival: [2, 3]},
  cells: [[21, 19], [22, 20], [20, 21], [21, 21], [22, 21]]
});

lab.load(garden); // visible lab switches to it, paused and silent
const result = lab.advance(4); // four exact generations
console.log(result.executed, result.measurement);
const checkpoint = lab.read(); // JSON-compatible portable experiment file
```

`create()` inherits the currently selected UI settings for that module, then applies the supplied `settings` and `rules`. The returned packet freezes those settings, the model and its random state. Save that whole packet to reproduce a run after someone changes the controls. Life's explicit `rules` update Birth, Survival, Death and the displayed preset together; they take precedence over corresponding setting overrides. Supplying `cells` replaces the initial random grid. Without it, the selected starting density is used.

Each module has a fresh seeded constructor. Experiments made through this API use the five existing engines; new simulation kernels can be implemented in `engine.js` and integrated as modules. The public `Emergence` and `FieldKit` exports also support lower-level model work.

## Inspect, create and load

| Call | Result / effect |
| --- | --- |
| `describe()` | Version, module IDs, current control schema, comparison parameters, limits and tick units. |
| `read()` | Detached JSON checkpoint of the active experiment, settings, camera and declared omissions. |
| `observe()` | Current measured state and settings, using the observation recorder's format. Does not add a CSV row. |
| `create({module, seed, settings?, rules?, cells?})` | Validated new checkpoint; leaves the visible experiment untouched. Setting values use UI IDs and strings, except checkboxes use booleans. `rules` and `[x,y]` cell pairs apply to Life. |
| `load(checkpoint)` | Validates before replacing the visible model; starts paused and silent. Returns an observation. |
| `pause()` | Pauses simulation, stops sound and walking. Returns an observation. |
| `recipes()` | The seven built-in recipe descriptions and tasks. |
| `openRecipe(id)` | Opens a recipe in the visible lab, paused and silent, retaining the usual one-level Return checkpoint. |

The `read()` format is the same `emergence-experiment-v1` / model engine `1.5` file used by **Save experiment file**. This release adds appearance and brush controls, with explicit defaults when older v1.5 files omit those new fields. Loading validates settings, their range/step and their agreement with the model. Unknown fields in the settings are rejected. Audio nodes, held notes, past rewind history and other exclusions remain listed in each packet.

## Advance and compare

```js
const lab = window.EmergenceLab;
lab.load(lab.create({module: 'boids', seed: 'two-habitats', settings: {
  environment: 'wetland', ecology: true, growth: '2', metabolism: '1'
}}));
const frozen = lab.read();
const second = lab.advance(60); // 60 × 1/60 seconds

// Pure comparison: both copies start at the supplied checkpoint.
// It does not change the live model or grant sound permission.
const contrast = lab.compare({
  base: frozen, parameter: 'growth', value: 0, steps: 120
});
console.log(contrast.executedA, contrast.executedB, contrast.seriesA, contrast.seriesB);
```

`advance(count = 1)` accepts 1–600 actions per call. It pauses and silences the live simulation, then returns `{module, requested, attempted, executed, measurement, experiment}`. Life advances generations. Ecology and harmonics advance fixed 1/60-second model ticks, independently of display speed. The tile solver advances decisions/propagation/backtracking; an exhausted or complete solver can execute fewer actions than requested. `attempted` includes a solver call that could not advance.

`compare({base?, parameter, value, steps = 60, cell = 0})` accepts 1–120 comparison steps and returns the same report as the A/B workbench. Omitting `base` freezes the current experiment for that call. Discover supported parameters through `describe()`. For tiles, `cell` is a zero-based index and changing a pin rebuilds B from its seed/pins while A retains prior solver decisions. For worlds, both copies follow the same legal exit route with different future reveal radii. These are the workbench's declared contrasts, not blanket causal claims.

Use bounded calls from an AI loop and inspect each result before requesting another. Nothing runs in a background job after the page closes.

## Walk and choose explicitly

```js
lab.load(lab.create({module: 'maps', seed: 'quiet-reach'}));
const moves = lab.walk([[1, 0], [0, 1]]); // directions, not teleport coordinates
console.log(moves.executed, moves.observation);
// Only when an encounter is pending:
// lab.resolveEncounter(true); // investigate
// lab.resolveEncounter(false); // leave for later
```

`walk()` accepts up to 600 orthogonal `[dx,dy]` unit moves. It stops at a blocked move, encounter or exit and reports actual execution. It never chooses an encounter option automatically. `resolveEncounter()` requires an active encounter and an explicit boolean. Current geometry and discoveries can be inspected by restoring a detached `read().model` through `FieldKit.restore()`; that pure copy cannot mutate the live lab.

## Example: repeat a frozen contrast

```js
const base = lab.create({module: 'life', seed: 'blinker',
  rules: {birth: [3], survival: [2, 3]}, cells: [[20,20], [21,20], [22,20]]});
const request = {base, parameter: 'survival2', value: 0, steps: 2};
const first = lab.compare(request);
const repeat = lab.compare(request);
console.assert(JSON.stringify(first) === JSON.stringify(repeat));
// Inspect both actual outcomes. Repetition of this frozen case is the claim.
```

The API does not accept source code in JSON, contact an AI provider or expose a network endpoint. Calls operate in the current page. Browser tools or locally supplied scripts provide the AI connection. Simulation automation is silent; a user gesture still controls sound permission. The keyboard can be played by pointer or computer keys, while Escape and **Stop all sound** release voices.

The worked script above was executed through this API. After four Conway generations, the five-cell glider moved one cell right and down. The separate survival-at-two contrast retained five living cells in A and two in B at generation four. The saved inputs, full model outputs, measured series and source hashes let a reader inspect that specific result. Download either experiment JSON and load it through **Save, share & compare → Load experiment file**.


## Tone recipes and teaching scores · lab v1.7

`describe().soundPresets` exposes validated listening-preset settings. Read back `observe().measurement.carrier_targets_hz`, `tone_seed` and `retained_tones_hz` to inspect the tone recipe. Carrier targets and modulation rates are separate; none are medical-effect labels. Both background layers can coexist with keys; `instrument-mode` accepts `keys`, `drone`, `pulse` and `both` in portable settings.

```js
const presets = lab.describe().soundPresets;
const purr = lab.create({module: 'harmonics', seed: 'my-purr',
  settings: presets.harmonics.purr.settings});
lab.load(purr); // still silent until a gesture enables sound

lab.lessons();
lab.addLesson({
  id: 'my-three-notes', title: 'My three-note tune', source: 'My original score',
  beatsPerBar: 4, difficulty: 'First steps',
  events: [{notes: [0], beats: 1}, {notes: [2], beats: 1},
           {notes: [0, 4, 7], beats: 2}]
});
```

Then choose the registered tune under **Play & learn**, and start Demo or Follow with a gesture. Scores accept 1–256 events, 0–4 distinct relative notes per event (offsets 0–12), durations 0.25–8 beats in quarter-beat units, and up to 512 total beats. An empty note array is a rest. IDs are unique; built-ins cannot be replaced. Custom scores/practice rounds are separate from experiment snapshots and can be exported through their own controls. [Sound and learning methods](SOUND_AND_LEARNING.md).

## Per-event music and the combined view · v1.8

`describe()` exposes the current volume bounds (0–100) and the cellular event
settings. In a Life experiment, `life-birth-voice`, `life-survival-voice` and
`life-death-voice` accept `main` or a voice listed by the corresponding selector;
`life-birth-level`, `life-survival-level` and `life-death-level` accept 0–100.
`main` follows the shared `waveform`. Individual overrides survive garden presets.
The controls and their values are included in `read()` and experiment files.
Older files without these fields load with `main` and 100 for the new parts.

The `?lab=harmonics&view=performance` URL opens the Art + keys UI. Its controls
operate the original instrument settings, rather than another synthesis engine.
This adds no remote execution surface. API creation, loading and advancement
still run silently, and sound still requires a user's gesture.

## Optional Life gardens and activity tempo · v1.9

For each `kind` in `birth`, `survival`, `death`, `life-<kind>-garden` accepts
`main`, `purr`, `bright`, `somber`, `glass` or `soft`; `life-<kind>-counter`
accepts `off`, `2`, `4` or `octave`. Existing voice `main` now follows that
part's garden voice, falling back to the shared waveform for garden `main`.

`life-tempo-source` accepts `manual` or `births`. The optional `life-beat` switch
is independent of the three event switches; `life-beat-voice`, `life-beat-note`
and `life-beat-level` set its voice, scale note and 0–100 relative level.
Use `describe()` for the declared selector options and current limits.

`observe().measurement.sonification` includes the tempo source, estimated birth
rate, target/effective BPM, sound permission state and the last scheduled
notes per part (`midi`, `hz`, `generation`, `atAudioSeconds`). These are runtime observations;
last notes and an in-flight audio clock are not resumed from an experiment file.
Readouts and observation rows distinguish this estimate from raw event counts.

Old files without the new fields load with shared gardens, single melodies,
manual tempo and the optional beat off. `create`, `load` and `advance` remain
silent. The original model snapshot/engine format remains 1.5.

## Cellular play and take metadata · v1.10

`?lab=life&view=play` opens the dedicated cellular mixer. Its `data-life-mirror`
controls point at the existing `event-*`, `life-*-level`, `life-*-garden`,
`music-bpm` and `volume` settings. Mirrors are excluded from experiment settings
and schema validation; they are not a second set of state. The model snapshot
format remains 1.5 and the API protocol remains 1.0.

`observe().measurement.sonification.recording` reports availability, recorder
state, elapsed duration, encoded byte count, stop thresholds, errors and metadata
for the current take. It contains no Blob, local object URL or audio permission.
`describe()` lists the play-view routes and recording scope. `create`, `load`,
`advance` and `pause` do not start sound or recording; operations that silence an
active session also finish its take. Audio is not included in `read()` or an
experiment JSON save.

The reusable `LabCapture.Capture` helper in `capture.js` accepts an already-running
AudioContext and an app-owned output node. The UI passes its post-master dynamics
compressor after the user's recording gesture. No microphone or remote service
is involved. [Recording limits and format qualification](SOUND_AND_LEARNING.md#cellular-play-and-performance-recording--v110).
