# Growing a shared buffer

Problem: Add thousands of objects to a shared buffer that must grow, while some older objects have been freed.

Search words: allocator, free list, slab

## Versions

- **A**: the new buffer is filled object by object, without the freed ones, and every offset is new. Not if something outside keeps the offsets of the objects and cannot be corrected at each growth.
- **B** `bevy-105`: the used part is copied as it is, so all offsets stay; the allocator hands out offsets of the largest possible size from the start
- **C** `bevy-105`: the same, and the ranges of freed objects are used again

## Go straight to

- size: any: **A**. Gain over B 1.43-1.64x, C 1.43-1.53x.
  - If something outside keeps the offsets of the objects and cannot be corrected at each growth: **C** (`bevy-105`). Gain over B 0.99-1.07x.

## Notes

- See the path `objects-in-shared-buffers` if the question is how large the shared buffers should be.
- A closes the gaps of the freed objects, so it copies less. In half of the measured cases four records for each object keep its offset, and A corrects all of them at each growth.
- Not exactly the same result: within the places of the objects in the buffer.
