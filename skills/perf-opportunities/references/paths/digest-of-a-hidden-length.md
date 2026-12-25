# Digest of a hidden length

Problem: The SHA-256 digest of a message inside a record of known size, when the time must not show how long the message is.

Search words: constant time, tls, mac, side channel

## Versions

- **A**: the last six blocks are always worked on under a mask, the ones before as they are
- **B** `boringssl-014`: the smallest and the largest possible length give the blocks that need the mask
- **C**: all blocks under the mask

## Go straight to

- size: records of up to a few hundred bytes: **A**. Gain over B 0.99-1.00x, C 1.00x.
- size: records of 1 KB or more: **A**. Gain over B 0.96-1.00x, C 1.06-1.99x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- If the length is public, an ordinary digest over the message alone (`netty-167`) is the version to take; its time shows the length.
- Six blocks are enough because the message is at most 256 bytes shorter than the record.
