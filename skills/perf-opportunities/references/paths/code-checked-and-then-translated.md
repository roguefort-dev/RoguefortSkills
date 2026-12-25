# Code checked and then translated

Problem: Check the functions of a module by rules, and translate them into another form.

Search words: validation, single pass, bytecode, wasm

## Versions

- **A**: one pass checks everything, a second one decodes again and translates
- **B** `ares-082`: the same, the second pass leaves out all tests of the bytes. Goes wrong for some inputs.
- **C** `sqlite-014`: each function is checked and translated in one pass
- **D**: one thread checks everything, then all threads translate. Needs several free threads.
- **E** `ares-082`: all threads check, then all translate without tests of the bytes. Goes wrong for some inputs. Needs several free threads.

## Go straight to

- threads: one; hits: the code is right: **C** (`sqlite-014`). Gain over A 1.54-1.90x, B 1.50-1.79x.
- threads: one; hits: there is a mistake somewhere: **A**. Gain over B 0.98-0.99x, C 1.32-1.67x.
- threads: 4: **C** (`sqlite-014`). Gain over D 2.1-3.3x, E 1.23-1.91x.
- Anything else: **C** (`sqlite-014`), the best over all measured cases without special needs. Gain over A 0.60-1.90x. Slower than A in "40 functions, one wrong in the middle, 1 thread, per byte" (compiled for plain x86-64).

## Notes

- C also runs with threads: each function goes to one thread, which checks and translates it.
- With threads the first mistake a thread finds need not be the first one in the module: take the lowest number of all.
- B and E are safe only if the second pass reads the very same bytes; nobody may change them in between.
- Not exactly the same result: within the output after a mistake: C has already translated some functions, which must be thrown away.
