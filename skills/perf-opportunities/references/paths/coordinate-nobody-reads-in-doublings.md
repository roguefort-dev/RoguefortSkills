# Coordinate nobody reads in doublings

Problem: Multiply a point of a curve by a number: four doublings, then an addition from a table, again and again.

Search words: elliptic curve, scalar multiplication, projective

## Versions

- **A**: every step works out all four coordinates
- **B** `opus-012`: a doubling works out the fourth coordinate only if an addition comes next
- **C** `opus-012`: the addition leaves the fourth coordinate out as well, because a doubling comes next. Not if an addition can be followed by another addition.

## Go straight to

- size: any: **B** (`opus-012`). Gain over A 1.07-1.08x, C 0.96-0.97x.

## Notes

- See the path `state-update-with-unused-output` if a whole output of a step is not read.
- See the path `many-multiples-of-one-point` if each bit costs an addition, or the point is always the same.
- A function that returns such a point should return a type without the fourth coordinate: then nobody can read the missing value.
- The entry of the table is chosen by a digit of the number. For secret numbers read all entries and pick with a mask.
- Not exactly the same result: within the fourth coordinate, which C does not give at the end; the other three are the same.
