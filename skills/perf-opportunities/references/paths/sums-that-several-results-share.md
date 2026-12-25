# Sums that several results share

Problem: Each lane of a compute kernel turns 36 or 64 values into as many or fewer results, and several results contain the same partial sums.

Search words: winograd, common subexpression, register pressure, spill

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: all shared sums of the block are formed first and kept, then all results
- **B** `pffft-019`: the shared sums of a row or column are formed right before its results
- **C** `luajit-031`: no shared sums: every result is made straight from its inputs
- **D** `luajit-031`: the same, with the values in local arrays and loops over them

## Go straight to

- size: any: **B** (`pffft-019`). Gain over A 0.98-1.65x, C 0.95-1.88x, D 1.03-1.89x.

## Notes

- Ask the driver how many registers and how much scratch memory a kernel takes. Only the transform of 8x8 values spilled in the form A, and only there C gained over A as well.
- Not exactly the same result: within rounding.
