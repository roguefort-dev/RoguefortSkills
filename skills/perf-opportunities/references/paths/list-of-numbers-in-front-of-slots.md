# List of numbers in front of slots

Problem: Two threads share a queue made of an array of slot numbers and an array of slots; the sender fills a slot and writes its number to the next place.

Search words: virtqueue, descriptor ring, avail ring, spsc, cache line

## Versions

- **A**: any free slot, the one freed last first; its number is stored
- **B**: the free slots in the order in which they came back; the number is stored each time. Not if some items stay in use while later ones are done, so that slots do not come back in turn.
- **C** `dpdk-036`: the same order, but the number is stored only if it differs from the one that stands there. Not if some items stay in use while later ones are done, so that slots do not come back in turn.
- **D** `dpdk-036`: place i always has slot i; the array of numbers is written once at the start. Not if some items stay in use while later ones are done, so that slots do not come back in turn.
- **E** `aeron-003`: no array of numbers: the items lie in the ring itself. Not if the other side reads the array of numbers and cannot be changed. Not if some items stay in use while later ones are done, so that slots do not come back in turn.

## Go straight to

- use: the position is moved after each item: **D** (`dpdk-036`). Gain over A 3.9-7.1x, B 4.2-8.1x, C 1.96-3.3x, E 1.08-1.33x.
  - If some items stay in use while later ones are done, so that slots do not come back in turn: **A**.
- use: the position is moved after about 32 items: **D** (`dpdk-036`). Gain over A 1.68-2.6x, B 1.61-2.8x, C 1.54-2.4x, E 0.93-1.06x.
  - If some items stay in use while later ones are done, so that slots do not come back in turn: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `small-messages-through-a-ring` if both sides can be changed and the question is how a message gets into the ring.
- B and C also run if the slots come back in another order: they take the next one in their list of free slots, but in C most numbers then differ and are stored.
- The numbers had 16 bits, enough for 65,536 slots.
- Not exactly the same result: within the slot in which an item lies; the reader gets the same items in the same order.
