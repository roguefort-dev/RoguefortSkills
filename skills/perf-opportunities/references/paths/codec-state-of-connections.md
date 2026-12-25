# Codec state of connections

Problem: Compress messages of many connections, where each message stands alone.

Search words: permessage-deflate, compression context, websocket, deflate

## Versions

- **A**: each connection has a compressor of its own; its table is cleared before each message
- **B**: the same, cleared in steps of 32 bytes
- **C** `zstd-056`: a compressor for each connection; instead of clearing, the number from which entries count moves on
- **D** `uws-021`: one compressor for all connections of a thread, table cleared
- **E** `uws-021` + `zstd-056`: one for all connections of a thread, and the number moves on

## Go straight to

- size: messages of about 100 bytes: **E** (`uws-021` + `zstd-056`). Gain over A 3.3-15x, B 7.8-17x, C 0.96-7.0x, D 3.1-3.7x.
- size: messages of about 1,000 bytes: **E** (`uws-021` + `zstd-056`). Gain over A 1.04-1.88x, B 1.49-1.94x, C 0.99-3.1x, D 1.13-1.21x.
- size: messages of about 10,000 bytes: **A**. Gain over B 0.99-1.03x, C 0.97-1.16x, D 0.93-1.00x, E 0.94-1.01x.
- Anything else: **E** (`uws-021` + `zstd-056`), the best over all measured cases without special needs. Gain over A 0.99-15x.

## Notes

- See the path `table-cleared-for-every-input` if inputs of very different sizes use one table.
- See the path `messages-that-resemble-earlier-ones` if the reader can keep a dictionary too, so that a message need not stand alone.
- Both sides must have agreed that no message refers to an earlier one.
- The number must move on by at least the length of the last message.
- When the number comes near its largest value, clear the table once and begin at 0.
- One compressor for a thread must finish a message before the next connection uses it.
