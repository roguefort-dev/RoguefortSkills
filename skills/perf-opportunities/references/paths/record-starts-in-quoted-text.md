# Record starts in quoted text

Problem: Cut a CSV text into chunks and find where the first record of each chunk begins; a line break inside quotes ends no record.

Search words: speculative

## Versions

- **A**: one pass over the text, byte by byte, counts the quotes and takes the first line break behind an even number
- **B** `simdjson-046` + `simdjson-047`: one pass with masks for 64 bytes: a running exclusive or of the quote bits marks what is inside quotes, and one bit goes on to the next block
- **C** `questdb-018`: each thread notes for its chunk the first line break for both cases, an even and an odd number of quotes before it; the counts then tell which one holds. Needs several free threads.
- **D** `questdb-018` + `simdjson-046` + `simdjson-047`: the same, but each thread uses the masks for 64 bytes. Needs several free threads.

## Go straight to

- size: texts of about 64 KB: **D** (`questdb-018` + `simdjson-046` + `simdjson-047`). Gain over A 25-67x, B 0.99-1.75x, C 3.8-6.8x.
  - On one thread: **B** (`simdjson-046` + `simdjson-047`). Gain over A 16-62x.
- size: texts of 1 MB or more: **D** (`questdb-018` + `simdjson-046` + `simdjson-047`). Gain over A 95-320x, B 4.0-6.2x, C 12-43x.
  - On one thread: **B** (`simdjson-046` + `simdjson-047`). Gain over A 18-66x.
- Anything else: **B** (`simdjson-046` + `simdjson-047`), the best over all measured cases without special needs. Gain over A 16-66x.

## Notes

- See the path `separators-outside-quotes` if the places of all separators are wanted, not only the starts of the records.
- Quotes inside a field must be doubled. A backslash before a quote needs more cases.
- A chunk that lies inside one long field has no record start: all versions say so, and the chunk belongs to the one before.
- Measured with 8 chunks and 8 threads that wait for work without sleeping, each on a core of its own. Starting or waking threads costs more than the whole scan of a short text.
