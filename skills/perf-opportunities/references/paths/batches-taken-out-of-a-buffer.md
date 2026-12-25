# Batches taken out of a buffer

Problem: Gather items in a list and hand each full batch to a consumer that takes the items over.

Search words: allocator, flush

## Versions

- **A**: the whole list is given away, and an empty one is begun
- **B**: the whole list is given away, and the new one gets the known size at once
- **C** `rayon-041`: the items are moved out one after the other; the buffer stays, with the length 0
- **D** `flycast-139`: two lists change places: one is filled while the other is used up

## Go straight to

- size: any; use: time counts: **C** (`rayon-041`). Gain over A 1.09-15x, B 0.93-13x, D 0.99-2.0x.
- use: the memory that stays counts; shape: one batch was far larger than the rest (fewest KB held): **A**. Gain over C 65536x.

## Notes

- C and D keep the memory of the largest batch. Free it after a batch far above the usual size.
- With C the producer cannot add items while the consumer is at work. With D it can.
- Large new lists came from the heap of Windows. Another allocator can differ.
