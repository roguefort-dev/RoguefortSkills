# Packed times compared field by field

Problem: Say which of two packed values, such as a version with a major number, a minor number and a build, comes first.

Search words: semver, composite key, integer compare, comparator

## Versions

- **A**: both values are taken apart into all fields, then the fields are compared in turn
- **B** `redis-049`: a field is taken out only when the fields before it were equal
- **C** `duckdb-005` + `polars-037`: all fields are put into one 64-bit number with the most important one on top, and the two numbers are compared
- **D** `haproxy-095`: all fields are taken out, and their differences are added up without a branch
- **E** `duckdb-005`: the 64-bit number is made once and kept beside the value. Takes more memory.

## Go straight to

- shape: the fields are fixed bits of one or two words: **E** (`duckdb-005`). Gain over A 1.28-3.6x, B 1.28-3.6x, C 1.00-1.27x, D 1.38-1.75x.
  - If memory is tight: **C** (`duckdb-005` + `polars-037`). Gain over A 1.14-3.6x, B 1.15-3.6x, D 1.19-1.57x.
- shape: the fields must be decoded, such as numbers in groups of seven bits: **E** (`duckdb-005`). Gain over A 11-13x, B 3.3-12x, C 11-13x, D 11-12x.
  - If memory is tight: **B** (`redis-049`). Gain over A 1.00-3.4x, C 1.03-3.8x, D 0.96-3.4x.
- Anything else: **C** (`duckdb-005` + `polars-037`), the best over all measured cases without special needs. Gain over A 0.89-3.6x. Slower than A in "groups of seven bits, first field decides 99%" (compiled with AVX-512).

## Notes

- See the path `time-identifiers-compared` if the values are identifiers of 16 bytes.
- See the path `order-by-score-then-name` if the last field is a text.
- Each field needs its fixed number of bits in the 64-bit number; a field that can grow beyond it gives a wrong order.
- A kept number must be made again with every change of the value.
- The kept numbers were read from a list of their own. The time to make them is not measured.
