# Counts that leave out listed parts

Problem: Count how often each byte occurs in a text, but leave out some listed parts, such as its comments.

Search words: histogram, byte frequency, excluded ranges, entropy

## Versions

- **A**: a loop over all bytes with a cursor in the list; it asks at each byte whether it lies in a listed part. Not if the parts come in no order.
- **B** `esbuild-009`: all bytes are counted without a question, then the bytes of the listed parts are counted once more and taken off
- **C**: only the stretches from the end of one part to the start of the next are counted. Not if the parts come in no order.

## Go straight to

- hits: the parts take a few percent of the text: **B** (`esbuild-009`). Gain over A 0.96-2.0x, C 0.91-0.99x.
- hits: the parts take about a third of the text: **C**. Gain over A 1.89-2.7x, B 1.47-1.95x.
  - If the parts come in no order: **B** (`esbuild-009`).
- hits: the parts take most of the text: **C**. Gain over A 5.7-15x, B 6.9-17x.
  - If the parts come in no order: **B** (`esbuild-009`).
- Anything else: **B** (`esbuild-009`), the best over all measured cases without special needs. Gain over A 0.77-2.0x. Slower than A in "256 KB, parts of about 400 bytes take 90%" (compiled for plain x86-64).

## Notes

- See the path `rows-left-between-excluded-runs` if the ranges that are left are wanted themselves, or the excluded places are bits.
- See the path `bytes-counted-into-uneven-bins` if the bytes to leave out are told by their values.
- No two parts may overlap. B would take the common bytes off twice, and in C a stretch would end before it begins. Join such parts first.
- B needs a count that can be taken back, so it does not work for the largest value, for example. C does.
