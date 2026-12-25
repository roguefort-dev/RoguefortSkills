# Hits counted by a consumer

Problem: Count hits through a general interface: a walk over many sorted lists finds them in windows of bits and hands them to a consumer.

Search words: intersection, query, disjunction, collector

## Versions

- **A** `tantivy-006`: one window after the other; the consumer is called for each hit
- **B** `tantivy-006` + `nats-024`: the consumer takes a whole window and counts its bits
- **C** `tantivy-006`: a heap leads to the next window with an id; the consumer is called for each hit
- **D** `tantivy-006` + `nats-024`: a heap leads to the next window, and the consumer counts the bits of a whole window

## Go straight to

- size: any: **B** (`tantivy-006` + `nats-024`). Gain over A 1.70-4.8x, C 2.8-6.3x, D 0.95-2.1x.

## Notes

- See the path `ids-counted-in-any-list` if the count does not have to go through a consumer.
- See the path `ids-in-any-of-many-lists` if every id itself is wanted.
- A consumer that needs the ids themselves gets them by a default form of the new call, which goes through the bits.
- The end of the last window overflows for ids close to the largest 32-bit number.
