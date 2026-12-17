# Validation and boundaries · v1.1

The expanded app passed **11 pure-engine tests**, **48 baseline Chromium interaction checks** and **72 additional interaction checks** (120 browser checks total). The standalone HTML matches its source build. See [baseline results](browser-qa.json), [enhancement results](enhancement-qa.json) and the retained [v1.0 baseline](browser-qa-v1.0.json). These are local qualification results; public deployment is checked separately.

## Expansion checks

- Both map generators keep their geometry when encounters are disabled. Across eight seeds per generator, discoveries repeat, occupy distinct legal floor, avoid the exit and leave it reachable. Legal paths, visibility bounds, insufficient supplies and single-use choices have explicit controls.
- Ecology contrasts distinguish ground/canopy feeding, browser refuge protection, hunter/herbivore and apex/hunter predation, finite removal versus respawn, starvation, food growth, reproduction, population caps and manual removals. Three habitats repeat exactly from the same seed over 120 steps; motion stays finite and in bounds.
- The 2,744-point harmonic field is finite and bounded at its samples, repeats by seed, and changes under frequency and phase contrasts. Its field formula is an illustrative construction, not a claim about universal physics.
- At 1280×960 desktop, 810×1080 tablet touch and 390×844 phone touch, actual UI checks exercise cell palettes without changing simulation state, food/animal/refuge brushes, habitat changes, management settings, tap-path walking, finger tracing, swipes, hold/release walking, separate panning, real seeded encounter choices, reading themes, harmonic tuning/rotation and gesture-enabled sound. The additional suite observes models through test-only constructor wrappers; it does not inject encounter fixtures or product debug interfaces.
- The standalone continues to load worlds, ecology and harmonic controls after networking is disabled. Phone harmonic and tablet ecology screenshots were visually inspected.

## Current-run setup stop

The first baseline browser invocation could not bind its local test origin inside the default command sandbox (`PermissionError: [Errno 1] Operation not permitted`). The same checked-in suite then passed with the command's authorized network capability. No browser or Site preview policy was changed. This was a test-origin setup stop, not an observed simulation failure.

## v1.0 qualification and retained stops


- Known Conway blinker/glider behavior, toroidal edges and cleared state.
- Both seeded map generators over twelve seeds each: repeated bytes, different-seed contrasts, enclosed boundaries, all floor tiles connected, and a reachable exit.
- WFC over twelve seeds with independent adjacency/boundary checks, a deliberately corrupted-grid negative control, exact RNG/decision rewind, injected contradiction and checkpoint recovery.
- Bounded boid/food/wall counts and finite motion state.
- Real controls at 1280×960 desktop, 810×1080 tablet-sized touch, and 390×844 phone-sized touch contexts. All four modes were entered. Checks include pointer/touch painting, two-finger pinch, wall clearing, WFC step/rewind/force/recovery, a completed solver, explorer controls, a completed maze, copied seed parameters, and horizontal overflow/JavaScript-error checks.
- No AudioContext before a gesture; a user gesture creates it and cell births start oscillators; mute state is exposed. This is signal initialization, not human listening validation.
- The standalone document loaded over a local HTTP origin, then continued to operate with networking disabled and without runtime subresource requests.

### Retained first stops and corrections

The first complete browser probe generated a selector containing JavaScript negative zero (`-0.0,1`) instead of the direction pad’s `0,1`. The probe was corrected to normalize integer directions; the product direction pad was unchanged.

Direct `file://` navigation was blocked by Cloud browser policy (`ERR_BLOCKED_BY_ADMINISTRATOR`). That file-opening check remains **NOT_RUN** here. An attempted same-page recovery then encountered the browser’s pending error-page navigation. The final probe uses a fresh permitted web origin and explicitly disables networking after load. No browser policy was changed or bypassed. These setup stops do not establish a defect in the exported file or establish direct-file compatibility.

The solver Run path was adjusted to continue ordinary backtracking automatically instead of pausing on every solver contradiction. A deliberately injected conflict still pauses for explicit recovery. Pointer painting now waits for a tap or one-pointer stroke, allowing a two-pointer pinch to begin without planting an accidental cell or wall point.

## What remains unestablished

Physical iPad 9 hardware, iOS/Safari/WebKit behavior, real speaker/headphone output and all older browser versions were not tested here. The browser contexts emulate sizes and touch, not the complete device. Interactive flock motion is illustrative; no scientific ecological validation is claimed. Tested seeds do not prove every possible seed.

GitHub Pages is configured for the root of main. Source CI and hosted runtime byte checks remain separate from local qualification. Direct `file://` launch, physical Safari/iPad 9 and human listening remain unestablished here.
