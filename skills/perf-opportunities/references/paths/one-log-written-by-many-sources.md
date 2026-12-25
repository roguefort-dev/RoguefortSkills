# One log written by many sources

Problem: Bring the items of 8 sources into one log.

Search words: fan-in, consumer

## Versions

- **A**: a thread for each source; each takes the lock of the log for every item. Needs several free threads.
- **B**: the sources send every item through a channel to one thread that writes the log. Needs several free threads.
- **C** `nats-109`: each source puts its items into a list of its own; one thread takes over the whole lists and writes the log. Needs several free threads.

## Go straight to

- size: small items: **C** (`nats-109`). Gain over A 11-12x, B 7.5-7.6x.

## Notes

- A slow item now holds up all sources behind it.
- Limit the lists, or a source that is faster than the log fills the memory.
- The one thread began to write when the sources had finished, so the two steps did not overlap.
- Not exactly the same result: within the order of the items of different sources; the items of one source stay in order.
