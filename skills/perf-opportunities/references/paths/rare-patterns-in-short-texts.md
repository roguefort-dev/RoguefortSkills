# Rare patterns in short texts

Problem: Before the usual work on a short text, find out whether one of 40 rare patterns of 5 to 12 letters, each with a hyphen at its front, stands in it.

Search words: prefilter, bitmask, substring search

## Versions

- **A**: every pattern is searched in every text
- **B** `ripgrep-031`: texts that are shorter than the shortest pattern are let through at once
- **C** `ripgrep-031`: the same, and in longer texts the first hyphen is searched; the patterns are tried only if the letter behind it begins one of them. Not if a pattern can stand behind the second hyphen of a text.

## Go straight to

- size: any: **C** (`ripgrep-031`). Gain over A 1.51-45x, B 1.21-1.30x.
  - If a pattern can stand behind the second hyphen of a text: **B** (`ripgrep-031`). Gain over A 1.25-34x.

## Notes

- For texts with several hyphens C must go on to the next hyphen after a miss. That form was not timed.
- How much is gained depends on how many texts are shorter than the shortest pattern.
