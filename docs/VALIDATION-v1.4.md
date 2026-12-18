# Validation and boundaries · v1.4

This release adds the richer Seeded worlds play surface, enlarged-window mode, smooth grid movement, versioned progress saves, an inspectable user-pin tile solver and matching flock-button symbols. Prior qualifications remain separately pinned; [v1.3](VALIDATION-v1.3.md) retains the instrument release.

## Current checks

Eighteen engine tests cover the previous deterministic and ecological contracts plus all three world sizes and both generators across six seeds each, repeatable names/discoveries, reachable exits, counted hints, six single-use encounter types, optional goal measurements, exact progress round trips, malformed input rejection, persistent tile-pin conflicts, legal pinned solutions, and exact pin/decision rewind.

The dedicated world/tile browser suite exercises named discoveries, size/goals, visible modes, enlarged-window entry and restoration, animation between fixed legal positions, held pad/swipe release, actual downloaded progress and recipe files, invalid-file retention, journal outcomes, a learning board, retained border conflicts, pin/erase touches, rotation, injected recovery with user pins and cached-board seed identity. The baseline, earlier expansion, lab and separate instrument suites also exercise the retained features. Exact counts, test-source hashes and six runtime hashes are recorded in `qualification-v1.4.json`.

A separate focused palette check confirmed all eleven symbols, matching shared role colors, child-symbol taps, active labels, containment and offline behavior. Phone tile and tablet world screenshots were inspected. Repeated help/inspector content is updated only when it changes, rather than rebuilding those DOM fragments on every frame.

## Scope and boundaries

Checks use headless Chromium desktop and emulated tablet/phone touch. New physical iPad/Safari execution and a new human listening qualification remain NOT_RUN here. The enlarge control uses an in-browser layout and was not presented as native device fullscreen.

A world save declares `world-1.4` and preserves progress, journal and active hint after validating a supported map, legal explorer position, visibility, counters and encounter flags. Presentation and camera are not saved. A tile recipe retains seed, dimensions and pins; loading starts a fresh execution without claiming a restored solver history. Unrecognized or malformed input leaves the current app world/board intact. Matching tile edges alone do not establish connectivity or a playable map.

No new product failure was observed in these qualification runs. Coordinate probes that inspect the full map explicitly use Fit view because the product now opens worlds in a readable followed view. The unchanged earlier file-opening policy and prior setup/interaction stops remain in their original validation records. Hosted availability and CI are checked separately after source publication.
