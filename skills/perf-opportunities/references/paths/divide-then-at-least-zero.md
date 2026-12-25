# Divide then at least zero

Problem: A signed number is divided by a power of two, and a negative result becomes 0.

Search words: clamp, relu

## Versions

- **A**: y / 8, then the maximum with 0
- **B** `duckstation-300`: y >> 3, then the maximum with 0

## Go straight to

- size: any: **B** (`duckstation-300`). Gain over A 1.16-1.23x.

## Notes

- Shift and division differ only for negative numbers, and those become 0 in both.
