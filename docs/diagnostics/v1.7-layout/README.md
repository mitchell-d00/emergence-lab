# Candidate layout stop and separate correction

A game interaction test reached the real key rectangle but hit a beat-number span over the black key. The expanded keyboard used a flexible header whose own box shrank while its children overflowed into the keys. The screenshot retains that initial stop.

The separate correction prevents the sticky header from shrinking and places the keyboard below its actual measured height. Practice start also brings the keys into view; the beat-tap button and live feedback sit beside the playing area, with a persistent stop control. The regression test checks the actual `elementFromPoint` target before sending touch input.

An earlier number-entry check also found that an empty optional number box reports valid HTML validity. The correction explicitly treats an empty edit as incomplete and restores the last committed frequency on blur. Input/source controls and accepted model values remain separately validated.

These were development UI stops, not experimental studies or evidence about human learning or health. Later test results remain separate in the v1.7 qualification record.

The initial parallel timing run also retained a legitimately late software key press as missed. Timing controls were rerun one lab at a time at 120 BPM, without widening game windows. The tap test compares actual observed tap timestamps (with 1 BPM rounding allowance), rather than treating an automation sleep as a physical tap interval. Pulse checks wait for an actual overlap instead of sampling one fixed instant between pulses.

A later rhythm control was one beat late because it used the first *still-active* pulse after UI work. The correction anchors the control to the first pulse scheduled for that round, including pulses that have since ended. Its exported report preserved the earlier 15/16 result and an extra late tap. These are test-harness changes; the game's timing window and miss records were retained.
