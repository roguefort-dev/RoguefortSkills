# Random choices for one item

Problem: Each item needs three random choices whose numbers of values are powers of two, such as a side, one of 8 directions and a size.

Search words: bit field, generator, rng, xorshift

## Versions

- **A**: a call of the generator for each choice
- **B** `fnl-012`: one call for each item; the choices are bit fields of the word that do not overlap

## Go straight to

- size: any: **B** (`fnl-012`). Gain over A 1.91-2.3x.

## Notes

- See the path `random-flags-one-by-one` if each item needs a single bit.
- See the path `random-bytes-from-a-generator` if an array of bytes is filled.
- Take the fields from the upper bits if the generator has weak low ones.
- A choice whose number of values is no power of two needs more bits and a new draw at times, or some values come a little more often.
- Not exactly the same result: within chance: the chances are the same, but the list differs from that of A for the same start of the generator.
