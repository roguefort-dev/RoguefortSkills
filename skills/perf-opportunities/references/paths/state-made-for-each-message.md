# State made for each message

Problem: Compute a keyed checksum of each message; the tables made from the key are the same for all messages of a session.

Search words: siphash, ghash, hmac, key schedule

## Versions

- **A**: each message copies the key tables and allocates its changing state
- **B** `nginx-054`: the changing state is an array inside the handle; the key tables are copied
- **C** `zstd-051`: the handle holds a pointer to the key tables; the state is allocated. Not if the key can be freed or changed while a message is still open.
- **D** `nginx-054` + `zstd-051`: a pointer to the key tables, and the state inside the handle. Not if the key can be freed or changed while a message is still open.
- **E** `nginx-082`: the session keeps one context and sets its state back for each message. Not if a session can have several messages open at once.
- **F** `haproxy-064`: a pointer to the key tables; the state is allocated when the first byte comes. Not if the key can be freed or changed while a message is still open.

## Go straight to

- size: messages of about 16 bytes: **B** (`nginx-054`). Gain over A 1.65-1.76x, C 1.48-1.64x, D 0.91-0.94x, E 0.92-0.98x, F 1.50-1.62x.
- size: messages of 256 bytes: **A**. Gain over B 0.86-0.96x, C 0.94-1.00x, D 0.87-0.95x, E 0.88-0.96x, F 0.92-1.00x. Slower than B in "one session, 256 bytes, half of them given up, a message" (compiled with AVX-512), D in "one session, 256 bytes, half of them given up, a message" (compiled with AVX-512), E in "5,000 sessions in turn, 256 bytes, half of them given up, a message" (compiled for plain x86-64).
- size: messages of 4 KB: **A**. Gain over B 1.00x, C 1.00x, D 0.99-1.00x, E 0.99-1.00x, F 1.00x.
- use: many open contexts that have not seen data yet, and their memory counts (fewest bytes): **F** (`haproxy-064`). Gain over A 45x, B 43x, C 14x, D 13x, E 43x.
  - If the key can be freed or changed while a message is still open: **B** (`nginx-054`). Gain over A 1.05x, E 1.00x.
- Anything else: **B** (`nginx-054`), the best over all measured cases without special needs. Gain over A 1.00-1.76x.

## Notes

- From 256 bytes on the work on the message itself is nearly all of the time.
- B and D need an upper limit for the size of the state: 208 bytes here. Check it when a new method is added.
- Clear a state that depends on a secret key when the message is done.
