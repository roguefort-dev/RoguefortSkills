# Pointer stores reported while marking

Problem: While a garbage collector marks, every store of a reference must tell it the new target.

Search words: write barrier, concurrent mark, garbage collection, snapshot

## Versions

- **A**: each store sets the mark bit of the target by an atomic operation and queues the target if it was not marked
- **B** `haproxy-108`: a plain read of the mark first; the atomic operation only if it is not set
- **C** `haproxy-108` + `aeron-082`: as B, and a store of the reference that is there already is left out
- **D** `brotli-028` + `haproxy-108`: the target goes into a buffer of 256 entries, which are marked when it is full
- **E** `brotli-028` + `jemalloc-105` + `haproxy-108`: the same buffer; before the marks are looked at they are all prefetched
- **F** `luajit-021`: the first store into a container puts it on a list; all of its fields are read at the end. Not if the fields of a container cannot be read again at the end of the marking.

## Go straight to

- size: thousands of objects; use: most stores go into a few containers: **F** (`luajit-021`). Gain over A 1.93-2.1x, B 1.65-1.66x, C 1.81-1.86x, D 1.87-1.91x, E 2.0x.
  - If the fields of a container cannot be read again at the end of the marking: **B** (`haproxy-108`). Gain over A 1.16-1.26x, C 1.09-1.12x, D 1.13-1.15x, E 1.22-1.23x.
- size: thousands of objects; use: stores go into any container: **B** (`haproxy-108`). Gain over A 1.22-1.32x, C 1.08-1.86x, D 1.08-1.18x, E 1.18-1.24x, F 1.81-2.2x.
- size: millions of objects: **B** (`haproxy-108`). Gain over A 1.61-2.0x, C 1.02-1.48x, D 0.94-1.21x, E 0.97-1.13x, F 6.3-9.5x.
- Anything else: **B** (`haproxy-108`), the best over all measured cases without special needs. Gain over A 1.16-2.0x.

## Notes

- See the path `stores-of-young-objects-into-old-ones` if the collector has to know which old objects refer to young ones.
- A read of the field before each store costs more than it saves, even if half of the stores write what is there already.
- F marks more objects as soon as stores go into many containers, since all fields of these are followed.
- The buffer must be emptied before the marking can end, one for each thread.
- C is right only if the reference that stands there already has been seen by the marking or will be; else an object in use can stay without a mark.
- Timed with one thread. The atomic operation of A costs more when several threads mark at the same time.
- Not exactly the same result: within the objects that stay marked although nothing refers to them any more; every object in use is marked.
