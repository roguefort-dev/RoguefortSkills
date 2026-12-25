# Digest of a growing transcript

Problem: Give the digest of all messages so far, at one or more places of a conversation whose digest algorithm is agreed on in its first message.

Search words: transcript hash, clone, tls, sha, copy of the state

## Versions

- **A**: all messages are kept; each question hashes them from the beginning
- **B** `boringssl-018`: messages are kept only until the algorithm is known, then a running digest takes them and the data is dropped; a question ends a copy of the state. Not if somebody needs the messages again later.
- **C** `boringssl-018`: the same running digest, but the messages are kept as well
- **D**: no messages are kept: all three possible algorithms run over the first message, then only the chosen one. Not if somebody needs the messages again later.
- **E** `golang-054`: all messages are kept, and a question goes on from the state of the question before

## Go straight to

- use: the digest is asked for once, at the end: **B** (`boringssl-018`). Gain over A 1.00-1.32x, C 1.01-1.53x, D 0.99-1.24x, E 1.00-1.50x.
  - If somebody needs the messages again later: **A**. Gain over C 1.00-1.28x, E 0.96-1.14x.
- use: the digest is asked for at several places: **B** (`boringssl-018`). Gain over A 1.62-31x, C 1.01-1.44x, D 0.99-1.27x, E 1.01-1.33x.
  - If somebody needs the messages again later: **E** (`golang-054`). Gain over A 1.49-28x, C 0.98-1.29x.
- use: bytes held in memory count (fewest bytes): **B** (`boringssl-018`). Gain over A 39-8777x, C 40-8779x, D 1.00x, E 40-8779x.
  - If somebody needs the messages again later: **A**. Gain over C 1.00-1.03x, E 1.00-1.03x.
- Anything else: **E** (`golang-054`), the best over all measured cases without special needs. Gain over A 0.88-28x. Slower than A in "handshake, with instructions, digest once at the end, per byte" (compiled for plain x86-64).

## Notes

- See the path `several-digests-of-one-message` if several blocks of output come from one message.
- End a copy of the state, not the state itself: it must go on with the next message.
