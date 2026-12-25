# States found by many settings

Problem: Look up a state in a hash map by a key of about ten small settings.

Search words: composite key, hash function, blend state, pipeline cache

## Versions

- **A**: the settings are hashed and compared field by field
- **B** `filament-014`: a separate key without gaps, two words, hashed and compared as words
- **C** `dolphin-125`: all settings packed into one 64-bit word for each look-up
- **D** `dolphin-125`: the packed word is kept beside the settings. Not if the settings change between look-ups and nobody keeps the packed key up to date.

## Go straight to

- size: any: **D** (`dolphin-125`). Gain over A 5.7-6.9x, B 2.7-2.8x, C 2.1-2.5x.
  - If the settings change between look-ups and nobody keeps the packed key up to date: **C** (`dolphin-125`). Gain over A 2.7-2.8x, B 1.13-1.30x.

## Notes

- See the path `descriptions-compared-again-and-again` if descriptions are long lists.
- Test that each setting fits into its bits of the packed key (B, C, D), or two different states get the same key.
