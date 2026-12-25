# Rare kind with a rarer kind inside

Problem: Most objects are plain, a few are special, and some of these are of a rarer kind that is noted in another record; choose the way for each object.

Search words: short-circuit, unlikely, cache miss, nested if

## Versions

- **A**: both facts are loaded for every object, then tested
- **B**: both tests stand in one condition joined by "and"; the compiler chooses the order of the loads
- **C** `aeron-017`: the test for special comes first, and the other record is loaded only inside it
- **D**: the object itself is marked with the rarer kind too, so one word answers both. Not if nobody can mark the object when it becomes special, or the other record can change later.

## Go straight to

- rate: up to about 2 special objects in 100:
  - Compiled for plain x86-64: **C** (`aeron-017`). Gain over A 1.67-2.5x, B 0.99-1.04x, D 0.93-0.98x.
  - Compiled with AVX-512 allowed: **D**. Gain over A 1.73-2.1x, B 1.00-1.51x, C 1.00-1.46x.
    - If nobody can mark the object when it becomes special, or the other record can change later: **C** (`aeron-017`). Gain over A 1.44-2.1x, B 1.00-1.03x.
- rate: about 30 special objects in 100: **D**. Gain over A 1.13-1.24x, B 1.14-1.23x, C 1.14-1.24x.
  - If nobody can mark the object when it becomes special, or the other record can change later: **A**. Gain over B 0.98-1.01x, C 0.99-1.01x.
- Anything else: **C** (`aeron-017`), the best over all measured cases without special needs. Gain over A 0.99-2.5x.

## Notes

- See the path `features-that-are-mostly-off` if the question is whether work for a feature is done at all.
- In A both loads were forced. B and C were the same here, because this compiler kept the order. Others have loaded both facts first: look at the machine code, or write C.
