# Division by one or two

Problem: Divide a whole number without a sign by 1 or 2, chosen at run time.

Search words: conditional move

## Versions

- **A**: a division by the variable
- **B** `abseil-064`: a test for the two divisors, with a constant division in each branch
- **C** `dolphin-248` + `jpegturbo-041`: a multiplier for each divisor is read from a table, multiplied, and shifted
- **D**: a shift by a count that is worked out from the divisor

## Go straight to

- use: any mix of the two divisors: **B** (`abseil-064`). Gain over A 2.0x, C 1.16-1.27x, D 1.00x.

## Notes

- D works only for powers of two. For numbers with a sign it rounds negative ones down and not towards zero.
