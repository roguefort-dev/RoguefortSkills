# Counter of twelve or more bytes

Problem: Add one to a counter of 8 to 32 bytes or more, lowest byte first, as for the number of a message.

Search words: nonce, increment, big integer, byte swap

## Versions

- **A**: a loop over all bytes that hands the carry on
- **B** `golang-080`: a loop over bytes that ends as soon as nothing is carried. Its time depends on the input: not for secrets.
- **C**: words of 8 bytes with the carry, the rest byte by byte
- **D** `cmsisdsp-004`: straight code for 8, 12 and 24 bytes, all other lengths byte by byte
- **E** `cmsisdsp-004`: straight code for 8, 12 and 24 bytes, all other lengths by words

## Go straight to

- size: 12 bytes: **E** (`cmsisdsp-004`). Gain over A 1.71-2.2x, B 0.90-1.11x, C 1.33-1.71x, D 1.11-1.26x.
- size: 24 bytes: **E** (`cmsisdsp-004`). Gain over A 3.6-4.3x, B 1.00-1.27x, C 1.21-1.51x, D 1.00-1.44x.
- size: 100 bytes: **B** (`golang-080`). Gain over A 16-20x, C 1.74-1.95x, D 16-20x, E 1.81-2.1x.
  - If the input is secret: **C**. Gain over A 9.1-10x, D 9.0-10x, E 1.02-1.10x.
- size: mixed lengths from 8 to 100 bytes: **B** (`golang-080`). Gain over A 4.9-7.2x, C 2.5-3.8x, D 4.3-6.3x, E 1.95-3.0x.
  - If the input is secret: **E** (`cmsisdsp-004`). Gain over A 2.4-2.5x, C 1.25-1.30x, D 2.0-2.2x.
- Anything else: **E** (`cmsisdsp-004`), the best over all measured cases without special needs. Gain over A 1.71-10x.

## Notes

- The time of B shows how many low bytes were 255. That is harmless for a counter that everybody may know.
- No version reports that the counter has wrapped around to 0; a number that must never repeat needs that test.
