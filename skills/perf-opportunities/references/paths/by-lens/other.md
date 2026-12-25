# Problems: other (13)

Format: `page | problem | search words`. The page is ../<page>.md. "(graphics card)" marks work that was timed on one.

- commands-with-a-common-run | Carry out a list of commands in which the same run often comes back: twelve loads that fill a matrix, and the end of it. | display list, superinstruction, peephole, fusion, macro
- counter-read-in-another-unit | A counter is read in every step in another unit than the one in which it is stored, and it changes rarely. | unit conversion, tick, clock
- divide-then-at-least-zero | A signed number is divided by a power of two, and a negative result becomes 0. | clamp, relu
- first-byte-of-scattered-records | A loop with vectors of 8 numbers needs the first byte of eight records that lie anywhere in memory. | gather, vpgatherdd, avx2, lanes
- frames-at-an-even-pace | A program on Windows shows a frame every 4.167 ms and sleeps in between; the time between frames must be right on average. | frame pacing, spin, vsync, high resolution
- inner-loop-that-stops-at-events | A loop works step by step; every now and then an event comes, which has to be handled before the next step. The steps are counted. | scheduler, countdown, interrupt, polling
- key-without-its-text | A generator makes a text and the key of that text, and most callers need only the key. | cache key, macro
- lock-and-state-around-each-item | A loop takes a lock and saves and restores a state for every single item. | hoist, loop-invariant, coarsen, mutex
- parents-of-children-in-any-order | Child rows lie in another table than their parents, in any order; give the parents of a list of child rows, each once and in order. | set bits, hash table, join
- power-to-the-quarter | Raise every 32-bit float of a list to the power 1/4. | sqrt, square root, powf, fast math
- slow-units-in-lock-step | Several units are moved on in every step of a loop, though most of them change only every so many steps. | divider, countdown, scheduler, emulation
- table-made-at-first-use | A table of a checksum is made at the first use, and each call tests whether it is ready. | crc, lazy initialization, acquire
- uploads-that-come-in-bursts | Large pictures arrive in bursts, must be uploaded, and make single frames far too long. | texture upload, budget, staging, frame time, spread

Pages in other lists that use a technique of this lens: 8. The lines of ../../index/other.md name them.
