# Cost not measured yet

Problem: Decide what a query does with an operation of unknown cost, while many equal queries arrive before the first one has measured it.

Search words: selectivity, optimizer, statistics, thundering herd

## Versions

- **A**: the query runs the unknown operation first and measures it
- **B** `victoriametrics-079`: the first query stores a very high cost before it measures; the others run the operation last until the real cost is there
- **C** `rocksdb-106`: the first query measures, the others wait for it
- **D**: the unknown operation always runs last, on the few rows that are left, and is never measured

## Go straight to

- use: the cost can be anything, the average time counts (fewest units): **D**. Gain over A 0.18-100x, B 0.18-100x, C 0.18-101x. Slower than A in "the operation costs 1, 1 query, average time" (compiled for plain x86-64), B in "the operation costs 1, 1 query, average time" (compiled for plain x86-64), C in "the operation costs 1, 1 query, average time" (compiled for plain x86-64).
- use: the operation is expensive (30 times a cheap test or more), the average time counts (fewest units): **D**. Gain over A 1.18-100x, B 1.18-100x, C 1.18-101x.
- use: the operation is cheap (a tenth of the test beside it), the average time counts (fewest units): **A**. Gain over B 1.00-5.4x, C 1.00-1.49x, D 5.5x.

## Notes

- The numbers come from a counted model with one cheap test beside the operation, not from a database.
- B: if the first query fails, the high cost must be taken back or run out after some time, else nobody measures again.
