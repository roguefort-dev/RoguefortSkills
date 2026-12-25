# Few random bytes at a time

Problem: Get a few random bytes for each request.

Search words: csprng, getrandom, system call, uuid

## Versions

- **A**: each request asks the operating system
- **B** `redis-161`: a generator of the program (a cipher with a seed from the system) that makes a kilobyte at a time and changes its key each time
- **C** `sqlite-053`: 4 KB are taken from the system at once and handed out in pieces; requests above 1 KB go to the system
- **D** `folly-012`: a short hash of a counter. Not if nobody may be able to guess the bytes (keys, tokens, session numbers).
- **E** `nginx-101`: SipHash of a counter with a secret key. Not if nobody may be able to guess the bytes (keys, tokens, session numbers).

## Go straight to

- size: 8 to 16 bytes: **D** (`folly-012`). Gain over A 7.6-82x, B 1.37-2.5x, C 1.21-2.2x, E 3.2-3.8x.
  - If nobody may be able to guess the bytes (keys, tokens, session numbers): **C** (`sqlite-053`). Gain over A 5.7-39x, B 0.99-1.39x.
- size: 100 to 1,000 bytes: **C** (`sqlite-053`). Gain over A 1.47-11x, B 1.02-1.89x, D 1.14-1.66x, E 3.3-5.0x.
- size: 64 KB: **A**. Gain over B 1.60-2.3x, C 1.00x, D 2.1x, E 6.2-6.4x.
- Anything else: **C** (`sqlite-053`), the best over all measured cases without special needs. Gain over A 1.00-39x.

## Notes

- See the path `random-words-from-a-block-generator` if single numbers of 32 bits are taken from a generator in the program.
- See the path `random-identifiers-for-each-row` if a whole column of random identifiers is written.
- See the path `random-bytes-from-a-generator` if a whole array is filled and the bytes need not be secret.
- B and C must wipe what they have handed out. After a fork or a restored snapshot of a machine both copies would give out the same bytes: throw the store away and seed again.
- B, C, D and E need a state for each thread, or a lock.
- Do not write the cipher yourself: use the generator of a known library, which does what B does.
- Measured on Windows, which makes random bytes without entering the kernel. For half of the measurements a short system call was put before each request to the system, in place of a system that enters the kernel each time.
- Not exactly the same result: within the bytes themselves: they are random.
