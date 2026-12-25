# Hash of a nested value

Problem: Work out the hash of a value that is made of nested parts, some of which refer back to a value that contains them.

Search words: hash function, recursion, cycle, structural

## Versions

- **A**: the walk writes all parts into a new buffer, which is hashed at the end; a hash set knows the open values
- **B**: the same, but the open values stand in a short list that is searched from its end
- **C** `netty-058`: each part goes into a running hash during the walk; the list of open values is made for each call
- **D** `netty-058`: the same, and the list is kept between the calls
- **E** `netty-058`: the same walk with a mark for each value, found by its number, in place of the list
- **F** `victoriametrics-058`: the walk fills a buffer that is kept between the calls; it is hashed in blocks of 32 bytes. Not if the hash must stay the one that the walk over all parts gives.
- **G** `kafka-087`: each value keeps its hash, made from those of its parts; a question reads one number. Not if a part can be changed without the values around it being told. Not if the hash must stay the one that the walk over all parts gives.

## Go straight to

- shape: a tree of up to about 1,000 parts: **G** (`kafka-087`). Gain over A 280-16344x, B 154-14223x, C 82-12242x, D 23-11667x, E 21-6717x, F 29-13256x.
  - If a part can be changed without the values around it being told: **E** (`netty-058`). Gain over A 2.4-13x, B 2.1-7.3x, C 1.82-3.9x, D 0.35-1.82x, F 0.48-2.3x. Slower than D in "about 5 parts" (compiled for plain x86-64), F in "about 5 parts" (compiled for plain x86-64).
- shape: a chain, nested hundreds of levels deep: **G** (`kafka-087`). Gain over A 9866-10289x, B 27168-27315x, C 26305-26736x, D 25904-26338x, E 1684-1698x, F 26118-26212x.
  - If a part can be changed without the values around it being told: **E** (`netty-058`). Gain over A 5.9-6.1x, B 16x, C 16x, D 15-16x, F 15-16x.
- use: a part changes before each question: **G** (`kafka-087`). Gain over C 6.0-69x, D 1.76-67x, E 1.59-37x.
  - If a part can be changed without the values around it being told: **E** (`netty-058`). Gain over C 1.89-16x, D 1.11-16x.
- Anything else: **E** (`netty-058`), the best over all measured cases without special needs. Gain over A 2.4-13x.

## Notes

- See the path `results-remembered-for-several-arguments` if the hash is only used to find the result of a call again.
- See the path `loops-in-nested-references` if the walk only has to notice a loop, or does other work than hashing.
- In G a change makes the hashes on the way to the root anew, so each value has to know the one that holds it.
- All versions but G can use up the stack of calls if the values are nested very deeply.
- E writes its marks during the walk, so two threads must not use the same marks at once.
- A reference back adds nothing to the hash in A to F, and only its kind in G. Values with an equal hash still have to be compared.
- In B, C, D and F the list of open values is searched to its end for each new value, so the time grows with the square of the depth: with 500 levels they take 2.6-2.8x as long as the hash set of A. E has no such cost.
- Not exactly the same result: within the number itself: F and G give another one than A to E.
