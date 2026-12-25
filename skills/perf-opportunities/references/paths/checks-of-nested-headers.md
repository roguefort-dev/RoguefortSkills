# Checks of nested headers

Problem: Check the ranges of nested headers and arrays in an untrusted file, with a budget that stops amplified work.

Search words: bounds check, denial of service, validation, parser

## Versions

- **A** `capnp-001`: every checked range is charged to the budget
- **B** `capnp-001` + `harfbuzz-060`: only arrays are charged; headers of fixed size below a parent that was charged get the range check alone

## Go straight to

- size: any: **B** (`capnp-001` + `harfbuzz-060`). Gain over A 1.06-4.3x.

## Notes

- Without any budget it is faster still, but then a small hostile file can cause endless work.
- Not exactly the same result: within files that use up the budget: A refuses some that B still reads.
