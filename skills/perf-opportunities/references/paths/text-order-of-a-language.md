# Text order of a language

Problem: Compare or sort texts by the rules of a language: letters first, then accents, then upper and lower case.

Search words: collation, sort key, unicode, ascii, icu

## Versions

- **A**: the general way for every script looks up the weights of each character
- **B** `v8-087`: characters of a small table are compared in a short loop; at the first other character the general way goes on from there
- **C** `v8-087` + `duckdb-115`: the same, and equal beginnings are passed over 8 bytes at a time before

## Go straight to

- size: about 8 to 12 characters; hits: ASCII, or 1 character in 20 outside of it: **B** (`v8-087`). Gain over A 2.1-4.9x, C 0.88-1.30x. Slower than C in "ASCII, about 8, nearly equal pairs, compare" (compiled for plain x86-64).
- size: about 60 characters; hits: the two texts are nearly equal: **C** (`v8-087` + `duckdb-115`). Gain over A 1.20-9.0x, B 1.01-2.5x.
- hits: no letters of the small table, such as Greek text: **A**. Gain over B 1.00x, C 1.02-1.04x.
- use: a list of names is sorted: **B** (`v8-087`). Gain over A 1.85-3.1x, C 0.96-1.01x.
- Anything else: **B** (`v8-087`), the best over all measured cases without special needs. Gain over A 1.00-4.9x.

## Notes

- The rules were simplified: three weights for each character, and two characters that stand for two letters.
- Stopping in the middle needs care: a difference in accent or case that was seen before the change to the general way must not be lost.
- Testing both whole texts for ASCII before the short loop was slower than B in every case, and never faster than A for texts with other letters.
- If the same texts are compared many times, a key made once for each text was not timed here.
- If the language joins two characters to one letter, C must go back before the end of the equal beginning, or it can cut such a pair.
