# Payloads of many sizes through a queue

Problem: One thread has messages of 64 to 1,472 bytes in buffers of its own and hands them to another thread through a queue.

Search words: zero-copy, by reference, inline data, spsc, threshold

## Versions

- **A**: the queue holds the address of the buffer; the sender takes the buffer back when the reader has passed it
- **B** `netty-141`: messages of up to 128 bytes are copied into a place that belongs to the entry, larger ones go by address. Takes more memory.
- **C** `netty-141`: the same with a limit of 256 bytes. Takes more memory.
- **D** `aeron-003`: every message is copied into the place of its entry. Takes more memory.

## Go straight to

- size: messages of up to 256 bytes, or most of them that small: **A**. Gain over B 1.02-1.44x, C 1.08-1.78x, D 1.06-1.64x.
- size: messages of about 1,500 bytes; use: a queue of about 256 entries: **A**. Gain over B 1.00-1.01x, C 1.00-1.01x, D 0.94-0.95x.
- size: messages of about 1,500 bytes; use: a queue of about 1,000 entries: **D** (`aeron-003`). Gain over A 1.48-1.70x, B 1.50-1.69x, C 1.49-1.69x.
  - If memory is tight: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `small-messages-through-a-ring` if the sender can write a message into the ring itself, or allocates each one.
- See the path `data-that-travels-with-commands` if the other side is a device.
- The message was already written into a buffer, so a copy is work on top. If the sender can write it straight into the ring, that is another case.
- If the sender needs its buffer back at once, take D: with A the buffer must stay unchanged until the reader has passed it.
- Both threads ran on cores that share their last cache, and the reader read every byte once.
