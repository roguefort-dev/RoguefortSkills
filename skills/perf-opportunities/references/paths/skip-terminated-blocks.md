# Skip terminated blocks

Problem: Pass on blocks of known size that each end in CR LF, from data that arrives in reads of any length.

Search words: chunked encoding, http, state machine, crlf, streaming

## Versions

- **A**: a number for the rest of the block and a state for each byte of the end, all tested in each step. Not if a wrong end must be noticed.
- **B** `haproxy-088`: if the block and its end lie completely in the read, both are passed in one step; else as A. Not if a wrong end must be noticed.
- **C** `haproxy-089`: a switch jumps to the state where the last read ended, and each state goes on to the next. Not if a wrong end must be noticed.
- **D** `uws-012`: the two bytes of the end are counted into the rest of the block, so there is only one number and no state. Not if a wrong end must be noticed.
- **E** `uws-012`: the same, and the two bytes are compared when they pass

## Go straight to

- size: any: **D** (`uws-012`). Gain over A 1.36-2.2x, B 0.87-1.37x, C 1.02-1.67x, E 1.17-2.4x. Slower than B in "blocks of 1000-8000, reads up to 65536, ns per block" (compiled with AVX-512).
  - If a wrong end must be noticed: **E** (`uws-012`).

## Notes

- Test the size for overflow before two is added to it.
- The handler gets a block in pieces if it is spread over several reads.
- B came close to D only for blocks of 20 bytes or more, best when a read held many of them whole. It was not reliably faster.
- Not exactly the same result: within the test of the end: only E notices a block that does not end in CR LF.
