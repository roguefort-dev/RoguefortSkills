# Marks of a group made visible

Problem: Make several marks visible to other threads, then look at something that another thread may have set.

Search words: memory barrier, fence, dekker, store-load

## Versions

- **A**: every mark is a store with full order
- **B**: every mark is a store with full order, and one more full fence stands behind the group
- **C** `haproxy-113` + `crossbeam-018`: release stores, and only the last mark is a store with full order. Not if the code must be right by the rules of the language, or on processors other than x86-64.
- **D** `haproxy-113`: release stores, then one full fence

## Go straight to

- size: a single mark: **A**. Gain over B 1.79-3.5x, C 0.92-1.00x, D 1.37-2.9x.
- size: groups of about 4 marks: **C** (`haproxy-113` + `crossbeam-018`). Gain over A 1.92x, B 3.1x, D 1.67-1.68x.
  - If the code must be right by the rules of the language, or on processors other than x86-64: **D** (`haproxy-113`). Gain over A 1.14-1.15x, B 1.82-1.85x.
- size: groups of 16 marks or more: **D** (`haproxy-113`). Gain over A 2.5-6.9x, B 2.9-7.0x, C 0.88-1.40x. Slower than C in "groups of 16, one thread" (compiled for plain x86-64).
- Anything else: **D** (`haproxy-113`), the best over all measured cases without special needs. Gain over A 0.35-6.9x. Slower than A in "groups of 1, one thread" (compiled with AVX-512).

## Notes

- See the path `flag-stored-before-another-is-read` if a single flag is stored before the look.
- The full fence before the look at the other flag must stay: with release stores alone both threads can miss each other.
- The prices are those of x86-64, where a release store is a plain store.
- C is safe through the exchange instruction of x86-64. The rules of the language order only the last mark before the look, so the marks before it could still be unseen; the fence of D covers all of them.
- For a single mark A and C are the same instruction.
- Not exactly the same result: within the moment at which others see the marks before the last one.
