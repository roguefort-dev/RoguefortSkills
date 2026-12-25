# Structure of json text

Problem: Visit the brackets, commas, colons and starts of values in a JSON text in order.

Search words: simdjson, structural index, tokenizer, set bits

## Versions

- **A**: byte by byte, with a branch on the kind of each byte
- **B**: the same, but the end of a string is looked for at 16 places at once
- **C** `simdjson-001` + `simdjson-002` + `simdjson-046`: a first pass writes the places of the whole text into a list in new memory
- **D** `simdjson-001` + `simdjson-002` + `simdjson-046`: the same, and the list is kept for the next text. Takes more memory.
- **E** `simdjson-001` + `simdjson-002` + `simdjson-046`: the list holds 8,192 places and is filled again when it is used up
- **F** `simdjson-002` + `simdjson-046`: the bits for 64 bytes are used at once, without a list

## Go straight to

- shape: files with short strings, or mostly numbers: **F** (`simdjson-002` + `simdjson-046`). Gain over A 2.0-3.2x, B 1.31-4.0x, C 1.05-1.65x, D 1.02-1.27x, E 1.03-1.28x.
- shape: long strings; size: up to about 9 KB: **B**. Gain over A 2.5-6.6x, C 1.41-2.3x, D 1.16-1.60x, E 1.10-1.60x, F 1.22-1.85x.
- shape: long strings; size: 1 MB or more:
  - Compiled for plain x86-64: **B**. Gain over A 3.1x, C 1.19-1.39x, D 1.08-1.34x, E 1.08-1.09x, F 1.03x.
  - Compiled with AVX-512 allowed: **F** (`simdjson-002` + `simdjson-046`). Gain over A 2.2x, B 1.13-1.14x, C 1.11-1.27x, D 0.99-1.23x, E 1.00x.
- use: a list is needed and its memory counts (fewest KB used): **E** (`simdjson-001` + `simdjson-002` + `simdjson-046`). Gain over C 32-594x.
- Anything else: **F** (`simdjson-002` + `simdjson-046`), the best over all measured cases without special needs. Gain over A 2.0-3.6x.

## Notes

- See the path `structure-of-json-without-vectors` if the processor has no vector instructions.
- See the path `openings-without-a-closing-mark` if texts can be broken on purpose.
- See the path `short-strings-out-of-json` if the strings themselves are wanted.
- F holds no list at all. It fits only if the reader can take the places one after the other and does not go back.
- The bits must leave out what stands inside strings, also behind a backslash and across the border of 64 bytes.
- The texts were valid JSON. For broken texts the versions were not compared.
