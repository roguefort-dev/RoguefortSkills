# Counts that give a vector its number

Problem: Give a vector of n whole numbers, whose magnitudes add up to k, its number among all such vectors.

Search words: pvq, combinatorial number, enumeration, binomial, opus

## Versions

- **A**: for each place the count of vectors is worked out from its recurrence in a new list
- **B** `opus-016`: the vector is read from its end, and one row of counts moves on by one for each place
- **C** `opus-020`: all counts stand in a table made once, as a triangle that is read with minimum and maximum. Not if no small limit is known for n and k.
- **D** `opus-020`: the same table as a full square. Not if no small limit is known for n and k.

## Go straight to

- size: any: **D** (`opus-020`). Gain over A 14-68x, B 2.0-4.3x, C 1.00-1.25x.
  - If no small limit is known for n and k: **B** (`opus-016`). Gain over A 4.3-18x.

## Notes

- With n and k up to 32 the triangle takes 5 KB and the square 9 KB; both grow with the square of the limit.
- The counts grow fast: check the largest one against the type.
