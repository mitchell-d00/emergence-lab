# Emergence Lab

**Make music with cells, manage a tiny ecosystem, explore seeded worlds and shape patterns in 3D.**

[Open the browser lab](https://mitchell-d00.github.io/emergence-lab/) · [Play the instrument & music games](https://mitchell-d00.github.io/emergence-lab/?view=instrument) · [Download the single-file edition](https://github.com/mitchell-d00/emergence-lab/raw/main/standalone.html) · [JavaScript API](docs/JAVASCRIPT_API.md) · [Explore Nabu](https://nabu-observation-index.games-inc-5395.chatgpt.site/)

Five experiments run entirely in your browser. Each explains what you are seeing, what to try, and the rules underneath. Touch controls work alongside a mouse and keyboard. No account, uploads, model server or GPU framework is required. Try an optional mini discovery, open a reproducible recipe, save a complete active experiment, or compare two frozen copies with one declared change.

## Cellular music play view · v1.10

[Open cellular play](https://mitchell-d00.github.io/emergence-lab/?lab=life&view=play).
Keep the cells visible while mixing births, survivors and deaths with three large
switches, levels and garden selectors. **Original tinkling** restores the simple
birth melody without resetting the grid or interrupting a take. Expand **Record
performance** to capture the lab output, preview it and download an audio file.
No microphone or upload is used. Recordings live in the current tab until you
download them. [Sound, encoding limits and test scope](docs/SOUND_AND_LEARNING.md#cellular-play-and-performance-recording--v110).

## Cycle of life in tone · v1.9

The original birth-only tinkling remains the default. Below the cellular event
counters, optionally give births, survivors and deaths separate gardens, voices,
scale companion notes and levels. Hear any combination, sharing one key and scale.
Choose birth activity to set a bounded, smoothly changing tempo, or keep manual
BPM. Add an independent voiced beat if you want one. None of these sound settings
changes the automaton. [Mapping, limits and sound controls](docs/SOUND_AND_LEARNING.md#cycle-of-life-orchestra--v19).

## Choose an experiment

| Experiment | What it is | Try this first |
| --- | --- | --- |
| **Cellular music** | Conway’s Game of Life: simple neighbor rules produce colonies, oscillators and traveling gliders. Births can become musical notes. Edit birth and survival neighbor counts; death stays their explicit complement. | Plant a glider, step four generations, then try the bright palettes, pitch/prism colors, glow, scales and synth voices. Sound starts only after a gesture. |
| **Flocking / ecology** | A toy ecological management lab with local steering, food niches, refuges and three feeding levels. | Switch between meadow, wetland and reef layouts. Choose a brush to add food, walls, water, cover, grazers, browsers, hunters or apex predators. Reduce plant growth and watch the counts. |
| **Seeded worlds** | Connected rooms/corridors or a perfect maze, with a reachable exit and optional discoveries. | Trace a corridor, swipe a direction, tap a visible floor tile, or hold the direction pad. Investigate relics, springs, travelers and thickets. Change the world palette or reveal the map. |
| **Tile solver** | A Wave Function Collapse-style constraint solver. Neighboring tile ports must match. | Step through choices, rewind, inject a real contradiction and recover the checkpoint. Run tries retained alternatives when ordinary choices fail. |
| **Harmonic patterns** | A rotating 3D sculpture of two interfering standing waves, sampled in a cube. | Drag to rotate, pinch to zoom, tune the three frequencies and nodal thickness, and optionally hear the ratios. The formula is visible in the controls. |

Cellular automata and flocking demonstrate complex behavior arising from local rules. Harmonic pattern formation demonstrates wave interference under a chosen formula. The harmonic sculpture does not establish a universal physical law.

## Touch, walking and appearance

- One finger paints cells. Flocking starts in **Pan**, with a visible button palette for Pan, Wall, both foods, habitats, animals and Erase. Tap a named tool to activate it; Pan is green and the active brush is amber. Food, animals and habitat zones are spaced along brush strokes to avoid accidental piles.
- In **Seeded worlds → Walk**, trace a corridor starting near your explorer, swipe to take a step, or tap a visible floor tile to walk a legal path. A discovery or exit stops a tap-path. Hold the on-screen pad to repeat movement; release to stop. Arrow keys and WASD work too.
- **Pan** mode drags the world view without moving the explorer. The direction pad still walks. **Stop walking** cancels a queued path. Two fingers zoom; **Fit view** recenters. The explorer can be followed when zoomed.
- Harmonic patterns use one-finger rotation and two-finger zoom. Pause freezes the wave and automatic rotation.
- Choose **Night**, **Paper** or **High contrast** under Appearance. World palettes, an explorer color picker, Life palettes, glow/grid switches and harmonic colors affect presentation without changing rules. Shapes, named colors and shared canvas/legend swatches distinguish feeding roles, food, refuges, water and world discoveries. The flock palette repeats those colored symbols beside each tool name, including while a tool is highlighted as active.
- Sound is optional and gesture-activated. Device volume/mute settings still apply. Leaving the tab suspends audio and cancels queued walking; switching experiments mutes sound where appropriate.
- **Copy seed link** shares seed, experiment, map generator and the discoveries switch. World links also include size and optional goal; tile links include board size. They do not serialize habitat interventions, drawn edits, inventory or live progress. Use **Save, share & compare → Save experiment file** for the supported current model, settings, view and random state. World progress and seed/pin recipes remain available separately. Reproducibility is scoped to this generator version.
- `standalone.html` embeds the same CSS and engines with no runtime subresources. Downloaded-HTML handling depends on your browser/OS.

## Ecology: what the controls mean

Grazers (circles) eat ground food. Browsers (diamonds) eat canopy food, seek refuge and cannot be captured by hunters inside it. Hunters (triangles) eat herbivores; apex predators (stars) eat hunters. Water slows grazers and both predator roles. Meadow, wetland and reef supply different zone/barrier layouts; reef reuses the same abstract rules rather than simulating actual marine species.

In **finite mode**, eating restores energy, metabolism consumes it, energy depletion removes animals, and well-fed adults may reproduce through the seeded RNG. Population, birth, loss, feed and capture counts remain visible. Food growth and reproduction rates are adjustable. Turning finite mode off gives a respawn sandbox: captures relocate their targets, without starvation or reproduction. Adding/removing animals is an intervention, separate from births/losses. Reset repeats the selected habitat from its seed.

Device-friendly caps: 180 herbivores total (120 grazers / 80 browsers), 28 predators (20 hunters / 8 apex), 60 food patches, 250 wall points and 24 habitat zones. Removing nearby objects can also remove animals, as the brush label states. This is an exploratory toy model, not a calibrated ecological forecast.

## Worlds, encounters and rules

Worlds offer 21×15, 35×23 or 49×33 tiles, connected floor and a reachable exit. Each seed also gives the world a name and named discoveries. A perfect maze has one path between any two floor tiles. Discoveries use a separate seeded layer, so disabling them preserves geometry. Relics are free to collect; springs restore two supplies up to 20; travelers and thickets normally exchange one supply for one relic. In new worlds, restoring any spring makes later thicket searches free; a carried relic earns a traveler’s free exchange. Shrines exchange two supplies for two relics; outlooks reveal a wider area and mark an unfinished shrine. The journal records discoveries and resolved choices. Choices resolve at most once. Walking away leaves the discovery available. No combat, death or timer; inventory never locks the exit.

## Mathematical rules and bounds

Life is a 64×40 toroidal grid, defaulting to B3/S23. Edit Birth and Survival counts independently from 0–8; Death always remains the inverse of Survival. Presets include Conway, HighLife, Seeds and Day & Night. Counts, generation totals and the displayed rule update from the actual transition. Rule changes affect the next generation without reseeding. Cellular events trigger sampled, scale-constrained notes on a tempo grid, with at most four notes per beat and twelve cellular carrier voices. Harmonic sound multiplies a selectable musical root (default A2, 110 Hz) by the three ratios. Ratios can be fractional. Independent pulse and continuous-wave backgrounds can play beneath the 13-key touch/computer keyboard, with up to four held three-axis notes. Pitch glide smooths held-note changes. Pause freezes the visual waves, while held notes remain playable. Release keys, press Escape or use Stop all sound to stop voices. Hiding the page or leaving the module stops held voices.

The harmonic field is the mean of two separable standing waves, sampled at **14³ = 2,744 points**. The controls show its formula. Points with absolute field value below the thickness threshold form the nodal sculpture. Rotation is a view transform. Frequencies, phase and thresholds determine the visual structure; no physical units or material simulation are claimed.

The solver starts with a 6×4 learning board, with 12×8 and 18×12 sizes available. It uses twelve named edge-port tiles, minimum-domain choices, propagation and decision backtracking. Up to 80 rewind checkpoints include random state. **Force contradiction** temporarily pins incompatible adjacent tiles; **Recover** releases that pair and restores the checkpoint. It does not claim an impossible pinned pair became valid.

## Build and verification

Plain HTML, Canvas, JavaScript and Web Audio; Python’s standard library rebuilds the single-file edition.

```sh
python build.py
node --test tests/engine.test.cjs tests/fieldkit.test.cjs tests/music.test.cjs tests/lessons.test.cjs
python build.py --check
```

`engine.js` exports browser global `Emergence` and CommonJS engines. `fieldkit.js` supplies validated model snapshots, seven recipes and deterministic bounded comparisons; it also exports browser global `FieldKit` and CommonJS. `app.js` owns input, rendering and sound. The root files are ready for GitHub Pages **main → /(root)**. A successful source build and a live deployment are separately checked.

Optional interaction checks require Python Playwright and installed Chromium:

```sh
python -m pip install playwright==1.58.0
python tests/browser_qa.py
python tests/enhancement_qa.py
python tests/lab_qa.py
python tests/instrument_panel_qa.py
python tests/world_tiles_qa.py
python tests/discovery_qa.py
python tests/performance_api_qa.py
python tests/tone_studio_qa.py
python tests/music_games_qa.py
python tests/usability_qa.py
python tests/purr_voice_qa.py
```

The suites exercise real controls at desktop, tablet and phone sizes. Headless touch/audio checks are not physical iPad/Safari qualification or human listening. [Validation and retained stops](docs/VALIDATION.md).

## Patterns from Mitchell’s library

- [Adventure Seed](https://github.com/mitchell-d00/Adventure-Seed): legal tile movement, seeded exploration, visible discoveries and stopping travel for encounters.
- [Puzzle Parlour](https://github.com/mitchell-d00/Puzzle-Parlour): maze corridor tracing, swipe walking, touch surfaces and pan/pinch distinctions.
- [Pendulums](https://github.com/mitchell-d00/Pendulums): separate testable engines, bounded pixel ratio, fixed steps and visibility handling.
- [Mitchell Tech Calculator](https://github.com/mitchell-d00/Mitchell-Tech-V120.2-A-self-teaching-scientific-and-graphing-calculator-): explanatory controls and portable browser packaging.

These were source/interaction references, not imported runtime dependencies. Made by **Mitchell D. McPhetridge**. [MIT License](LICENSE).

## Mr E and keeping observations · v1.2

**Mr E** is a local written guide, with module explanations, touch/keyboard instructions, experiments to try and guidance for reading results. Focus or tap a setting for its explanation beside the control. It requires no AI service or network. The guide can be folded away.

For cellular experiments, Birth governs dead cells becoming alive; Survival governs living cells remaining alive. Checking a Death count clears its Survival count, and vice versa. A generation reconciles `live_after = live_before + births - deaths`. Seeds has no survival counts. Birth 0 can repopulate an empty grid. Manual painting and resetting remain separate from transition events.

Finite ecology also exposes birth-energy threshold, maturity age and energy per food bite, alongside metabolism, reproduction and plant growth. Starvation and predation losses are separate; introduced/removed animals remain manual interventions.

Capture observation rows or record once per visible-page second, up to 2,000 rows, then download CSV. Each row contains seed, module, current settings and measured state. It can include changing settings, paused states, multiple modules and resets; this is an observation log, not a complete replay or automatic controlled study. CSV seeds are escaped against spreadsheet formula interpretation. Rows stay local and are lost when the page is closed/reloaded unless downloaded.

Shared Life links include the B/S rule. Harmonic links include ratios, musical root/octave and instrument mode. View orientation, edits, sound permission, inventory and live state are not serialized. `guide.js` shares the exact role, food and encounter colors between rendering and the legends.

## A separate playable instrument · v1.3

The harmonic instrument now has its own always-visible performance panel, outside **Experiment controls**. Closing laboratory settings leaves the sound button, touch keys, harmonic faders, root/octave/glide, volume and emergency mute accessible. It sits beside the sculpture on larger screens and below it on phones.

[Open the direct play view](https://mitchell-d00.github.io/emergence-lab/?view=instrument) for the sculpture and instrument without the lab navigation, recorder or advanced settings. Opening play view or returning to the full lab carries the current ratios, musical root/octave, instrument mode and seed. Sound permission, live phase and held notes are not carried over: each navigation starts silent. The single-file edition supports the same `?view=instrument` route.

Mr E’s inline **play tips** are opt-in on the performance panel, so touching controls does not fill the playing surface with explanations. The lab’s written guide remains available separately. Instrument and lab sound/volume controls share one audio engine and stay synchronized. The main, instrument and keyboard volume sliders cover 0–100%, start at 20%, and remain linked.

Run `python tests/instrument_panel_qa.py` for the separate-panel, direct-view, touch-audio and offline checks. These use Chromium emulation, not physical iPad/Safari qualification or a new listening result.

## Richer worlds and an understandable tile lab · v1.4

**Seeded worlds** starts in a closer followed view. Visible Walk, Pan, Follow, Next-step hint and Enlarge buttons stay with the play surface. Walking interpolates between legal grid positions; a directional swipe can be held, and the pad repeats without the earlier extra initial delay. Release, Stop or Escape stops queued movement. Fit shows the whole layout. Enlarge fills the browser window through a portable layout; it does not depend on iPad browser fullscreen support.

Choose a pocket, journey or expanse world, with an optional relic hunt (three relics and exit) or cartographer goal (reveal 60% of floor and reach the exit). Every exit remains reachable without inventory, and you can continue exploring with an unfinished optional goal. Hints mark one next step and are counted. Changing the optional goal keeps current progress; changing the world size or generator regenerates it. Named shrines and outlooks join the original discoveries; supplies, relics and journal entries follow actual choices.

Save progress downloads a versioned JSON file with seed, dimensions, generator, explorer position, visibility, trail, inventory, discovery flags, active hint and journal. Load validates the entire candidate before replacing the current world. Current files declare `world-1.4`; unsupported generator versions are rejected. Saves omit presentation and camera settings. Nothing is uploaded.

**Tile solver** keeps a visible Select/Pan/Pin/Erase toolbar, a named 12-shape palette, rotate/place/clear actions and a cell inspector outside collapsible settings. Blue numbers count choices; green cells are resolved; red cells are impossible; amber corners mark user pins. The inspector lists current shapes, brush ports, local neighbor/border conditions and the first impossible cell. These local conditions are not a recorded causal proof of the full propagation chain.

Pin edits rebuild possibilities from the same seed and current pins. Contradictory pins remain until explicitly changed, erased, cleared or rewound. Rotating changes the brush; it does not silently alter a placed pin. A seed-and-pins recipe can be saved and validated on load; it restarts the solver, rather than restoring the complete execution history. Matching edges alone do not establish a connected walkable map.

The flock palette now repeats its canvas/legend symbols beside the names, retaining the colors on a dark swatch even when active. Run `python tests/world_tiles_qa.py` for the world and tile workflows. Release assets have a `v=1.4` URL suffix; the offline builder embeds them without runtime fetches.

Each cached experiment keeps its own actual seed; returning to it restores that seed in the input. Tile recipes export the board’s seed, so work in another module cannot silently relabel its source.

### Collapsed-settings layout · v1.4.1

Closing Experiment controls releases the settings column, expands the play area and moves the compact reopen bar above it. Opening it restores the usual layout. Resizing preserves the viewed location and world following without regenerating the experiment or clearing progress. The separate harmonic instrument remains visible in both layouts.


## Discover, preserve and compare · v1.5

### A first discovery, then your own experiment

Each module has a short optional task and a reproducible starting recipe. **Start mini discovery** opens it paused and silent. **Return to previous experiment** retains one earlier model, its settings and view per module in this tab. Restarting a recipe resets that task’s completion condition. Save a file before closing/reloading to retain work durably.

The seven recipes include a blinker, a glider, a sheltered nursery, linked world discoveries, an edge-matching example, an impossible user-pinned pair, and a 1:2:4 harmonic sculpture. A nursery is a starting condition to investigate; it is not advertised as a proven stable ecosystem. Challenges report only their implemented measurable condition: recurrence, translation, retained populations after 20 simulated seconds, a linked action in the journal, a solved board, or a detune-and-return interaction. They do not score understanding.

### What changed, and why?

Open the panel below the experiment. Cellular transitions show births, survivors and deaths, with a colored pulse and bounded history. Ecology charts actual species and food counts against simulated time, separating starvation, predation and interventions. No illustrative data fills an empty history. Up to 180 distinct samples are retained in the tab; resets start a new chart segment.

The tile engine records up to 300 actual domain reductions from its latest propagation. Each names the source cell, target, edge constraint, removed shapes and before/after count. Cyan/pink outlines mark the first recorded source/target pair. This is a local propagation trace, not a minimal explanation of every conflict’s original cause. A direct boundary conflict can occur before any neighbor reduction.

### Portable active experiments

**Save experiment file** exports `emergence-experiment-v1` / engine `1.5` JSON. The lab accepts at most 2 MB, validates before replacement, and starts imported work paused and silent. Files contain the active model, its seed/random state, settings and view:

| Module | Preserved model state |
| --- | --- |
| Cellular | Cells, ages, masks, generation and transition counters |
| Ecology | Animals/velocities/energy, habitats, walls, food, parameters, counters and RNG |
| Worlds | Geometry recipe, position, visibility, trail, inventory, current encounter, linked discoveries and journal |
| Tiles | Current domains, pins, solver decisions, RNG, conflict checkpoint and latest propagation trace |
| Harmonics | Ratios, phase/time, musical controls and view rotation |

Audio nodes/held notes, past tile rewind history, queued walking, chart history, observation CSV rows, A/B reports, guided-task progress, the Return checkpoint and other cached experiments are excluded. The file declares these exclusions. A tile import can continue solving/recovering, with new rewind history beginning after load. This is a model checkpoint, not an authenticated record of who performed earlier actions.

### A/B comparison bench

Freeze the actual current model. A retains it; B receives one declared intervention. Every run restores both copies from that checkpoint and advances 1–120 requested steps. Reports list actual executed actions, both final states, the frozen input, declared values and measured series. Neither copy changes the main experiment.

- **Life:** toggle survival at two neighbors; all other rule counts remain fixed.
- **Ecology:** vary plant growth, metabolism or reproduction; advance fixed 1/60-second ticks.
- **Worlds:** vary future reveal radius, following the same legal route toward the exit; leave encounters unresolved.
- **Tiles:** change a pin at the cell selected when freezing. A changed pin rebuilds B from its seed and user pins, as in the main workbench; A continues from its frozen solver state. This compares the pin-edit workflow, not a pin-only effect holding prior solver decisions fixed.
- **Harmonics:** vary one ratio, holding phase advancement fixed. Near-node counts use a declared fixed `0.18` threshold, independently of the main appearance slider.

A completed or exhausted model can execute fewer actions than requested. One deterministic contrast does not establish a general ecological, physical or causal finding. Save the JSON report to inspect or repeat the comparison with the same engine.

### Connected worlds and compatible saves

The exit remains reachable without completing encounters. New `world-1.5` saves preserve the current encounter message and the linked-discovery setting. Loading an earlier `world-1.4` progress file preserves its independent encounter behavior and geometry; it does not retroactively award new consequences.

### Mining Mitchell’s GitHub

All 56 owned repositories were catalogued at pinned revisions. Focused implementation reading covered 14 applications/frameworks. [Source map and adaptations](docs/REPOSITORY_MINING.md) · [complete repository index](docs/repository-mining.json). This records the actual review scope; it does not claim that every source file or external test suite was reviewed or executed.


## Art, touch and programmable experiments · v1.6

The harmonic keyboard is now a continuous piano with raised black keys, note names and computer-key hints. Slide a finger between notes for immediate glissando; each finger owns its own chord, so another finger can keep holding. Up to four held notes use three harmonic voices each, with brief release tails. Repeated slides retune the same oscillators instead of accumulating audio nodes. Lift, pointer cancellation, leaving the keyboard, changing modules, hiding the page and Escape release notes. Stop all sound disables sound until explicitly enabled again.

**Enlarge keys** opens a portable full-window keyboard with its own stop button, colors and voice control. Restore or Escape returns to the instrument. The tablet layout stacks the sculpture and instrument to give the keyboard more width. Classic, Prism and Midnight key colors retain note labels and pressed-state contrast. On narrow phones, enlarge and landscape orientation give wider key targets. The Web Audio context requests interactive latency; device/browser latency still varies.

Soft sine, Warm triangle, Glass bell and Mellow reed are synthesized timbres, available to the instrument and cellular birth sounds. Bell and reed use fixed periodic-wave spectra, rather than sampled acoustic instruments. The live key readout shows note names and frequency **targets** derived from the musical root and harmonic ratios; it is not a microphone measurement or an acoustic calibration.

Cellular music adds Orchid and Citrus palettes and a visible Plant / Erase / Glider / Blinker / Ring brush palette. Fine, broad and bold pens span 1, 3 or 5 cells. Pattern stamps rotate and add to the existing grid; they clip at its edges. Repeated stamps are spaced along a drag. Stamping does not clear the garden, change the B/S rule or count as a simulated birth/death. The named shapes' later behavior depends on the chosen rule. Rose Quartz and Arctic colors also join the harmonic sculpture.

An AI with browser execution tools can use **`window.EmergenceLab`** to discover settings, create seeded experiments, load portable checkpoints, advance exact steps, inspect measurements and run reproducible A/B contrasts. New experiments use the same five models and files as the touch UI. [API guide and examples](docs/JAVASCRIPT_API.md). Everything remains browser-local, including the offline edition.

Run `python tests/performance_api_qa.py` for real pointer sliding, multi-touch voice ownership, cancellation/mute, pattern brushes and the API. The checks use Chromium touch emulation and actual Web Audio oscillators; they do not establish physical iPad/Safari performance or human listening quality.


## A layered tone studio that teaches · v1.7

**Continuous wave** and **Pulsed notes** are independent checkboxes underneath the touch keyboard. Keep either or both playing while you slide notes and hold chords. The pulse now has a **30–240 BPM metronome**, tap tempo, optional first-beat accents and 1–6 beats per bar. Its bouncing ball follows scheduled Web Audio time. Pause freezes the sculpture while background audio keeps its own clock; Stop all sound and Escape stop the sources.

Blend nine synthesized voice choices, shape brightness/attack/release, or try Night drift, Somber strings and Cat-like purr. Choose musical-root/XYZ ratios or direct X/Y/Z frequency targets. The purr separates 25 Hz modulation from its 40/60/80 Hz carriers. These are listening presets, with no therapeutic-frequency claims. [Acoustics, implementation and sources](docs/SOUND_AND_LEARNING.md).

Tone reaction gives the same sorted frequency set the same repeatable geometry tag. Combining keys makes a new tone combination. Choose cloud, orb, ring or ribbon; retain the last shape for inspection, or let it follow release. Wave phase and view settings remain part of the complete image. New sound/view settings travel in experiment files and play-view links, which open silently.

Cellular music gains somber/minor-pentatonic, Dorian, whole-tone and chromatic choices; root/register/tuning, tempo, rhythmic subdivision, arpeggios/chords, note density, envelopes and event/voice-layer checkboxes. Sound presets do not change cellular rules or reseed the grid.

### Learn with a ball and lighted keys

Open **Play & learn** in the instrument:

- **Demo:** the piece plays itself while the matching keys light up and the ball keeps time. Slow it down to follow along.
- **Follow the lights:** free time; the next key or chord waits for you.
- **Timed challenge:** play the highlighted notes against the audio clock.
- **Beat timing game:** a one-bar count-in and sixteen taps, using the large button or Space.

Six teaching arrangements run from a two-note exercise through Twinkle, Frère Jacques and an Ode to Joy theme, then original chord and syncopation studies. They fit the existing 13-key keyboard and transpose with its root. Start opens the large keys with a visible stop button. Saved practice results distinguish hits, missed targets, extra attempts, software timing offsets and any demo audio omissions. These summaries are not calibrated human-skill assessments.

AI guides can inspect `EmergenceLab.lessons()` and register a validated score with `EmergenceLab.addLesson(score)`. Save/load teaching-score JSON to bring your own tune. Scores stay local, have bounded notes/durations and cannot overwrite built-ins. [API reference](docs/JAVASCRIPT_API.md).

Additional checks: `node --test tests/music.test.cjs tests/lessons.test.cjs`, `python tests/tone_studio_qa.py`, and `python tests/music_games_qa.py`. Desktop/tablet/phone automation is separate from physical iPad, listening or medical validation.

## Usability smoke test · v1.7.1

A live, AI-operated walkthrough found unnamed sliders, stale notices after changing experiments, and demo notes missing their scheduling window under load. All 37 value-bearing sliders now have explicit labels. Sound scheduling uses a short timer and the audio clock independently of visual frames; demo omissions retain their actual reason in both the screen message and saved report. Keyboard walking continues after focusing the direction pad, the count-in stays within the chosen meter, and the footer identifies this release.

[Walkthrough, original demo result and regression evidence](docs/qualification-v1.7.1/README.md). This is software and usability evidence, with emulated tablet/phone controls. Physical iPad/Safari feel, output latency and listening remain user checks.

**Cellular cat-purr check:** choose **Cat-like purr garden** in the listening presets, then enable sound. It uses a low one-octave register (about 33–58 Hz at A4 = 440 Hz), a 25 Hz amplitude pulse, fuller low overtones and long soft notes. Surviving cells can sustain the texture. Selecting only the Purr-like voice retains your current musical pitches. The preset changes sound settings, not cells or rules.

## Connect through Nabu

[Open the connected workspace](https://mitchell-d00.github.io/emergence-lab/connected-workspace.html) · [Discover it in Nabu](https://nabu-observation-index.games-inc-5395.chatgpt.site/connections/) · [Adapter contract](docs/NABU_CONNECTIONS.md).

The tool-hosted workspace combines a portable Nabu client/registry snapshot with an explicit browser connection to the existing lab and native MPLPB reader. Approve the session, run a bounded silent glider comparison, and separately choose whether to save its reported result in a new native collection. Strict questions use the actual imported record ID; native support remains distinct from receipt integrity and from independently reproducing an experiment. Download run/log JSON and a native source-collection backup.

Using the tools’ own origin avoids the cross-site embedded-storage refusal retained in the qualification record. The reader's storage gate and proof rules are unchanged. Browsers can partition storage between contexts, so use collection exports for portability. OneOwner's automatic adapter remains not run. The original lab, portable standalone edition and individual APIs still work independently.

Build the lab and capability manifest with `python build.py`; package the checked Nabu snapshot with `python build_connections.py`. Their `--check` options detect stale outputs. The common protocol uses ordinary JSON contracts and MessageChannel; no model provider, account or secret API key is required. Initial engine loading needs network, and the adapter expects MPLPB at its documented same-origin path. A completely disconnected multi-app installation is not asserted.

## v1.8 · Play the pattern and see it change

**Art + keys** opens a combined sculpture, keyboard and live-control workspace without reloading or muting the instrument. The art-side X/Y/Z, brightness, pulse-tempo, voice and volume controls operate the same settings as the instrument panel. X/Y/Z follows the selected ratio/direct-Hz mode. Freeze the sculpture's phase while continuing to play, then change a ratio or note to inspect the resulting pattern. The view adapts to tablet, phone and landscape screens; a direct link is `?lab=harmonics&view=performance`.

Cell births, survivors and deaths each have a voice override and level control. **Use main voice** follows the shared sound; individual choices survive garden presets, like the individual-bob overrides in Pendulums. Enabled event types take turns when the note budget cannot represent every cell event. No events are invented to fill a quiet grid. Surviving-cell notes can sustain an otherwise settled pattern.

Tempo and garden changes preserve existing note envelopes. Garden presets keep event switches unless that preset explicitly supplies one. A tempo change still ends an active scored round so one score does not mix timing contracts, while its selected sound layers remain enabled. Stop all sound, Escape, page hiding and loading an experiment keep their explicit stopping behavior. Main, instrument and keyboard volume now span **0–100%**, with the same **20%** starting level.

[Sound-continuity repair and qualification](docs/qualification-v1.8/README.md) retains the original cutoff observations and the separate candidate checks. Automated PCM/source tests do not constitute calibrated listening or physical-device certification.
