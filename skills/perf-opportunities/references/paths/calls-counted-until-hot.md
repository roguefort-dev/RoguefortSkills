# Calls counted until hot

Problem: Every call of a function adds to a counter until the function is found hot.

Search words: tiering, hotness, profile counter

## Versions

- **A**: a counter goes up at every call, for ever
- **B**: a test before the counter: it goes up only below the limit
- **C** `sqlite-137`: the entry of the function leads to a counting piece; when the function is hot, the entry is changed to the function itself
- **D**: the counters lie in a small table and are found by a hash; functions can share one. Not exact.

## Go straight to

- threads: 1: **A**. Gain over B 1.05-1.89x, C 1.03-1.97x, D 0.84-1.02x. Slower than D in "200 functions, 20 calls each on average, 1 threads" (compiled for plain x86-64).
- threads: 8: **B**. Gain over A 3.0-9.5x, C 0.92-1.96x, D 3.4-9.1x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.53-9.5x. Slower than A in "20000 functions, 20 calls each on average, 1 threads" (compiled with AVX-512).

## Notes

- See the path `calls-with-details-until-hot` if each call also notes details, such as the kinds of the arguments.
- The entry must be changed with one atomic store.
- A as measured finds a function hot again when its counter wraps.
- With several threads two of them can find the same function hot at once: let an atomic exchange decide who starts the compiler.
- Not exactly the same result: within functions found hot too early or never (D), and counts lost when several threads add.
