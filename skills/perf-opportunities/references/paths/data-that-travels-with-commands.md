# Data that travels with commands

Problem: Send pieces of data of many sizes to a device together with commands.

Search words: upload, staging, doorbell

## Versions

- **A**: the data is always written into the stream of commands, in parts if it is long; a full stream is sent
- **B** `netty-141`: pieces of 64 KB or more get a buffer of their own, and the buffers are used again
- **C** `netty-141`: pieces of 64 KB or more get a new buffer of their own
- **D** `netty-141`: pieces of 16 KB or more get a new buffer of their own
- **E** `netty-141`: pieces of 4 KB or more get a new buffer of their own
- **F** `netty-141` + `flycast-123`: pieces of 1 KB or more get a new buffer of their own, the small ones go into the stream
- **G**: every piece gets a new buffer of its own

## Go straight to

- size: any; use: the time that the processor copies counts: **A**. Gain over B 0.96-1.14x, C 0.94-8.2x, D 0.95-8.4x, E 0.96-8.4x, F 0.99-9.3x, G 1.47-11x.
- size: any; use: the cost of sending and of transfers counts: **D** (`netty-141`). Gain over A 1.00-37x, B 1.00-1.63x, C 1.00-1.63x, E 1.00-1.02x, F 1.00-6.2x, G 1.00-418x.
- Anything else: **B** (`netty-141`), the best over all measured cases without special needs. Gain over A 0.88-37x. Slower than A in "pieces of 1048576 bytes" (compiled for plain x86-64).

## Notes

- The cost of sending comes from a counted model with assumed costs for each sending and each transfer; the copies were measured. In a program both add up.
- New large buffers are slow mainly because the system must hand out fresh memory: use them again, as B does, but only after the device has read them.
