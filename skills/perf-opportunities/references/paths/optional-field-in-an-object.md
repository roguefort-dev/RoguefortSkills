# Optional field in an object

Problem: Objects lie in one block each, and some of them get a further field of 8 bytes later, such as a time to expire.

Search words: realloc, size class, relocation

## Versions

- **A**: the object is made again in a larger block when it gets the field
- **B**: every object has room for the field from the start
- **C** `redis-094`: the room is there from the start only if the rounding of the block leaves 8 bytes over, or the object has 128 bytes or more

## Go straight to

- use: setting the field in every object: **B**. Gain over A 13-18x, C 2.8-10x.
- use: memory for each object without the field (fewest bytes): **A**. Gain over B 1.03-1.08x, C 1.00-1.02x.

## Notes

- See the path `small-key-and-value-in-one-object` for what else can lie in the object.
- In B every object pays for the room, also those that never get the field.
- C needs an allocator whose rounding is known, or that tells the real size of a block.
