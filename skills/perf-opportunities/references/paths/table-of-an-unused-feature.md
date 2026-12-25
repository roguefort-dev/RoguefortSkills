# Table of an unused feature

Problem: Bind a table or texture that the program must have, while the feature that uses it is switched off.

Search words: placeholder, dummy texture, shader variant, descriptor

## Versions

- **A**: the table is made and cleared in its full size
- **B** `bevy-107`: a table with a single element is bound, and the full one is made when the feature is switched on. Not if anything can read the table while the feature is off.

## Go straight to

- use: the time to make it counts: **B** (`bevy-107`). Gain over A 61903-72432x.
  - If anything can read the table while the feature is off: **A**.
- use: the memory counts (fewest MB): **B** (`bevy-107`). Gain over A 16777500x.
  - If anything can read the table while the feature is off: **A**.
