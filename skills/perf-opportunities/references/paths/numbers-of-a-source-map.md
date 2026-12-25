# Numbers of a source map

Problem: Write signed numbers as base-64 characters with 5 bits in each, lowest bits first, as in source maps.

Search words: vlq, varint, zigzag, base64, continuation

## Versions

- **A**: a loop with three questions for each character: is more to come, is there room in the output, is this the end
- **B**: room for a whole segment is made first, then the same loop without the question for room
- **C**: room is made first, and the loop ends before the last character, which is written behind it
- **D** `kafka-085`: the number of characters is found from the leading zeros; one and two characters are written without a loop
- **E** `mesen2-166`: a table with the ready two characters for each value below 1,024
- **F** `folly-154`: a bit deposit instruction spreads the groups of 5 bits over 8 bytes, and all of them are turned into characters at once with a shuffle. Needs BMI2.

## Go straight to

- size: mostly one or two characters for each number: **E** (`mesen2-166`). Gain over A 1.50-3.8x, B 1.53-4.2x, C 1.21-3.6x, D 1.12-3.5x, F 1.47-3.0x.
- size: numbers of any size: **F** (`folly-154`). Gain over A 1.81-3.5x, B 2.1-4.0x, C 1.74-3.4x, D 2.1-4.1x, E 1.72-3.4x.
  - On a processor without BMI2: **A**. Gain over B 1.13-1.14x, C 0.94-0.97x, D 1.15-1.20x, E 0.95-0.99x.
- Anything else: **E** (`mesen2-166`), the best over all measured cases without special needs. Gain over A 1.01-3.8x.

## Notes

- E and F write more bytes than the number needs, so there must be room behind it. F holds at most eight characters, which is enough for 32 bits.
- The smallest 32-bit number has no positive partner. Test for it if it can occur.
