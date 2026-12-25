# Which of many rings hold items

Problem: A thread asks many rings in turn which of them hold items.

Search words: polling, ready set, bitmap, spsc queue, doorbell

## Versions

- **A**: the number of items is worked out from both positions, the mask and the capacity, and compared with 0
- **B** `croaring-026`: only the two positions are compared
- **C** `aeron-066`: the receiver keeps the last seen position of the senders and looks at the real one only if its own position has reached that
- **D** `haproxy-025` + `tokio-004`: one bit for each ring in shared words; a sender sets it after its item is visible, the receiver looks only at set bits. Not if the senders cannot be changed, or the set of rings is not known.

## Go straight to

- hits: about 2% of the rings hold items: **D** (`haproxy-025` + `tokio-004`). Gain over A 4.1-9.0x, B 3.1-6.9x, C 3.7-7.6x.
  - If the senders cannot be changed, or the set of rings is not known: **B** (`croaring-026`). Gain over A 1.20-1.50x, C 1.09-1.33x.
- hits: about half of the rings hold items: **D** (`haproxy-025` + `tokio-004`). Gain over A 1.69-8.2x, B 1.32-6.4x, C 3.2-7.5x.
  - If the senders cannot be changed, or the set of rings is not known: **B** (`croaring-026`). Gain over A 1.17-1.39x, C 1.16-2.4x.
- threads: another core adds items all the time: **D** (`haproxy-025` + `tokio-004`). Gain over A 10-41x, B 8.5-31x, C 11-41x.
  - If the senders cannot be changed, or the set of rings is not known: **B** (`croaring-026`). Gain over A 1.20-1.36x, C 1.30-1.41x.
- Anything else: **B** (`croaring-026`), the best over all measured cases without special needs. Gain over A 1.17-1.50x.

## Notes

- In D the receiver clears the bit, then looks at the ring once more, and sets the bit again if an item has come meanwhile. Without this look an item can lie there unseen.
- The cost of setting the bits is part of the times, but only one sender was at work. With many senders on many cores the shared words can become the busy place.
- C pays when the receiver takes many items for each look; as a mere test for "empty" it reads one more field.
