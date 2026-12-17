# Validation and boundaries · v1.3

This release separates the existing harmonic instrument from the collapsible laboratory settings and adds a direct play view. The engine and its fourteen pure-engine tests are unchanged. The standalone build embeds the same performance view.

## Current qualification

The 48 baseline browser checks and 88 lab checks passed again, along with 62 instrument-panel checks (198 browser checks total). The dedicated instrument-panel suite checks closed-settings visibility, gesture-started real audio voices, live fader retuning, synchronized sound/volume, key release, touch target sizes, overflow, direct-view silence on navigation, carried ratios and musical root/octave, return to all five experiments and offline standalone play. Machine-readable results and exact runtime hashes are retained beside this document.

Tablet layout screenshots were inspected. Inline performance tips are opt-in; help for grouped sound buttons anchors after the group, so enabling help does not split the button row. No physical iPad/Safari execution or new human listening qualification is claimed.

## Retained probe correction

The first dedicated suite passed 53 checks before selected settings were added to the navigation URLs. Its next run reached the return link but timed out waiting for an obsolete exact query shape (`lab=harmonics#experiment`). The product was carrying the added ratio/root/mode parameters. The probe now checks parsed route parameters and separately verifies the carried settings. This was a stale test expectation, not a claim of a navigation defect. The diagnostic is retained in `diagnostics/v1.3-panel-settings-route.txt`.

Earlier rule, sound, touch-help and recorder qualifications and their retained stops remain in [v1.2](VALIDATION-v1.2.md). Observation CSVs remain a bounded log, not full-state replay. The mathematical and ecological limits remain unchanged.
