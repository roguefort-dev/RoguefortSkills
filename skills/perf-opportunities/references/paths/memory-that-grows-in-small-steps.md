# Memory that grows in small steps

Problem: Open a reserved range of addresses step by step as a memory grows, and set it back for the next user.

Search words: commit, system call, realloc, mprotect

## Versions

- **A**: the access rights of the whole open range are set at each step, and those of the whole reserved range for the next user
- **B** `curl-076`: only the rights that change are set: the pages between the old and the new end
- **C** `redis-025`: rights are opened in doubling steps; each access tests the size. Not if the accesses cannot test the size themselves.
- **D**: the whole range is open from the start; each access tests the size. Not if the accesses cannot test the size themselves.

## Go straight to

- size: any: **D**. Gain over A 285-853x, B 18-90x, C 18-90x.
  - If the accesses cannot test the size themselves: **B** (`curl-076`). Gain over A 5.0-16x.

## Notes

- See the path `memory-reset-between-requests` if the old contents must be cleared for the next user.
- In the tested versions the processor does not catch an access behind the size: the test must stand in front of every access.
- An open range counts as used memory on systems that promise memory in advance, even if no page was touched.
- No version clears the bytes of the user before: that is a step of its own.
- Most of the time goes into the first access to each page after its rights came back, not into the calls. So fewer calls, as with doubling steps, save little.
