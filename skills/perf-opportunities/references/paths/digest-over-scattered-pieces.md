# Digest over scattered pieces

Problem: A digest or checksum over a message that lies in several pieces.

Search words: concatenate, scatter-gather, iovec

## Versions

- **A**: all pieces are copied into a new buffer, then one call
- **B**: all pieces are copied into a buffer that is kept, then one call
- **C** `boringssl-118`: the function takes a list of pieces and carries a part of a block over each border. Not if the function takes only one piece and cannot be changed.
- **D** `boringssl-118` + `victoriametrics-058`: the same, but small pieces are gathered in a small buffer first. Not if the function takes only one piece and cannot be changed.

## Go straight to

- size: pieces of 800 bytes or more: **C** (`boringssl-118`). Gain over A 1.00-9.3x, B 0.88-1.73x, D 0.96-1.01x. Slower than B in "light sum, 20 pieces of 800, from 64 MB" (compiled for plain x86-64).
  - If the function takes only one piece and cannot be changed: **B**. Gain over A 1.00-5.4x.
- size: pieces of a few bytes to about 100 bytes: **B**. Gain over A 1.02-4.6x, C 0.93-1.77x, D 0.84-1.24x. Slower than D in "digest instructions, 200 bytes in 3 pieces, from 64 MB" (compiled for plain x86-64).
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.00-5.4x.

## Notes

- See the path `send-a-reply-of-many-pieces` if the pieces are sent, not hashed.
