# Named arguments of a call

Problem: Bind the arguments of a call, some of them given by name, to the parameters of a function.

Search words: keyword arguments, kwargs, intern, pointer comparison

## Versions

- **A**: a map from name to value is made for each call and asked for each parameter
- **B** `cpython-123`: values and names are passed as two arrays; each name is compared with the names of the parameters
- **C** `cpython-123` + `haproxy-098`: the same, and the lengths are compared before the characters
- **D** `h2o-002`: names that stand in the program exist only once, so their addresses are compared first; the texts only if no address is equal
- **E** `h2o-002`: the same, and the search goes on behind the last parameter found
- **F** `h2o-002`: names that stand in the program were replaced by the numbers of the parameters before the call; a name made at run time is compared as in the version with the lengths. Not if the function or the names of a call are known only when it runs.

## Go straight to

- size: no named values: **E** (`h2o-002`). Gain over A 8.4-9.4x, B 1.07-1.11x, C 1.08-1.09x, D 1.06-1.11x, F 0.97-1.02x.
- size: one to six named values; shape: all or nearly all names stand in the program: **F** (`h2o-002`). Gain over A 12-25x, B 1.85-6.4x, C 1.12-4.2x, D 1.51-3.7x, E 1.33-3.9x.
  - If the function or the names of a call are known only when it runs: **E** (`h2o-002`). Gain over A 5.4-16x, B 1.17-2.8x, C 0.78-1.32x, D 0.90-1.37x. Slower than C in "2 named values, one name in 10 made at run time, in order" (compiled for plain x86-64).
- size: one to six named values; shape: names made at run time: **C** (`cpython-123` + `haproxy-098`). Gain over A 5.7-12x, B 1.35-2.2x, D 1.14-1.53x, E 1.04-1.45x, F 1.00-1.10x.
- Anything else: **E** (`h2o-002`), the best over all measured cases without special needs. Gain over A 4.6-16x.

## Notes

- Equal texts at different addresses must still be found: never leave out the comparison of the texts.
- A name that no parameter has must be an error, and so must a name given twice or one whose parameter already has a value by its place. The code measured here tests only the first of these.
- The numbers of the names in the program are found once, when it is translated; that time is not in the numbers here. The search for a name made at run time is.
