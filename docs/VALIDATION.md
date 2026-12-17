# Validation and boundaries · v1.0

The local qualification exercised the actual browser app, not a video or mocked canvas. Seven Node engine checks and 48 Chromium UI checks passed. The standalone HTML matches its source build. The retained machine-readable result is [browser-qa.json](browser-qa.json).

## What was checked

- Known Conway blinker/glider behavior, toroidal edges and cleared state.
- Both seeded map generators over twelve seeds each: repeated bytes, different-seed contrasts, enclosed boundaries, all floor tiles connected, and a reachable exit.
- WFC over twelve seeds with independent adjacency/boundary checks, a deliberately corrupted-grid negative control, exact RNG/decision rewind, injected contradiction and checkpoint recovery.
- Bounded boid/food/wall counts and finite motion state.
- Real controls at 1280×960 desktop, 810×1080 tablet-sized touch, and 390×844 phone-sized touch contexts. All four modes were entered. Checks include pointer/touch painting, two-finger pinch, wall clearing, WFC step/rewind/force/recovery, a completed solver, explorer controls, a completed maze, copied seed parameters, and horizontal overflow/JavaScript-error checks.
- No AudioContext before a gesture; a user gesture creates it and cell births start oscillators; mute state is exposed. This is signal initialization, not human listening validation.
- The standalone document loaded over a local HTTP origin, then continued to operate with networking disabled and without runtime subresource requests.

## Retained first stops and corrections

The first complete browser probe generated a selector containing JavaScript negative zero (`-0.0,1`) instead of the direction pad’s `0,1`. The probe was corrected to normalize integer directions; the product direction pad was unchanged.

Direct `file://` navigation was blocked by Cloud browser policy (`ERR_BLOCKED_BY_ADMINISTRATOR`). That file-opening check remains **NOT_RUN** here. An attempted same-page recovery then encountered the browser’s pending error-page navigation. The final probe uses a fresh permitted web origin and explicitly disables networking after load. No browser policy was changed or bypassed. These setup stops do not establish a defect in the exported file or establish direct-file compatibility.

The solver Run path was adjusted to continue ordinary backtracking automatically instead of pausing on every solver contradiction. A deliberately injected conflict still pauses for explicit recovery. Pointer painting now waits for a tap or one-pointer stroke, allowing a two-pointer pinch to begin without planting an accidental cell or wall point.

## What remains unestablished

Physical iPad 9 hardware, iOS/Safari/WebKit behavior, real speaker/headphone output and all older browser versions were not tested here. The browser contexts emulate sizes and touch, not the complete device. Interactive flock motion is illustrative; no scientific ecological validation is claimed. Tested seeds do not prove every possible seed.

GitHub Pages publication is a separate owner action after the code push. The static app is arranged for **main → /(root)**. A local pass is not a deployed-site check.
