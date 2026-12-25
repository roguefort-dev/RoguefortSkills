# Send a reply of many pieces

Problem: Send a reply that consists of many separate pieces of memory over a socket.

Search words: writev, iovec, coalesce, http, scatter-gather

## Versions

- **A**: a system call for each piece
- **B** `seastar-051`: one call with a list of pointers to all pieces. Not if a piece can change or be freed before the call has sent it.
- **C**: all pieces are copied into one buffer, then one call
- **D** `netty-141`: pieces below 32 bytes are copied together, larger ones go into the list by pointer. Not if a piece can change or be freed before the call has sent it.
- **E** `netty-141` + `h2o-025`: the same with a limit of 1 KB. Not if a piece can change or be freed before the call has sent it.
- **F** `netty-141` + `h2o-025`: the same with a limit of 16 KB. Not if a piece can change or be freed before the call has sent it.
- **G** `redis-162`: pieces are copied into a chain of buffers of 16 KB, which are sent with one list

## Go straight to

- size: 100 values of 8 bytes to 1 KB: **C**. Gain over A 50-78x, B 1.10-1.11x, D 1.03-1.13x, E 1.03-1.14x, F 0.99-1.05x, G 1.00-1.05x.
- size: 20 values of 8 KB: **C**. Gain over A 9.4x, B 0.95-0.96x, D 0.95-0.96x, E 0.97-0.98x, F 1.01x, G 1.00-1.01x.
- size: 4 values of 128 KB: **B** (`seastar-051`). Gain over A 1.75x, C 1.13-1.14x, D 1.03-1.04x, E 1.02-1.03x, F 1.00-1.02x, G 1.30-1.32x.
  - If a piece can change or be freed before the call has sent it: **C**. Gain over A 1.54-1.55x, G 1.15-1.16x.
- size: one value of about 100 bytes: **C**. Gain over A 1.57-1.60x, B 0.97-1.00x, D 1.00-1.03x, E 1.00-1.03x, F 1.02-1.03x, G 1.02x.
- size: one value of 4 MB: **A**. Gain over B 1.02x, C 1.20-1.22x, D 1.00-1.01x, E 0.99-1.01x, F 1.03x, G 1.31-1.37x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.82-78x. Slower than A in "1 value of 4 MB" (compiled with AVX-512).

## Notes

- See the path `message-in-pieces` if the prices of a call and of a copied KB are known; the figures there are counted with such prices, not timed.
- Measured on Windows over the loopback, sender and reader on two cores of one die. A network card was not part of it.
- One call takes at most 1,024 pieces. With a non-blocking socket the pieces must stay until the last byte is sent.
- Small differences between the limits of D, E and F are noise. What matters is one call instead of hundreds.
