# Structure of json without vectors

Problem: Find the brackets, commas, colons and starts of values in a JSON text on a machine without vector instructions.

Search words: swar, tokenizer, set bits, parser

## Versions

- **A**: the masks of 64 bits that a vector version uses are built byte by byte, then their set bits are read
- **B** `simdjson-083`: one switch on the kind of the byte; strings, spaces and numbers are skipped in small inner loops

## Go straight to

- size: any: **B** (`simdjson-083`). Gain over A 2.7-3.1x.

## Notes

- See the path `structure-of-json-text` if the processor has vector instructions.
- The text must be valid JSON. For broken texts the two versions can give different lists.
