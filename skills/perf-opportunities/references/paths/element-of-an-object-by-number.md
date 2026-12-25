# Element of an object by number

Problem: Read elements of many objects; each access has the number of an object and an index in it.

Search words: indirection, pointer chasing

## Versions

- **A**: the object is loaded, its buffer pointer is read, and the index is multiplied by the size of an element
- **B**: one flat table with the address and the element size of each object
- **C** `jpegturbo-023`: the stored index is already multiplied by the element size
- **D** `jpegturbo-023` + `jolt-081`: the same, without the low bits that are always zero
- **E**: the elements of all objects stand in one array, and one number names an element. Needs a storage order of its own.

## Go straight to

- size: 100 objects: **E**. Gain over A 1.95-2.2x, B 1.55-1.78x, C 1.26-1.34x, D 1.26-1.35x.
  - If the storage order is given: **C** (`jpegturbo-023`). Gain over A 1.45-1.63x, B 1.23-1.34x, D 1.00-1.01x.
- size: 50,000 objects: **E**. Gain over A 3.6-4.2x, B 1.52-1.73x, C 1.26-1.39x, D 1.28-1.37x.
  - If the storage order is given: **C** (`jpegturbo-023`). Gain over A 2.9-3.0x, B 1.19-1.25x, D 0.99-1.01x.
- Anything else: **C** (`jpegturbo-023`), the best over all measured cases without special needs. Gain over A 1.45-3.0x.

## Notes

- In C and D the multiplied index must still fit into its bits, and the plain index comes back only by a division. In E one number must reach the end of the whole array.
- D needs elements whose size and start are multiples of the same power of two.
- Leaving out the low zero bits (D) brings no time over C; it only makes room for larger indices.
