# Cellular play and local performance capture — v1.10

Prepared 21 December 2026. Base release: `42b234c16bba3d2cb3dc9c713bdf15c104853ccb`.

The requested result is a dedicated cellular play view, three large musical-part switches/levels/gardens, an Original tinkling return, Stop all sound and a way to record, preview and download performances. The grid stays in view while the mixer scrolls. New view controls mirror original settings and are excluded from experiment schemas. The model engines, music mappings and snapshot format remain unchanged. Opening a view is silent; recording starts with its explicit button.

## Observed candidate checks

- [80 play/recording checks](cellular-play-qa.json) passed: desktop/tablet/phone/landscape geometry; named controls and source-setting synchronization; readable garden captions; scrolling/focus; original music without grid/run-state/volume changes; uninterrupted take across layout closure and original-music restoration; actual MediaRecorder file generation; download byte equality; decoding to nonzero samples; near-silent master-volume contrast; preserving the prior take after injected start failure; stop/Escape/module/page-hide boundaries; unsupported recording; a shortened real time limit; and the portable edition.
- [76 existing audio/combined-view checks](audio-continuity-qa.json), [35 existing Life orchestra checks](life-orchestra-qa.json), and [three-viewport usability](usability-qa.json) passed during development. The latter checks all 52 value-bearing slider labels. Subsequent product edits concern recorder UI/help; final CI reruns every configured suite against the containing commit.
- [53 Node tests](final-node.log) passed across six files. The six new recorder-state tests use recorder stubs, including MP4 selection/extension logic, prior-take preservation, track cleanup, duplicate-stop protection and size-limit handling. These are distinct from actual Chromium encoding/decoding above.
- Both generated-build checks passed on the candidate. Source hashes identify the exact new runtime/UI/recorder files for its final play/recording test. Merge, deployment and public-origin checks are separate observations.

The browser-produced take in the test was decoded as audio with measured nonzero samples; a second take after master volume zero decoded near silence. See the JSON details for file sizes, type, duration, channels, RMS and peak. This establishes these software paths, not calibrated loudness or subjective musical quality.

## Retained first stops and repair

The [first browser run](first-play-record.json) stopped in its later fault-injection setup: a Playwright evaluation assignment returned a class constructor, which the tool tried to invoke as a function. Recording/download/decoding and mute contrast had already passed; the intended injected failure had not run. The [raw log](first-play-record.log) remains. Wrapping the assignment in a function repaired that harness setup.

A separate [recorder-state check first failed](first-encoder-preservation-failure.log): the initial `if(blob.size)` branch could replace an existing complete take with partial bytes after an encoder error. The product condition became `if(blob.size&&(!r.error||!this.clip))`. The [repaired tests passed](repaired-encoder-tests.log). A first-ever partial recording may still be offered, explicitly labeled; an earlier take is preserved when a later encoder fails. These are development logs, not independently frozen historical commits for those intermediate sources.

## Recording boundary

Capture uses the app's compressor output after the master gain, through MediaStreamAudioDestination and MediaRecorder. No microphone, system-audio capture or remote upload is used. Clips remain in the tab until downloaded; experiment saves do not embed audio. Native playback is paused when a new recording starts and is not fed back into the capture graph. Start enables lab sound if necessary, while preserving a paused grid. Finishing a take leaves music running. Stop all sound, Escape, module changes, silent API actions and injected page hiding finish capture; closing only the play layout preserves it.

Automatic stop thresholds are 600 seconds (checked every half-second) and 20 MiB of encoded chunks. A final chunk may exceed a threshold. Browser encoding support determines WebM/Opus, MP4 audio, Ogg/Opus or defaults. Unsupported capture leaves play controls usable. Record errors are visible, with prior-take or partial-take status.

Physical iPad/Safari, actual Safari MP4 encoding, a full ten-minute recording, abrupt OS termination recovery and calibrated listening were not run. Page-hide behavior was injected in a Chromium test rather than qualified on a physical iOS background transition. The visible Cloud browser also started a take, restored Original tinkling during it, finished it to a preview/download state, and stopped sound.
