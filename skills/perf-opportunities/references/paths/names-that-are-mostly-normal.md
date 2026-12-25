# Names that are mostly normal

Problem: Bring each name to its normal form: small letters, and each run of "-", "_" and "." becomes one "-"; most names have that form already.

Search words: normalize, canonical, regex

## Versions

- **A**: one new text with small letters, then a second one without the runs of signs
- **B**: one new text of the right size, filled in one loop
- **C** `nats-065`: the name is tested byte by byte first; if it is normal, the input itself is returned
- **D** `nats-065`: the same test without an early end, so that the compiler can use vectors
- **E** `nats-065`: the test finds the first byte to change; the part before it is copied as it is
- **F** `nats-065` + `sqlite-111`: the test takes eight bytes at a time as one word
- **G** `nats-065` + `duckdb-115`: the test takes 16 bytes at a time
- **H** `abseil-084`: always a new text; the change of each byte has no branch

## Go straight to

- hits: most names are normal: **G** (`nats-065` + `duckdb-115`). Gain over A 4.1-17x, B 1.88-7.0x, C 1.06-2.9x, D 1.41-4.4x, E 1.01-2.9x, F 1.02-1.46x, H 1.82-7.5x.
- hits: hardly any name is normal: **H** (`abseil-084`). Gain over A 2.2-2.3x, B 1.03-1.05x, C 1.09-1.14x, D 1.44-1.47x, E 1.01-1.05x, F 1.15-1.20x, G 1.13-1.20x.
- Anything else: **G** (`nats-065` + `duckdb-115`), the best over all measured cases without special needs. Gain over A 1.89-17x.

## Notes

- See the path `ascii-lowercase` if only the case of the letters changes, and a copy is wanted every time.
- A returned input lives only as long as the input itself; a caller that keeps it needs a copy.
- Only ASCII letters are changed here.
- The test of eight bytes as one word is for ASCII or valid UTF-8: in other data a byte of 219 or more directly before a "Z" hides the "Z". The version with 16 bytes uses that test for names of fewer than 16 bytes.
