# Record made of several pieces

Problem: Encrypt a record that is made from several pieces in different buffers, and sum it, into an output.

Search words: aead, scatter-gather, tls, aes, one pass

## Versions

- **A**: the pieces are joined in a new buffer, which is then encrypted into the output
- **B**: the pieces are joined in a buffer that is kept
- **C** `aeron-048`: the pieces are copied straight to their place in the output, and the cipher works there in place
- **D** `boringssl-118`: the cipher takes a list of pieces and carries a part of a block over each border. Not if the cipher takes only one piece and cannot be changed.
- **E** `boringssl-118` + `haproxy-048`: the same, and a block that crosses a border is put together in the output. Not if the cipher takes only one piece and cannot be changed.

## Go straight to

- size: any: **C** (`aeron-048`). Gain over A 1.05-3.6x, B 0.96-1.17x, D 0.89-1.70x, E 0.88-1.90x. Slower than D in "header, body, one byte, from 64 MB, per byte" (compiled with AVX-512), E in "header, body, one byte, from 64 MB, per byte" (compiled with AVX-512).

## Notes

- See the path `digest-over-scattered-pieces` if there is only a sum and no output.
- C and E put plain text into the output before it is encrypted: do not use them if others can read the output meanwhile. B keeps the plain text in its buffer until the next record.
