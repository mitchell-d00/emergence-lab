# A small tone studio that teaches · v1.7

## Play layers together

Touch/computer keys always work. **Continuous wave** and **Pulsed notes** are independent background checkboxes, so either or both can stay beneath four held keys. Releasing a key leaves the background wave intact. Pause freezes the mathematical sculpture; background sound has its own audio clock. Stop all sound, hiding the page, leaving the experiment and Escape stop sources, including scheduled notes and modulation.

Primary voices include sine, triangle, bell, reed, organ, strings, singing glass, purr-like and flute. Extra-voice checkboxes mix normalized harmonic coefficients into one oscillator spectrum per axis. They do not multiply the number of carrier oscillators. A shared low-pass filter and amplitude envelope shape each sounding group. Purr-like groups add one modulation oscillator. The carrier budget is bounded; practice reports preserve any demo step that could not fit the budget.

The enlarged keyboard keeps its stop controls and keys reachable while you scroll sound settings. X/Y/Z faders, precise frequency entry and blends are available inside that enlarged surface.

## Exact targets, musical choices

In **Musical root × ratios**, carrier targets are:

`f(axis, key) = A4 × 2^((root_MIDI + key_offset − 69) / 12) × axis_ratio`

Concert A4 can be set from 400–480 Hz. This is a tuning choice. No tuning receives a health claim. **Direct Hz** instead accepts three 20–4,000 Hz carriers and transposes all three together when a key is played. In direct mode, key names indicate the nearest X-carrier note; the displayed frequency targets remain explicit. While a number field is incomplete, the last valid target remains active. Leaving an invalid edit restores that value.

These are Web Audio frequency targets, not measurements of the loudspeaker, microphone or your hearing. Output latency, bass response and acoustic level depend on the device. Software volume percentages are not decibels; start quietly and choose a comfortable level.

### Purr-like texture and interference

The purr preset uses carriers at 40, 60 and 80 Hz, with a 25 Hz amplitude modulation rate. At steady settings:

`gain(t) = 1 − depth/2 + (depth/2) sin(2π × modulation_Hz × t)`

Depth is bounded below 100%, keeping the steady envelope nonnegative. Modulation Hz and carrier Hz are different quantities and have separate controls/readouts. This is an engineered synthetic texture, not a cat recording or a validated model of its vocal system.

**Hear interference beats** mixes 220 and 221 Hz, plus 440 Hz. Nearby sinusoidal frequencies can produce ordinary amplitude beats at their frequency difference. This is not a binaural-beat or brain-entrainment treatment.

## A repeatable tone sculpture

The original two-wave field is still sampled at 14³ positions. Wave cloud, orb, ring and ribbon map the selected field samples into different artistic geometries. Tone reaction sorts/deduplicates the selected frequency targets, rounds them to 0.001 Hz and computes a 32-bit FNV label. That label determines repeatable rotation/twist/spread parameters. It is a repeatable tag, not a unique identity or an authentication hash.

The same tone set produces the same transform parameters, regardless of finger order. Wave phase, experiment seed, ratios and shape settings still matter to the complete image. Pulses and key attacks add a brief size animation. No sound pressure or matter is being simulated. The measured near-node count remains the underlying wave-field measurement, independently of these view transforms.

**Keep the last tone shape** retains a released chord's selection so you can inspect it. The label says *retained mix*; it does not claim those keys are still sounding. Portable experiment files include that selection and the new sound controls. Older experiment files receive explicit defaults, with tone reaction off for their original view. Saved files never restore held audio or sound permission. Play-view/share links carry the tone recipe and open silently.

## Compose with cellular events

Choose root, scale, register, octave span, pitch pattern, tempo, subdivision, note density, attack, length and brightness. Somber uses a minor-pentatonic choice; the label describes a musical palette, not a guaranteed emotion. Extra voice layers and optional purr modulation are available here too.

Birth, survival and death checkboxes select actual event groups. Death notes use a lower register. Selected events are sampled onto the audio beat grid, with at most four new notes in a beat and twelve cellular carriers. Some events remain silent. The sound clock does not change the B/S rule or the simulation clock. Listening presets do not clear or reseed the cells and do not enable muted audio.

## Metronome, ball and lighted keys

Pulse tempo is 30–240 BPM, with tap tempo, 1–6 beats per bar and an optional first-beat accent. A bounded look-ahead schedules notes on `AudioContext.currentTime`, rather than adding an animation-frame delay to each beat. After a long stall it restarts; it does not dump a backlog of beats. The ball follows that audio clock. Output latency is not calibrated by the visual indicator.

