# Room behind a growing array

Problem: Grow an array whose memory comes from an allocator that rounds sizes up.

Search words: realloc, malloc usable size, capacity, vector growth

## Versions

- **A**: the new capacity is twice the old one; the room that the allocator adds stays unused
- **B** `redis-094`: the capacity is the whole block that the allocator gives, divided by the size of an element

## Go straight to

- shape: elements do not fill the block (24 or 40 bytes in powers of two); use: unused bytes count (fewest bytes): **B** (`redis-094`). Gain over A 2.3-3.3x.
- shape: elements fill the block, or the block sizes are closer together; use: unused bytes count (fewest bytes): **A**. Gain over B 1.00x.

## Notes

- See the path `memory-lost-to-rounded-sizes` if you choose the block sizes of the allocator yourself.
- See the path `list-filled-by-appending` if the time of growing counts, or the elements must not move.
- The allocator must tell the real size of a block, or give it at the request; using bytes behind the size that was asked for is an error otherwise.
- Not exactly the same result: within the capacity: the elements are the same, but the array moves at other times.
