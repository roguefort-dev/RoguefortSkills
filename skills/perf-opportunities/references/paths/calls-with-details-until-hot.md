# Calls with details until hot

Problem: Every call of a function is counted and notes details for a later compiler, such as the kind of its argument.

Search words: profiling, tiering, feedback, type profile

## Versions

- **A**: count and details at every call, for ever
- **B** `re2-005` + `sqlite-137`: only counted at first, details from half of the limit on; when the function is hot, its entry is changed and neither runs. Not if details of the first calls are needed.

## Go straight to

- threads: 1: **A**. Gain over B 1.02-2.0x.
- threads: 8: **B** (`re2-005` + `sqlite-137`). Gain over A 1.10-14x.
  - If details of the first calls are needed: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `calls-counted-until-hot` if only the number of calls is wanted.
- With several threads counts and details can get lost, and two threads can find the same function hot at once: let an atomic exchange decide.
- Not exactly the same result: within the details: B has none of the first calls.
