# Messages that resemble earlier ones

Problem: Compress short messages on many connections, where a message often repeats parts of earlier ones.

Search words: deflate, dictionary, context takeover, websocket, lz4

## Versions

- **A**: a coder for each connection, with its table and its window, stays alive between messages. Takes more memory.
- **B**: each message is compressed alone
- **C** `fasthttp-055`: one shared coder; each connection keeps only the last 1 KB of its text, which is loaded as a dictionary
- **D** `fasthttp-055`: the same with the last 4 KB
- **E** `fasthttp-055`: the same with the last 16 KB
- **F** `rocksdb-065`: one fixed text, made from samples, is the dictionary for all connections

## Go straight to

- shape: messages much alike; use: the bytes sent count (lowest share): **D** (`fasthttp-055`). Gain over A 1.00x, B 1.54-1.96x, C 1.02-1.12x, E 1.00-1.01x, F 1.23-1.43x.
- shape: messages share only their field names; use: the bytes sent count (lowest share): **F** (`rocksdb-065`). Gain over A 0.99-1.03x, B 1.22-1.24x, C 1.00-1.02x, D 1.01-1.03x, E 1.00-1.03x.
- shape: any; use: the time counts: **B**. Gain over A 0.94-1.58x, C 2.2-4.0x, D 2.7-9.5x, E 2.6-29x, F 1.65-3.3x.

## Notes

- See the path `compressor-called-for-small-inputs` if the inputs have nothing to do with each other and the memory for each call takes the time.
- See the path `codec-state-of-connections` if each message must be readable alone, without earlier ones or a dictionary.
- Do not compress a secret together with text that someone else can choose: the length of the result betrays the secret.
- A kept text works only if messages arrive complete and in order.
- If messages have nothing in common, as with random or already compressed data, every version makes them a little longer: send them as they are.
- Not exactly the same result: within the bytes on the line: the receiver gets the same messages, but both sides must use the same way.