**Demo** plays the score itself while the matching keys light up. **Follow the lights** waits for you, accepting chords when their keys are held together. **Timed challenge** compares relative key attacks against the score's audio-clock onsets. The beat game gives a one-bar count-in followed by sixteen targets, using a large touch button or Space. Reports preserve matches, missing targets, extra attempts, clock offsets and demo audio omissions. These are practice summaries, not validated measurements of a person's musical ability. Changing tempo stops an active scored round rather than changing its timing reference midway.

Six pieces range from an original two-note trail through traditional Twinkle and Frère Jacques, an Ode to Joy theme excerpt, and original chord/syncopation studies. The public-domain themes are teaching arrangements fitted to this one-octave keyboard, with octave placement adapted where necessary; they are not claims to reproduce every part of a complete original score. Advanced here means coordination, chords and syncopation within these 13 keys.

Teaching scores can be saved, loaded and supplied by an AI through `EmergenceLab.addLesson()`. They contain relative offsets 0–12, chords of at most four notes and quarter-beat duration units. Scores are validated before registration and cannot overwrite a built-in. They remain local to this page. Practice rounds and custom score registration are separate from experiment-file snapshots.

## Sources and the listening boundary

- [UNSW Music Acoustics: Beats](https://newt.phys.unsw.edu.au/jw/beats.html), read for interference, beat-frequency differences and the distinction between slow beats and faster roughness.
- [NCCIH: Music and Health—What You Need To Know](https://www.nccih.nih.gov/health/music-and-health-what-you-need-to-know), read for its discussion of research on music-based interventions, individual responses and uncertainty. Evidence about those interventions does not validate this synthesizer or assign therapeutic effects to a chosen frequency.
- Herbst and colleagues, [Domestic cat larynges can produce purring frequencies without neural input](https://doi.org/10.1016/j.cub.2023.09.014), *Current Biology* (2023). Title/DOI/authorship checked through Crossref; the publisher full text was unavailable during this implementation. It is background reading, not evidence for this synthetic purr's health effects.

Night drift, somber and purr-like are listening presets. Soothing responses are personal. No preset is represented as medical treatment, guaranteed sleep improvement, a healing frequency or a substitute for care.

## Cellular cat-purr preset

Cat-like purr garden selects a C1 minor-pentatonic register over one octave, about 32.70–58.27 Hz at A4 = 440 Hz. Its independent amplitude modulation runs at 25 Hz with 75% depth. One note per quarter-note at 48 BPM, a 0.12-second attack, 1.8-second length and 700 Hz low-pass setting produce an overlapping low texture. Births and surviving cells can trigger it; no voice is heard without an actual selected cell event. The purr spectrum has stronger upper partials to give the low notes more texture. This is a synthesized, cat-inspired sound, not an animal recording or a medical intervention. Choosing the voice alone preserves the existing musical register; the preset explicitly chooses the low register.

The v1.7.1 audio scheduler uses an independent short timer with AudioContext timestamps rather than depending on visual frame callbacks. This helps when drawing slows down; it cannot guarantee uninterrupted sound if the browser suspends or blocks the page. Demo results keep missed scheduling windows distinct from voice-budget omissions.

## Combined art and keyboard · v1.8

Choose **Art + keys** to keep the sculpture, piano and live X/Y/Z, brightness,
voice, tempo and volume controls together. The controls share the original
instrument settings rather than creating a second synthesizer. **Freeze art**
pauses its phase; notes, wave and pulse remain playable. Played tones and harmonic
changes update the tone-reactive sculpture. X/Y/Z sliders follow ratio or direct
Hz mode. Close the view to return without restarting the sound; Escape closes it
and stops sound.

## A voice for each cell event

Births, surviving cells and deaths have separate voice and level controls.
**Use main voice** inherits the global voice; overrides remain when changing a
garden. This follows Pendulums' shared-ensemble/individual-bob control pattern.
Levels are relative event levels, in addition to the shared master volume.
A zero event level silences that part. The note budget rotates through enabled,
nonempty event types. Empty or paused patterns do not fabricate new cell events.

Tempo changes preserve already sounding notes and the near-term scheduled beat.
Garden and voice changes update timbre/filter settings without cutting note
release tails. Active scored practice stops on tempo change to preserve its
recorded timing contract; the selected background sound layers continue. Muted
presets remain muted. Loading a saved experiment still opens it paused and silent.

The three shared master-volume sliders span 0–100%, starting at 20%. A percentage
controls software gain; it is not a calibrated acoustic measurement.

## Cycle of life orchestra · v1.9

The default remains the original birth-only melody: shared garden, no companion
notes, manual 90 BPM, survivors/deaths off and the extra beat off. No preset or
file load grants sound permission.

Below the cellular event counters, **Cycle of life in tone** offers three
independent note switches. Each part may follow the shared garden or select
Cat-like purr, Bright, Somber, Glass or Low drifting cells. A part garden controls
its voice, register, pitch pattern, note envelope, filter and blended texture.
All parts keep the shared root, scale, tuning and rhythmic grid. A voice override
can replace the garden's voice. Shared garden buttons preserve these per-part
choices. Open a part’s **voice, companion & level** section for optional scale thirds, fifths or
octaves and relative volume. A scale third/fifth means two/four scale steps;
its semitone distance depends on the selected scale. Last-scheduled labels retain
the scheduled MIDI-derived note names, frequencies and generation, alongside the
latest real event count. They do not establish acoustic output or that every cell was sounded.

**Music tempo follows → Birth activity** is an optional musical mapping:

- Estimated births/second = latest generation's births × selected generations/second.
- Target BPM = `40 + 140 × (1 − exp(−estimated_births_per_second / (grid_cells × 0.08)))`.
- The sound clock eases toward this target with a 0.8-second time constant.
- Paused cells contribute zero estimated activity. No births targets 40 BPM.

This estimate is not a wall-clock event census; slow rendering can reduce actual
executed generations. The mapping does not change the Life rule, generation
speed, RNG or cells. **Manual BPM slider** restores the original tempo control.

The optional **steady beat** has a separate voice, scale note and relative level.
It follows the same musical tempo, in four-beat bars with a stronger first beat,
and can continue while the cells are paused. It can play alone with event parts
muted. Switching the beat off stops new beat notes; their short release may
finish. Audio remains bounded by the existing carrier budget; companion notes
share that budget and reduce individual gain by the square root of note count.
Births/survivors/deaths with no actual events never generate event notes merely
to fill the beat. The optional beat is explicitly synthetic, not a cellular event.

## Cellular play and performance recording · v1.10

Open **Music play view** beside the cellular transport controls, or use
`?lab=life&view=play`. On wider screens the canvas and mixer sit beside each
other; on portrait phones the canvas stays above the scrolling mixer. Three
large switches, event levels and garden selectors operate the original settings.
The selected garden name is repeated in full below each selector. Manual tempo,
master volume, optional beat and expandable voice/companion controls remain
available. Close play view to return without stopping music or recording.
Escape exits and stops both. The same view is included in `standalone.html`.

**Original tinkling** restores the original birth-only sound: shared soft sine,
pentatonic C, original register/envelope/rhythm, single melody, manual 90 BPM,
survivors/deaths off and optional beat off. It preserves cells, rules, seed,
run/pause state, master volume and an active recording. The initial lab defaults
remain unchanged.

To record, expand **Record performance** and press **Start recording**. This
explicit gesture enables lab sound if needed; it does not start a paused grid.
The recorder receives the generated lab signal after its master gain and dynamics
compressor. It does not use the microphone, capture system audio, upload audio,
or create a second synthesizer. Recorded-take playback is not routed back into
the recording graph.

Press **Finish take** to preview or **Download take** to keep the encoded audio.
A new take leaves the preceding completed take available until valid replacement
data arrives. Recorder failures preserve the preceding take. A partial first take
may be offered with an explicit warning if the browser supplied bytes but failed
before completion. No bytes means no new file; it does not silently become a pass.

Encoding uses the browser's MediaRecorder support: WebM/Opus is preferred when
supported, followed by MP4 audio, Ogg/Opus and browser defaults. File extensions
follow the actual MIME type (`.webm`, `.m4a`, `.ogg`). Format choice and encoding
availability are browser-dependent. Unsupported recording has a written message
and leaves the musical controls usable.

Automatic stop triggers at 600 seconds (checked every half-second) or 20 MiB of
received encoded chunks. Final chunk delivery may exceed those thresholds;
these are stop thresholds, not exact duration/byte guarantees. The recorder also
finishes when sound is stopped, a different experiment is selected, an experiment
is loaded/advanced through the silent API, or the page is hidden. Recorded audio
is held in the current tab. Download it before reloading or closing; an abrupt
browser or OS shutdown may prevent final chunk delivery. Saves and observation
logs do not embed audio. Keep the experiment save separately if you want the grid
and musical settings as well as the sound file.

Qualification uses actual Chromium MediaRecorder output decoded to samples,
including nonzero audio and a near-silent master-volume contrast. Physical
Safari/iPad encoding, calibrated acoustic output and full 10-minute recordings
were not tested. MP4 fallback logic is tested with a recorder stub, not a physical
Safari encoder; a shortened time limit is checked with the real encoder.
