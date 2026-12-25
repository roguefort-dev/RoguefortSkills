# Different values of a unique column

Problem: Return the different values of a column that is declared unique.

Search words: distinct, unique constraint, query plan, primary key

## Versions

- **A**: a hash set drops the duplicates
- **B** `sqlite-030`: no check: the values are passed on. Not if the column has no enforced rule that makes it unique.

## Go straight to

- size: any: **B** (`sqlite-030`). Gain over A 19-20x.
  - If the column has no enforced rule that makes it unique: **A**.

## Notes

- See the path `needless-plan-steps` if the needless step is a join.
- A unique column can still hold several missing values in many databases: it must be declared as never missing too.
- Not exactly the same result: within the order of the values.
