# Reasons that repeat close together

Problem: Collect the reasons for a result while it is computed; the same reason comes again and again, and each one costs work later.

Search words: explanation

## Versions

- **A**: every reason is appended to a list. Not if each reason must be kept only once.
- **B** `re2-015`: a reason is appended only if it differs from the last one in the list. Not if each reason must be kept only once.
- **C** `re2-015`: it is compared with the last 8 in the list. Not if each reason must be kept only once.
- **D** `re2-015`: it is compared with the last 64 in the list. Not if each reason must be kept only once.
- **E** `re2-015`: it is compared with the last 64, the newest first, and the search stops at an equal one. Not if each reason must be kept only once.
- **F** `redis-003`: a hash set with a cheap hash tells whether it is new
- **G** `envoy-012`: the whole list is searched; above 32 entries a hash set takes over
- **H** `rocksdb-004`: every reason is appended; the list is sorted at the end and equal neighbours are removed. Not if the reasons must stay in the order in which they came.

## Go straight to

- use: a kept reason costs next to nothing later: **A**. Gain over B 1.02-3.7x, C 2.9-10x, D 3.3-25x, E 2.2-59x, F 4.6-14x, G 3.4-13x, H 9.9-42x.
  - If each reason must be kept only once: **F** (`redis-003`). Gain over G 0.62-1.61x, H 1.84-5.9x. Slower than G in "200 notes, equal behind each other, use 0 ns" (compiled with AVX-512).
- use: a kept reason costs 20 ns or more later; order: equal ones come directly one after another: **B** (`re2-015`). Gain over A 9.7-18x, C 1.04-1.95x, D 1.07-8.0x, E 1.01-2.2x, F 1.16-2.7x, G 1.07-2.8x, H 1.35-7.9x.
  - If each reason must be kept only once: **G** (`envoy-012`). Gain over F 0.99-1.46x, H 1.27-3.0x.
- use: a kept reason costs 20 ns or more later; order: other reasons come between equal ones: **F** (`redis-003`). Gain over A 3.8-15x, B 2.9-13x, C 1.04-4.6x, D 1.05-6.8x, E 1.05-11x, G 0.99-1.53x, H 1.33-5.0x.
- use: a kept reason costs 20 ns or more later; order: no reason comes twice: **A**. Gain over B 1.00-1.03x, C 1.01-1.13x, D 1.04-1.71x, E 1.09-2.9x, F 1.02-1.37x, G 1.02-1.34x, H 1.03-2.3x.
  - If each reason must be kept only once: **F** (`redis-003`). Gain over G 0.98-1.04x, H 1.01-1.68x.
- Anything else: **F** (`redis-003`), the best over all measured cases without special needs. Gain over A 0.07-15x. Slower than A in "20000 notes, equal none equal, use 0 ns" (compiled with AVX-512).

## Notes

- Measured with lists of 200 and 20,000 reasons that keep their memory between two uses.
- A cheap hash can be attacked: if strangers choose the reasons, take a hash with a secret key for F and G.
- To empty a hash set costs time for all its places. After one long list, F pays this for each short one, too, unless the set is made small again.
- Not exactly the same result: within repeats: every reason is kept at least once, but A to E can keep some more often.
