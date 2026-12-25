# Slow units in lock step

Problem: Several units are moved on in every step of a loop, though most of them change only every so many steps.

Search words: divider, countdown, scheduler, emulation

## Versions

- **A**: every unit is updated in every step, the slow ones test a counter
- **B** `melonds-007`: an inner loop runs the fast unit as many steps as the slow ones rest; the slow ones are updated once behind it

## Go straight to

- rate: three of four units change once in many steps: **B** (`melonds-007`). Gain over A 12-14x.

## Notes

- Nothing in the inner loop may read the state of a slow unit in between, or it must work it out.
