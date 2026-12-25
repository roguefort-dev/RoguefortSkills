# Multiply column saturating

Problem: Multiply every whole number of a column by one factor and give the largest or smallest value where the product does not fit.

Search words: overflow, clamp

## Versions

- **A**: a product of twice the width, compared with the limits
- **B**: a checked product, and a branch if it overflowed
- **C**: the product is divided by the factor and compared with the number
- **D** `clickhouse-050`: the largest and the smallest number that fit are worked out before the loop; each number is compared with them
- **E** `clickhouse-050`: the same, but the product is always made, and the comparisons choose the result
- **F** `polars-056`: a whole block is compared with the bounds; if all fit, a loop of plain products, else one number at a time

## Go straight to

- size: any: **D** (`clickhouse-050`). Gain over A 2.5-25x, B 1.43-7.5x, C 1.43-7.2x, E 0.92-1.09x, F 0.90-2.0x. Slower than F in "n=3000000, 50% too large" (compiled with AVX-512).

## Notes

- The bounds, the division and the checked product here are for a factor above zero. For a negative factor the bounds change places and so do the two limits; a factor of 0 needs a way of its own before the loop.
- The smallest result here is minus the largest number. If the smallest number of the type is wanted, which is one further from zero, its bound must be worked out by a division of its own.
- The version that always multiplies needs a product that may wrap (in C one of numbers without a sign).
