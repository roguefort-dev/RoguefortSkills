# Expression for each row

Problem: Evaluate an arithmetic and logical expression for each row of a table.

Search words: expression tree, vectorized execution, interpreter, bytecode

## Versions

- **A**: a recursive walk over the tree of the expression for each row
- **B** `postgresql-034`: a flat list of steps with a small stack of values, gone through for each row
- **C** `postgresql-034`: the same list, but a step takes a column or a constant as its right side in one go
- **D**: a closure for each node, made once; columns and constants are bound into the closure of their parent
- **E** `postgresql-034` + `postgresql-036`: the same list of steps, but each step runs over 1,024 rows before the next one starts
- **F** `postgresql-042`: a loop written for exactly this expression. Not if the expression is known only at run time.

## Go straight to

- shape: one comparison of a column with a constant: **F** (`postgresql-042`). Gain over A 16-68x, B 12-50x, C 11-47x, D 5.2-18x, E 1.19-5.2x.
  - If the expression is known only at run time: **E** (`postgresql-034` + `postgresql-036`). Gain over A 11-22x, B 7.8-16x, C 7.8-15x, D 2.7-5.9x.
- shape: several operations: **E** (`postgresql-034` + `postgresql-036`). Gain over A 13-33x, B 11-27x, C 8.4-23x, D 4.2-10x.
- Anything else: **E** (`postgresql-034` + `postgresql-036`), the best over all measured cases without special needs. Gain over A 11-33x.

## Notes

- See the path `rules-with-optional-parts` if the steps are a few tests that may be missing.
- E runs every step for all 1,024 rows. If the right side of an AND must not be evaluated for some rows (it can fail there), those rows must be left out of the step.
- B, C and E need a stack with a place for the deepest expression: work out its depth when the list is made. In E each place is a buffer of 1,024 values.
- E is for many rows at a time; the smallest table here had 100 rows.
