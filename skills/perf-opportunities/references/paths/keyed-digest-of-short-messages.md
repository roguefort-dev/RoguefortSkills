# Keyed digest of short messages

Problem: Compute a keyed digest (HMAC with SHA-256) for each message.

Search words: copy of the state, common prefix

## Versions

- **A**: the two blocks made from the key are hashed again for every message
- **B** `golang-054`: the states after the two key blocks are saved; each message starts from a copy
- **C** `envoy-103`: the digest instructions of the processor, chosen when the program runs; the key blocks are hashed every time. Not if the processor has no SHA instructions.
- **D** `golang-054` + `envoy-103`: digest instructions and saved states. Not if the processor has no SHA instructions.

## Go straight to

- size: up to about 200 bytes; rate: a key serves two messages or more: **D** (`golang-054` + `envoy-103`). Gain over A 4.6-6.3x, B 3.0-4.3x, C 1.20-1.58x.
  - If the processor has no SHA instructions: **B** (`golang-054`). Gain over A 1.32-1.97x.
- size: about 32 bytes; rate: each message has a new key: **C** (`envoy-103`). Gain over A 3.8-4.0x, B 3.8-4.0x, D 1.02x.
  - If the processor has no SHA instructions: **A**. Gain over B 0.99-1.00x.
- size: thousands of bytes: **C** (`envoy-103`). Gain over A 4.9-5.3x, B 4.7-5.1x, D 0.97x.
  - If the processor has no SHA instructions: **A**. Gain over B 0.96-0.97x.
- Anything else: **B** (`golang-054`), the best over all measured cases without special needs. Gain over A 1.00-1.97x.

## Notes

- The saved states are as secret as the key. Clear them when the key is given up.
