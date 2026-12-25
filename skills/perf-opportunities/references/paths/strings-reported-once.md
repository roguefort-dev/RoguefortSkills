# Strings reported once

Problem: A filter gives candidates (place, string); report the first real place of each string.

Search words: prefilter, literal

## Versions

- **A**: the string is compared with the text, then a flag tells whether it was reported before
- **B**: the flag of the string is asked first, then the string is compared
- **C**: a string equal to the last one found is left out first; then compare and flag as in A
- **D** `vectorscan-051`: a counter of open strings for each group and one bit for each group that is not done; the bit is asked first, and the scan ends when all groups are done

## Go straight to

- size: about 20 strings; hits: most candidates are real: **D** (`vectorscan-051`). Gain over A 23-42x, B 1.33-2.0x, C 22-39x.
- size: about 20 strings; hits: few candidates are real: **B**. Gain over A 4.2-5.8x, C 4.3-5.2x, D 1.15-1.87x.
- size: hundreds of strings or more: **B**. Gain over A 1.39-10x, C 1.06-7.9x, D 1.41-10x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.39-25x.

## Notes

- See the path `candidates-whose-answer-is-not-needed` if rules come and go while the text is read.
- The tests can be joined: the bit of the group, then the flag of the string, then the compare.
- D ends the whole scan only if nothing else waits for the rest of the text.
- D as measured needs each string in exactly one group; with several, count it in each of them and ask for all of them.
