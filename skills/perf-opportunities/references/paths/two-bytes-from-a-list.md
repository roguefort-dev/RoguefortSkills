# Two bytes from a list

Problem: Count the places in a text where one of a few given pairs of bytes stands.

Search words: substring search, bigram, movemask, memchr

## Versions

- **A**: at each place the two bytes are compared with each pair of the list
- **B** `dolphin-072`: the bits in which the pairs differ are masked off, and one comparison is made at each place. Not if the list does not hold every combination of the bits in which its pairs differ.
- **C**: a table of 65,536 bits says for each pair whether it is in the list
- **D**: every pair of the list is compared at 16 places at once in lanes
- **E** `vectorscan-080` + `dolphin-072`: the bits in which the pairs differ are masked off, and one comparison is made at 16 places at once. Not if the list does not hold every combination of the bits in which its pairs differ.
- **F** `vectorscan-084`: four small tables, for the lower and the upper half of each of the two bytes, are read for 16 places at once by a shuffle; every group of pairs has a bit of its own. Not if the list needs more than eight groups, each made of all combinations of some lower and some upper halves of the two bytes (a list of up to eight pairs never does).

## Go straight to

- shape: the list holds every combination of the bits in which its pairs differ: **E** (`vectorscan-080` + `dolphin-072`). Gain over A 9.8-317x, B 6.6-28x, C 8.7-21x, D 2.2-17x, F 1.69-2.8x.
  - If the list does not hold every combination of the bits in which its pairs differ: **F** (`vectorscan-084`). Gain over A 5.0-141x, C 3.1-9.2x, D 1.13-7.6x.
    - If the list needs more than eight groups, each made of all combinations of some lower and some upper halves of the two bytes (a list of up to eight pairs never does): **D**. Gain over A 4.4-18x, C 1.03-7.7x.
- shape: any other list, such as th, he, in, er: **F** (`vectorscan-084`). Gain over A 10-23x, C 3.8-9.0x, D 1.52-2.3x.
  - If the list needs more than eight groups, each made of all combinations of some lower and some upper halves of the two bytes (a list of up to eight pairs never does): **D**. Gain over A 6.7-10x, C 2.5-4.0x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 4.4-18x.

## Notes

- E uses instructions that every x86-64 processor has; F needs SSSE3.
- With more groups than bits several groups must share a bit. Then F finds pairs that are not in the list: test each find again.
- Lists of 1 to 32 pairs were measured. The time of D grows with the list, that of E and F does not.
