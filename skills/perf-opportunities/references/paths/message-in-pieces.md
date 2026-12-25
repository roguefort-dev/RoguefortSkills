# Message in pieces

Problem: Send a message that lies in memory in several pieces.

Search words: writev, scatter-gather, sendmsg, iovec, coalesce

## Versions

- **A**: a write call for each piece
- **B**: all pieces are copied into one buffer, then one call
- **C** `tokio-045`: pieces are collected in a buffer of 4 KB, larger ones are written directly
- **D** `redis-156`: one call gets a list of the pieces, up to 1,024 of them

## Go straight to

- size: pieces of some dozen to a hundred bytes: **D** (`redis-156`). Gain over A 1.99-237x, B 1.01-1.30x, C 1.01-3.2x.
- size: pieces of about 16 KB: **D** (`redis-156`). Gain over A 1.09-1.18x, B 1.45-1.49x, C 1.09-1.18x.
- Anything else: **D** (`redis-156`), the best over all measured cases without special needs. Gain over A 1.09-237x.

## Notes

- See the path `bytes-passed-between-two-ends` if the data comes from a file or another connection.
- See the path `send-a-reply-of-many-pieces` if the pieces go to a socket, and timed figures are wanted.
- See the path `digest-over-scattered-pieces` if a digest or a check sum is made over the pieces.
- This is a counted model with assumed costs for a call and a copied KB.
- The call may take only a part of the list: go on inside the piece where it stopped.
