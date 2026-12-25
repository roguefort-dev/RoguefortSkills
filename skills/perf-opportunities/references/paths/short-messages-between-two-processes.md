# Short messages between two processes

Problem: Send messages of 64 bytes from one side to another one on the same machine.

Search words: shared memory, ipc, pipe, unix socket, ring buffer

## Versions

- **A**: a pipe: each message is answered before the next one
- **B**: a pipe: messages in one direction, with a call for each write and each read
- **C** `aeron-114`: a ring in a file that both sides have mapped; the reader looks again and again whether something came. Not if the reader may not keep a processor core busy.

## Go straight to

- use: each message is answered before the next one: **C** (`aeron-114`). Gain over A 139-141x.
  - If the reader may not keep a processor core busy: **A**.
- use: messages go one way: **C** (`aeron-114`). Gain over B 95-108x.
  - If the reader may not keep a processor core busy: **B**.

## Notes

- See the path `small-messages-through-a-ring` if both sides are threads.
- Here both sides were threads of one process on two cores of one die; two processes that map the same file were not timed.
- A side that crashes can leave half a message in the ring: write the length last.
