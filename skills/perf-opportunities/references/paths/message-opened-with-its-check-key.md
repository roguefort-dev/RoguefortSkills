# Message opened with its check key

Problem: Open a sealed message: derive a key, take the check key from the start of the key stream, test the sum, decrypt.

Search words: aead, chacha, poly1305, one pass

## Versions

- **A**: each step is a function of its own that starts from the key; the message is copied into a padded buffer
- **B** `redis-104`: the derived key is made once and handed to both steps
- **C** `redis-104` + `libsodium-014`: the rest of the first stream block, behind the check key, is used for the first bytes of the message
- **D** `redis-104` + `libsodium-014` + `haproxy-070`: the stream is combined with the message as it is made, without a buffer for the stream
- **E** `redis-104` + `libsodium-014` + `haproxy-070` + `blake3-034`: no padded copies: the message is combined with the stream straight into the target, one block at a time

## Go straight to

- size: up to about 1,000 bytes: **E** (`redis-104` + `libsodium-014` + `haproxy-070` + `blake3-034`). Gain over A 1.14-2.4x, B 1.10-1.93x, C 1.10-1.32x, D 1.04-1.33x.
- size: many thousand bytes: **A**. Gain over B 0.99-1.00x, C 0.99-1.00x, D 0.98x, E 0.95-0.96x.
- Anything else: **E** (`redis-104` + `libsodium-014` + `haproxy-070` + `blake3-034`), the best over all measured cases without special needs. Gain over A 1.05-2.4x.

## Notes

- See the path `message-encrypted-then-summed` if messages are long and the two passes over the data take the time.
- The text must not leave the function before the sum was compared, and the comparison must not stop at the first difference.
