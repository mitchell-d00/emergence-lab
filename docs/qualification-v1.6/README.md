# v1.6 candidate qualification

All seven browser suites passed: **634 checks**, plus the two existing Node test suites, JavaScript syntax, standalone freshness and whitespace checks. The reports retain source/test hashes and actual scope. Deployment is a separate later observation.

The new suite exercises real touch pointers, voice ownership, rapid glissando, four-finger chords, partial release, cancellation, leaving/re-entering the keyboard, emergency mute, brush stamps, custom rules, API creation/loading/stepping/comparisons and offline operation. It does not measure hardware latency or establish physical iPad/Safari or listening quality.

During test development, round-trip equality was corrected to ignore JSON object-property order, which differed despite equal boid values. Touch assertions now await Chromium pointer delivery, and partial touch-end dispatch names the released contact rather than the remaining contact. These harness corrections do not change the model or the tested interaction contract. Initial local server execution required the environment's network permission. No initial stop is presented as a passing result.
