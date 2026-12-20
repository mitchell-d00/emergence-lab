# Sculpture voice selector follow-up

The first public v1.8 release at `49afcc8dc6727d758087664acd2c05180902ddca` passed the original 72 authored checks. A separate live UI check then found the art-side voice selector reverting to Soft sine. That scenario was absent from the original suite.

The document input synchronizer copied the original source setting back into the mirror before its later change listener could apply the selected voice. The mirror now handles input at the target, before document synchronization; it still dispatches the original source setting's expected event.

The expanded suite was frozen first: [first-failure.json](first-failure.json) and its raw log retain the reproduced desktop failure. The unchanged 76-check suite then [passed](repaired.json) after the separate one-line product fix, including voice selection on desktop, tablet, phone and landscape views. The 22 connection checks and generated-artifact freshness checks passed again.

The original qualification, source hashes and first failures remain historical records for the initial release. These follow-up files and their containing commit identify this repair. Software-generated PCM and emulated touch are not calibrated listening or physical iPad/Safari certification.
