# Hash of a nested value

Problem: Work out the hash of a value that is made of nested parts, some of which refer back to a value that contains them.

## Versions

- **A**: the walk writes all parts into a new buffer, which is hashed at the end; a hash set knows the open values
- **B**: the same, but the open values stand in a short list that is searched from its end
- **C** `netty-058`: each part goes into a running hash during the walk; the list of open values is made for each call
- **D** `netty-058`: the same, and the list is kept between the calls
- **E** `netty-058`: the same walk with a mark for each value, found by its number, in place of the list
- **F** `victoriametrics-058`: the walk fills a buffer that is kept between the calls; it is hashed in blocks of 32 bytes. Not if the hash must stay the one that the walk over all parts gives.
- **G** `kafka-087`: each value keeps its hash, made from those of its parts; a question reads one number. Not if a part can be changed without the values around it being told. Not if the hash must stay the one that the walk over all parts gives.

## Go straight to

- shape: a tree of up to about 1,000 parts: **G** (`kafka-087`). Gain over A 360-26565x, B 159-14074x, C 84-12190x, D 24-11473x, E 22-6582x, F 30-12863x.
  - If a part can be changed without the values around it being told: **E** (`netty-058`). Gain over A 4.0-17x, B 2.1-7.6x, C 1.82-4.1x, D 1.11-2.2x, F 1.41-2.8x.
- shape: a chain, nested hundreds of levels deep: **G** (`kafka-087`). Gain over A 19608-20165x, B 27464-28206x, C 26967-27323x, D 26565-27042x, E 1729-1750x, F 26565-27158x.
  - If a part can be changed without the values around it being told: **E** (`netty-058`). Gain over A 11-12x, B 16x, C 16x, D 15x, F 15-16x.
- use: a part changes before each question: **G** (`kafka-087`). Gain over C 6.0-72x, D 1.74-67x, E 1.55-37x.
  - If a part can be changed without the values around it being told: **E** (`netty-058`). Gain over C 1.93-16x, D 1.10-16x.
- Anything else: **E** (`netty-058`), the best over all measured cases without special needs.

## Notes

- In G a change makes the hashes on the way to the root anew, so each value has to know the one that holds it.
- All versions but G can use up the stack of calls if the values are nested very deeply.
- E writes its marks during the walk, so two threads must not use the same marks at once.
- A reference back adds nothing to the hash in A to F, and only its kind in G. Values with an equal hash still have to be compared.
- In B, C, D and F the list of open values is searched to its end for each new value, so the time grows with the square of the depth. From a few hundred levels on, the hash set of A is faster than these. E has no such cost.
- Not exactly the same result: within the number itself: F and G give another one than A to E.
