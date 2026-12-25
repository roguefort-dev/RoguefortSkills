# Objects of a list each once

Problem: From a list of pointers with repeats, make the list of the different objects, in the order in which they first appear.

Search words: visited set, mark

## Versions

- **A**: each pointer is compared with all that were found before
- **B**: a link in the object is empty outside of the list; found objects are chained through it, and a second pass takes the chain apart. Not if the objects have no free field, or several threads do this at the same time.
- **C**: a mark in the object; a second pass over the result clears the marks. Not if the objects have no free field, or several threads do this at the same time.
- **D** `meshopt-013` + `sqlite-052`: the object holds the number of the last round that saw it, so nothing is cleared. Not if the objects have no free field, or several threads do this at the same time.
- **E** `faiss-021`: a hash set of the addresses, with open places in one array
- **F**: one bit for each object number in a table beside the objects; the bits that were set are cleared at the end. Not if the objects have no small numbers.

## Go straight to

- size: about eight pointers: **D** (`meshopt-013` + `sqlite-052`). Gain over A 1.17-1.59x, B 1.16-1.21x, C 1.16-1.19x, E 1.60-1.75x, F 1.25-1.39x.
  - If the objects have no free field, or several threads do this at the same time: **A**. Gain over E 1.01-1.50x, F 0.79-1.18x. Slower than F in "8 pointers, each about four times" (compiled with AVX-512).
- size: some dozens to a few thousand pointers: **D** (`meshopt-013` + `sqlite-052`). Gain over A 2.5-133x, B 1.19-1.74x, C 1.11-1.46x, E 1.10-1.64x, F 1.34-1.70x.
  - If the objects have no free field, or several threads do this at the same time: **E** (`faiss-021`). Gain over A 1.82-120x, F 0.93-1.39x.
- size: a hundred thousand pointers; hits: three in four pointers or more are new: **E** (`faiss-021`). Gain over B 3.5-3.7x, C 1.64-1.74x, D 1.47-1.57x, F 1.72-2.4x.
- size: a hundred thousand pointers; hits: each object stands in the list several times: **D** (`meshopt-013` + `sqlite-052`). Gain over B 2.2-2.3x, C 1.15-1.17x, E 1.27-1.65x, F 1.32-1.57x.
  - If the objects have no free field, or several threads do this at the same time: **E** (`faiss-021`). Gain over F 0.95-1.04x.
- Anything else: **E** (`faiss-021`), the best over all measured cases without special needs. Gain over A 0.67-120x. Slower than A in "8 pointers, nearly all different" (compiled for plain x86-64).

## Notes

- See the path `cache-that-fills-up` if entries of a cache must be marked as absent, and not objects as seen.
- See the path `everything-reached-from-a-few-nodes` if the objects lead to further objects that also belong to the result.
- When the number of the round in D wraps around, clear the field of all objects once. Zero means "never seen".
- E touches no object. That is why it wins when the objects do not fit into the cache.
