# Several digests of one message

Problem: Make several blocks of output from one message with a hash function; only the last step differs from block to block.

Search words: hash state, midstate, xof, finalization, blake3

## Versions

- **A**: the message is hashed again for each block of output
- **B** `boringssl-018`: the message is hashed once; for each block of output the state is copied and ended
- **C** `blake3-007`: the message is hashed once; the inputs of the last step are kept in a record, and each block of output is one more step. Not if the hash comes from a library that does not give out its inner state.

## Go straight to

- size: one block of output, or a message that fits into one step: **A**. Gain over B 0.94-1.04x, C 0.90-1.03x. Slower than C in "message of 32 bytes, 32 blocks of output" (compiled with AVX-512).
- size: two blocks of output or more, from a message of a thousand bytes or more: **B** (`boringssl-018`). Gain over A 1.86-33x, C 0.94-1.01x.
- Anything else: **B** (`boringssl-018`), the best over all measured cases without special needs. Gain over A 0.96-33x.

## Notes

- See the path `digest-of-a-growing-transcript` if the message itself goes on growing between two digests.
- End a copy, never the running state itself: ending changes it.
- The state and the record may hold secret data. Clear them after the last block.
