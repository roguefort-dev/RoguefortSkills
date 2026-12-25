# Random flags one by one

Problem: Fill an array with random flags, one byte each, that are 1 with a chance of one half.

Search words: expand, random number, pdep, bernoulli

## Versions

- **A**: one call of the generator for each flag, of which one bit is used
- **B** `fnl-012`: the 64 bits of a call are kept and handed out one by one
- **C** `fnl-012`: the same with 32 bits of each call
- **D** `fnl-012`: for each 64 flags one call, and a loop of 64 rounds that shifts the word by the number of the flag
- **E** `fnl-012` + `ppsspp-186`: for each 64 flags one call; each 8 bits are spread over 8 bytes by one bit deposit. Needs BMI2.

## Go straight to

- size: about 10 flags: **D** (`fnl-012`). Gain over A 1.19-1.63x, B 0.98-1.22x, C 0.94-1.22x, E 0.97-1.03x.
- size: 1,000 flags or more: **E** (`fnl-012` + `ppsspp-186`). Gain over A 14-18x, B 6.8-11x, C 6.8-8.5x, D 1.33-4.1x.
  - On a processor without BMI2: **D** (`fnl-012`). Gain over A 4.2-10x, B 2.6-5.1x, C 2.1-5.1x.
- Anything else: **D** (`fnl-012`), the best over all measured cases without special needs. Gain over A 1.19-10x.

## Notes

- See the path `random-bytes-from-a-generator` if whole bytes are wanted.
- See the path `random-numbers-below-a-limit` if numbers below a small limit are wanted.
- See the path `random-choices-for-one-item` if each item needs a few different choices.
- All 64 bits of the generator must be good. Some simple generators have weak low bits; use only the upper ones there.
- The generator here is fast. The dearer a call is, the more the versions that waste no bits gain.
- On some older AMD processors the bit deposit is very slow.
- Not exactly the same result: within chance: the chances are the same, but the list differs from that of A for the same start of the generator.
