# Batches through an output buffer

Problem: Batches of any size go to a sender whose calls have a fixed cost; small ones are gathered in a buffer of 32 items.

Search words: coalesce, bufwriter, tx buffer, flush

## Versions

- **A**: each item is put into the buffer, with a test whether it is full
- **B** `tokio-045`: a batch of 32 or more is sent directly, after what waits in the buffer; smaller ones are copied whole into the buffer, which has room for nearly twice as many and is sent when it holds 32 or more
- **C**: every batch is copied into the buffer in blocks, up to its end; it is sent when full
- **D** `dolphin-315`: a buffer that was begun is filled first; then all whole groups of 32 are sent directly, and only the rest is copied

## Go straight to

- size: batches of about 8 items; use: a call costs little: **B** (`tokio-045`). Gain over A 1.07-1.13x, C 1.10-1.15x, D 1.06-1.11x.
- size: batches of 32 items or more, or of any size; use: a call costs little: **B** (`tokio-045`). Gain over A 1.34-4.7x, C 1.44-2.4x, D 1.00-1.32x.
- size: full batches and single items in turns; use: a call costs little: **B** (`tokio-045`). Gain over A 1.32-1.59x, C 1.59-1.60x, D 1.50-1.53x.
- use: a call costs far more than the copies (system call, message to a device) (fewest for 1,000 items): **D** (`dolphin-315`). Gain over A 1.00-8.0x, B 0.80-1.95x, C 1.00-8.0x. Slower than B in "batches of 1 to 64: calls of the sender" (compiled for plain x86-64). Counted, not timed.
- Anything else: **B** (`tokio-045`), the best over all measured cases without special needs. Gain over A 1.07-4.7x.

## Notes

- See the path `bytes-gathered-into-blocks` if the receiver is a function that takes whole blocks only, such as a hash.
- See the path `send-a-reply-of-many-pieces` if the pieces go to a socket, which can take a list of them.
- See the path `bytes-passed-between-two-ends` if the data comes from a file or connection.
- The sender of this test costs one locked addition. With a real device or system call look at the case that counts the calls.
- B sends what waits in the buffer in a call of its own before each full batch: with single items between full batches that is nearly twice as many calls.
- Send the rest of the buffer when nothing more comes, or the last items stay unseen.
- Not exactly the same result: within the size of the calls: the same items are sent in the same order.
