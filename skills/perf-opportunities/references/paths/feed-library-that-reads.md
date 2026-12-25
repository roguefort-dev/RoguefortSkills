# Feed library that reads

Problem: Hand received data to a library that reads through a stream object of its own.

Search words: adapter, callback, parser

## Versions

- **A**: each connection has a pipe in memory; the data is copied into it, and the library reads from there
- **B**: a new pipe is made for each read. Not if the library may leave data unread or keep the stream object after the call.
- **C** `curl-068`: one pipe for all connections of the loop. Not if the library may leave data unread or keep the stream object after the call.
- **D** `uws-023`: one stream object for all connections; it points at the received data, and the library copies from there. Not if the library may leave data unread or keep the stream object after the call.

## Go straight to

- size: any: **D** (`uws-023`). Gain over A 1.06-1.57x, B 1.18-1.83x, C 0.96-1.58x.
  - If the library may leave data unread or keep the stream object after the call: **A**.

## Notes

- If the library leaves data in B, C or D, it is lost or reaches the next connection: test for it, and store the rest with the connection.
- A keeps the largest buffer it ever needed for each connection.
