# Ring beside words of another thread

Problem: The slots of a small ring lie in one block of memory with words that another thread may write.

Search words: false sharing, cache line, alignment, spsc

## Versions

- **A**: the slots begin and end right beside the other words
- **B** `rocksdb-162`: 128 unused bytes lie before the first and behind the last slot

## Go straight to

- threads: nobody writes beside the slots: **A**. Gain over B 0.99x.
- threads: a second thread writes beside the slots all the time: **B** (`rocksdb-162`). Gain over A 2.6-2.9x.
- Anything else: **B** (`rocksdb-162`), the best over all measured cases without special needs. Gain over A 1.01-2.9x.

## Notes

- See the path `slot-of-a-ring` if the question is how a position becomes a slot.
- See the path `small-messages-through-a-ring` if the slots themselves and what they hold are open.
- See the path `locks-side-by-side` if the entries of one array disturb each other.
- See the path `read-fields-beside-a-written-one` if a few single fields of a structure are read, not the slots of a ring.
- See the path `gap-between-the-two-ends-of-a-ring` if the positions of the ring disturb each other, not its slots.
- The ring had 16 slots of 8 bytes. In a long ring only the few slots at its ends share a line with the other words, so the gain is smaller.
- Both threads ran on cores that share their last cache.
