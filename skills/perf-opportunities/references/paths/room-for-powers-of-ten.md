# Room for powers of ten

Problem: Find how often all numbers of a block can be multiplied by ten before one leaves 63 bits.

Search words: leading zeros, decimal, clz

## Versions

- **A**: the largest number is divided by each number of the block, then the quotient is compared with powers of ten
- **B**: each number is multiplied by ten until it no longer fits
- **C** `abseil-057`: each number is compared with a list of stored limits, from the highest power down
- **D** `abseil-057`: the same list from the lowest power up
- **E** `aeron-070`: the leading zeros of each number give a guess from a table, one test corrects it
- **F** `duckdb-035` + `aeron-070`: only the largest number of the block is found and asked

## Go straight to

- size: any: **F** (`duckdb-035` + `aeron-070`). Gain over A 4.5-80x, B 11-120x, C 2.3-79x, D 4.5-80x, E 1.65-11x.

## Notes

- See the path `raise-a-block-to-a-common-exponent` if the power is known and the numbers have to be multiplied.
- The number 0 has room for every power: test it before the division (A) and the leading zeros (E, F).
