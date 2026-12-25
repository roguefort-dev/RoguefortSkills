# Missing key in short list

Problem: Ask a request for a few names, most of which are not among its fields; the list is new for each request.

Search words: linear search, bloom, negative lookup

## Versions

- **A**: the list is walked and each name compared
- **B** `mgba-197`: while the list is filled, a filter of 256 bits is filled from four characters and the length; the walk runs only if the filter says perhaps
- **C** `mgba-197`: the same with four words of 64 bits and a hash over the whole name
- **D** `haproxy-009` + `curl-050`: while the list is filled, a hash without collisions gives the number of a known name, and the value goes to its place. Not if the names that will be asked for are not known before.

## Go straight to

- size: up to 4 names asked for each request: **A**. Gain over B 1.57-3.7x, C 2.6-7.7x, D 0.81-3.5x. Slower than D in "4 fields, 4 asked, 100% present" (compiled for plain x86-64).
- size: about 16 names asked for each request: **D** (`haproxy-009` + `curl-050`). Gain over A 1.38-2.9x, B 1.21-2.5x, C 2.9-6.0x.
  - If the names that will be asked for are not known before: **A**. Gain over B 0.70-1.29x, C 1.65-3.5x. Slower than B in "40 fields, 16 asked, 0% present" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `find-record-key-in-short-list` if the keys are records of many fields and the comparison takes the time.
- The price for a filter or a table is paid for each field while the list is filled, so it depends on how often a list is asked.
- Not exactly the same result: within which value counts if a name occurs twice: the walk finds the first, the place for each name keeps the last.
