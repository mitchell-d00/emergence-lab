# Emergence Lab

**Make music with cells, manage a tiny ecosystem, explore seeded worlds and shape patterns in 3D.**

[Open the browser lab](https://mitchell-d00.github.io/emergence-lab/) · [Download the single-file edition](https://github.com/mitchell-d00/emergence-lab/raw/main/standalone.html) · [Explore Nabu](https://nabu-observation-index.games-inc-5395.chatgpt.site/)

Five experiments run entirely in your browser. Each explains what you are seeing, what to try, and the rules underneath. Touch controls work alongside a mouse and keyboard. No account, uploads, model server or GPU framework is required.

## Choose an experiment

| Experiment | What it is | Try this first |
| --- | --- | --- |
| **Cellular music** | Conway’s Game of Life: simple neighbor rules produce colonies, oscillators and traveling gliders. Births can become musical notes. | Plant a glider, step four generations, then try the bright palettes, pitch/prism colors, glow, scales and synth voices. Sound starts only after a gesture. |
| **Flocking / ecology** | A toy ecological management lab with local steering, food niches, refuges and three feeding levels. | Switch between meadow, wetland and reef layouts. Choose a brush to add food, walls, water, cover, grazers, browsers, hunters or apex predators. Reduce plant growth and watch the counts. |
| **Seeded worlds** | Connected rooms/corridors or a perfect maze, with a reachable exit and optional discoveries. | Trace a corridor, swipe a direction, tap a visible floor tile, or hold the direction pad. Investigate relics, springs, travelers and thickets. Change the world palette or reveal the map. |
| **Tile solver** | A Wave Function Collapse-style constraint solver. Neighboring tile ports must match. | Step through choices, rewind, inject a real contradiction and recover the checkpoint. Run tries retained alternatives when ordinary choices fail. |
| **Harmonic patterns** | A rotating 3D sculpture of two interfering standing waves, sampled in a cube. | Drag to rotate, pinch to zoom, tune the three frequencies and nodal thickness, and optionally hear the ratios. The formula is visible in the controls. |

Cellular automata and flocking demonstrate complex behavior arising from local rules. Harmonic pattern formation demonstrates wave interference under a chosen formula. The harmonic sculpture does not establish a universal physical law.

## Touch, walking and appearance

- One finger paints cells or the selected flock brush. Food, animals and habitat zones are spaced along strokes to avoid accidental piles.
- In **Seeded worlds → Walk**, trace a corridor starting near your explorer, swipe to take a step, or tap a visible floor tile to walk a legal path. A discovery or exit stops a tap-path. Hold the on-screen pad to repeat movement; release to stop. Arrow keys and WASD work too.
- **Pan** mode drags the world view without moving the explorer. The direction pad still walks. **Stop walking** cancels a queued path. Two fingers zoom; **Fit view** recenters. The explorer can be followed when zoomed.
- Harmonic patterns use one-finger rotation and two-finger zoom. Pause freezes the wave and automatic rotation.
- Choose **Night**, **Paper** or **High contrast** under Appearance. World palettes, an explorer color picker, Life palettes, glow/grid switches and harmonic colors affect presentation without changing rules. Shapes and labels also distinguish feeding roles.
- Sound is optional and gesture-activated. Device volume/mute settings still apply. Leaving the tab suspends audio and cancels queued walking; switching experiments mutes sound where appropriate.
- **Copy seed link** shares seed, experiment, map generator and the discoveries switch. It does not serialize settings, habitat interventions, drawn edits, inventory or live progress. Reproducibility is scoped to this generator version.
- `standalone.html` embeds the same CSS and engines with no runtime subresources. Downloaded-HTML handling depends on your browser/OS.

## Ecology: what the controls mean

Grazers (circles) eat ground food. Browsers (diamonds) eat canopy food, seek refuge and cannot be captured by hunters inside it. Hunters (triangles) eat herbivores; apex predators (stars) eat hunters. Water slows grazers and both predator roles. Meadow, wetland and reef supply different zone/barrier layouts; reef reuses the same abstract rules rather than simulating actual marine species.

In **finite mode**, eating restores energy, metabolism consumes it, energy depletion removes animals, and well-fed adults may reproduce through the seeded RNG. Population, birth, loss, feed and capture counts remain visible. Food growth and reproduction rates are adjustable. Turning finite mode off gives a respawn sandbox: captures relocate their targets, without starvation or reproduction. Adding/removing animals is an intervention, separate from births/losses. Reset repeats the selected habitat from its seed.

Device-friendly caps: 180 herbivores total (120 grazers / 80 browsers), 28 predators (20 hunters / 8 apex), 60 food patches, 250 wall points and 24 habitat zones. Removing nearby objects can also remove animals, as the brush label states. This is an exploratory toy model, not a calibrated ecological forecast.

## Worlds, encounters and rules

Maps have 49×33 tiles, connected floor and a reachable exit. A perfect maze has one path between any two floor tiles. Discoveries use a separate seeded layer, so disabling them preserves geometry. Relics are free to collect; springs restore two supplies up to 20; travelers and thickets exchange one supply for one relic. Choices resolve at most once. Walking away leaves the discovery available. No combat, death or timer; inventory never locks the exit.

## Mathematical rules and bounds

Life is a 64×40 toroidal B3/S23 grid. Births trigger sampled notes: at most four new voices per generation and twelve simultaneous audio voices. Harmonic sonification plays the three selected integer ratios above 110 Hz, using the same master volume.

The harmonic field is the mean of two separable standing waves, sampled at **14³ = 2,744 points**. The controls show its formula. Points with absolute field value below the thickness threshold form the nodal sculpture. Rotation is a view transform. Frequencies, phase and thresholds determine the visual structure; no physical units or material simulation are claimed.

The solver uses twelve edge-port tiles, minimum-domain choices, propagation and decision backtracking. Up to 80 rewind checkpoints include random state. **Force contradiction** temporarily pins incompatible adjacent tiles; **Recover** releases that pair and restores the checkpoint. It does not claim an impossible pinned pair became valid.

## Build and verification

Plain HTML, Canvas, JavaScript and Web Audio; Python’s standard library rebuilds the single-file edition.

```sh
python build.py
node --test tests/engine.test.cjs
python build.py --check
```

`engine.js` exports browser global `Emergence` and CommonJS engines. `app.js` owns input, rendering and sound. The root files are ready for GitHub Pages **main → /(root)**. A successful source build and a live deployment are separately checked.

Optional interaction checks require Python Playwright and installed Chromium:

```sh
python -m pip install playwright==1.58.0
python tests/browser_qa.py
python tests/enhancement_qa.py
```

The suites exercise real controls at desktop, tablet and phone sizes. Headless touch/audio checks are not physical iPad/Safari qualification or human listening. [Validation and retained stops](docs/VALIDATION.md).

## Patterns from Mitchell’s library

- [Adventure Seed](https://github.com/mitchell-d00/Adventure-Seed): legal tile movement, seeded exploration, visible discoveries and stopping travel for encounters.
- [Puzzle Parlour](https://github.com/mitchell-d00/Puzzle-Parlour): maze corridor tracing, swipe walking, touch surfaces and pan/pinch distinctions.
- [Pendulums](https://github.com/mitchell-d00/Pendulums): separate testable engines, bounded pixel ratio, fixed steps and visibility handling.
- [Mitchell Tech Calculator](https://github.com/mitchell-d00/Mitchell-Tech-V120.2-A-self-teaching-scientific-and-graphing-calculator-): explanatory controls and portable browser packaging.

These were source/interaction references, not imported runtime dependencies. Made by **Mitchell D. McPhetridge**. [MIT License](LICENSE).
