# Mode known by the caller

Problem: A function gets a mode as an argument and tests it at each call, though every caller passes a constant.

Search words: constexpr, specialization

## Versions

- **A**: one function that tests the mode inside
- **B** `melonds-011`: one function for each mode, called directly by those who know it

## Go straight to

- size: any: **B** (`melonds-011`). Gain over A 1.33-1.45x.

## Notes

- See the path `pixel-format-chosen-at-run-time` if the mode is a format that decides about every element of a loop.
- See the path `timer-ticks-one-at-a-time` if the argument is a count and a set of switches.
- See the path `handlers-of-a-block-in-a-row` if the known number is the length of a list of functions.
- Make the functions from one source (a template or a macro), so that the forms cannot drift apart.
