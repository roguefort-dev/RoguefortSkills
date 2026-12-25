# Text passed on as it arrives

Problem: Read a stream of messages and pass their text on in parts, as the reads bring it.

Search words: websocket, decoder, zero-copy, utf-8

## Versions

- **A**: the saved rest and each new read are joined in a new buffer
- **B**: every read is appended to the buffer of the connection, and the parts are taken from there
- **C** `uws-018`: text goes straight from the read buffer to the receiver; only a head that is cut off is saved
- **D** `uws-018`: the same, but the cut head is copied in front of the place where the next read begins. Not if there are no free bytes in front of the read buffer, as many as the longest head has.

## Go straight to

- size: any: **C** (`uws-018`). Gain over A 1.38-4.0x, B 1.14-3.4x, D 0.91-1.21x.

## Notes

- See the path `messages-cut-by-reads` if the receiver needs each message in one piece.
- The receiver must be able to work on parts and to take them back if the message turns out wrong at its end.
