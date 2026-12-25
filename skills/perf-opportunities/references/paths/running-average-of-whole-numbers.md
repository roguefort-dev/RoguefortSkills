# Running average of whole numbers

Problem: Keep a running average of whole numbers, in which each new value has a small fixed weight, and compare it with a limit.

Search words: ewma, exponential smoothing, fixed point, queue length

## Versions

- **A**: a 64-bit float: the old average times (1 - w), plus the value times w
- **B**: the same with a 32-bit float
- **C**: a 32-bit float: the difference between value and average times w is added
- **D** `dpdk-065`: a whole number that holds the average times 2^n: minus itself shifted right by n, plus the new value; the limit is shifted once. Not if the weight is not one divided by a power of two.

## Go straight to

- use: one average takes in every value, so each step waits for the last: **D** (`dpdk-065`). Gain over A 1.71-1.85x, B 1.71-1.85x, C 2.7-2.9x.
  - If the weight is not one divided by a power of two: **A**. Gain over B 1.00x, C 1.56-1.60x.
- use: hundreds of averages lie side by side and each takes in one value in turn: **B**. Gain over A 1.96-2.3x, C 1.02-1.14x, D 0.93-1.05x.
- use: a different one of tens of thousands of averages each time, in random order: **A**. Gain over B 0.96-0.99x, C 0.91-1.02x, D 1.06-1.10x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.00-2.3x.

## Notes

- Only D errs by up to nearly one unit, because the shift drops the rest. That is much if the values themselves are only a few units large. The two forms with 32-bit floats stay very near to A for such values, but their error grows with the values and with a smaller weight: with a weight of 1/512 it can pass one unit from some tens of thousands on.
- In D the largest value, and the limit, times 2^n must fit into the whole number: with 32 bits and n = 9 that is about eight million.
- A value that comes for an average in random order mostly waits for memory: there the arithmetic hardly counts.
- Not exactly the same result: within less than one unit of the average for values up to about 1,000, so the comparison can differ close to the limit.
