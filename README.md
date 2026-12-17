# Emergence Lab

**See how simple rules become living patterns, music, worlds and constraints.**

[Open the browser lab](https://mitchell-d00.github.io/emergence-lab/) · [Download the single-file edition](https://github.com/mitchell-d00/emergence-lab/raw/main/standalone.html) · [Explore Nabu](https://nabu-observation-index.games-inc-5395.chatgpt.site/)

A web-based lab for emergent systems. Turn Conway’s Game of Life into ambient music with Web Audio. Tune boid steering, draw walls, drop food, and watch predators chase prey. Explore canvas dungeons and mazes from shareable seeds. Watch Wave Function Collapse place tiles step by step, rewind the solver, or force a contradiction and recover its checkpoint.

## Start in a browser

Choose one of the four tabs. **Pause**, **Step**, **Reset seed** and **Fit view** keep the experiment under your control. The side controls explain each module. On a phone they move below the canvas and can be folded away. No account, uploads, model server, GPU framework or runtime package installation is required.

The browser URL becomes available after GitHub Pages is enabled for **main → /(root)**. All application files are at that root. GitHub’s deployment and source publication are separate steps.

| Experiment | What you can do | Rules underneath |
| --- | --- | --- |
| Cellular music | Plant and erase cells; seed a glider; vary speed and starting density; enable and mute sound | A 64×40 toroidal Conway grid, B3/S23. Births trigger sampled pentatonic sine voices. At most four new voices per generation and twelve simultaneously; sound starts only after a gesture. |
| Flocking | Adjust separation, alignment and cohesion; draw obstacle walls; add food | 80 prey and three predators combine local steering with danger, food and wall avoidance. Captured prey respawn; this is an illustrative flock, not an ecological forecast. |
| Seeded worlds | Generate rooms/corridors or a perfect maze; explore with fog or reveal the whole map; find the exit | Seeded integer PRNG, connected 49×33 tile maps, a reachable exit and discrete legal moves. No combat or timer. |
| Tile solver | Step or run; select a cell; rewind; inject a contradiction and recover | Minimum-entropy WFC over twelve edge-port tiles. Constraint propagation and ordinary decision backtracking enforce matching neighbors and closed borders. Rewind retains up to 80 checkpoints, including RNG state. |

### Touch, keyboard and portability

- One finger paints cells, walls or food. In worlds and tile mode, drag to pan.
- Pinch with two fingers to zoom; mouse wheel zooms too. **Fit view** recenters.
- Explore maps with the visible direction pad, arrow keys or WASD. You can also tap an adjacent floor tile.
- Tap **Sound off** to enable audio. Check the device volume/mute setting if needed. Leaving the tab suspends the audio context; switching experiments mutes cellular music.
- **Copy seed link** includes the seed, experiment and map generator. Drawn changes, steering/density tuning and live progress are not serialized. Map reproducibility is scoped to this generator version.
- Open `standalone.html` for the same app with CSS and both scripts embedded. There are no external fonts or runtime subresources. Operating-system/browser handling of downloaded HTML varies.

### What “force contradiction” means

The button temporarily pins an east-open tile beside a west-closed tile. Propagation finds the incompatibility. **Recover** explicitly releases that injected pair and restores its prior checkpoint. It does not pretend that an impossible pair can remain pinned and become valid. Ordinary solver contradictions instead try retained alternatives through backtracking.

## Source layout

| File | Purpose |
| --- | --- |
| `index.html`, `style.css`, `app.js` | Touch-friendly interface, canvas rendering, audio and input |
| `engine.js` | Seeded RNG, Life, boids, map generation and WFC; browser global `Emergence` or CommonJS |
| `standalone.html` | Generated single-file edition; runs without fetching the other source files |
| `build.py` | Rebuilds the standalone edition using only Python’s standard library |
| `tests/engine.test.cjs` | Determinism, known Life patterns, map connectivity, solver legality/rewind/recovery and bounded flock checks |
| `tests/browser_qa.py` | Chromium interaction checks at desktop, tablet and phone sizes |

Rebuild and check with:

```sh
python build.py
node --test tests/engine.test.cjs
python build.py --check
```

Optional browser QA needs Python Playwright and an installed Chromium/Chrome:

```sh
python -m pip install playwright==1.58.0
python tests/browser_qa.py
```

Set `CHROME` to a browser executable if it is not on PATH. The QA script serves a disposable local origin, checks actual controls and switches, then tests the standalone document with networking disabled. Headless Web Audio checks establish context/oscillator initialization, not a human listening result. Desktop and emulated touch viewports are not physical iPad/Safari qualification. [Validation scope](docs/VALIDATION.md).

## References from Mitchell’s library

The interaction and packaging approach was informed by reading these existing MIT tools:

- [Puzzle Parlour](https://github.com/mitchell-d00/Puzzle-Parlour): contained touch surfaces, pointer tracking and pan/pinch interaction.
- [Pendulums](https://github.com/mitchell-d00/Pendulums): a separate testable JavaScript engine, bounded pixel ratio, fixed-time stepping and visibility handling.
- [Mitchell Tech Calculator](https://github.com/mitchell-d00/Mitchell-Tech-V120.2-A-self-teaching-scientific-and-graphing-calculator-): explanatory controls, live feedback and portable browser packaging.

These are design/code-organization references, not imported runtime dependencies. The classic techniques are Conway’s Game of Life, Reynolds-style boids, seeded procedural generation and WFC-style constraint propagation. This implementation uses a small edge-matching tile grammar, rather than learning tiles from an input image.

Made by **Mitchell D. McPhetridge**. [MIT License](LICENSE).
