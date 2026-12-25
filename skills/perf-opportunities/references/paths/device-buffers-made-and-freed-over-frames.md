# Device buffers made and freed over frames

Problem: Give a program the device buffers that it makes and frees in every frame.

Search words: transient, free list, upload, suballocation

## Versions

- **A**: an allocation of the system for each buffer
- **B** `melonds-141`: freed buffers are kept in lists by size, 4 steps for each doubling, and given back after 60 idle frames. Takes more memory.
- **C** `melonds-141` + `netty-061`: the same, given back after 20 idle frames. Takes more memory.
- **D** `melonds-141`: the same, given back as soon as the device has finished with them
- **E** `melonds-141` + `h2o-047` + `flycast-137`: sizes rounded up to a power of two, one list for each, never given back. Takes more memory.
- **F** `filament-015`: a kept buffer is used again only for exactly the same size, given back after 30 frames. Takes more memory.
- **G** `netty-048` + `melonds-141`: buffers of up to 64 KB are cut from blocks of 1 MB by size class; larger ones as in B. Takes more memory.
- **H** `ppsspp-138` + `melonds-141`: buffers for one frame are cut one after the other from large blocks for each frame; others as in B. Takes more memory.

## Go straight to

- use: calls to the system are dear (fewest us of the model): **G** (`netty-048` + `melonds-141`). Gain over A 46-112x, B 1.75-2.7x, C 1.92-3.1x, D 47-113x, E 1.53-2.6x, F 11-23x, H 1.50-2.3x. The price of the calls is assumed (5 us to make, 3 us to destroy, 0.25 us for each page) and not measured.
  - If memory is tight: **A**. Gain over D 1.01-1.02x.
- use: memory counts (fewest MB): **A**. Gain over B 1.28-1.78x, C 1.21-1.58x, D 1.07-1.11x, E 1.45-1.88x, F 1.68-2.9x, G 1.28-1.81x, H 1.27-1.70x.
- use: only the time of the bookkeeping counts: **B** (`melonds-141`). Gain over A 0.96-1.33x, C 0.95-1.03x, D 1.38-1.68x, E 0.92-1.21x, F 4.8-5.6x, G 1.21-1.45x, H 1.07-1.30x.
  - If memory is tight: **A**. Gain over D 1.07-1.47x.

## Notes

- Give memory out again only when the device has finished with it, some frames after it was freed.
- A buffer that is used again holds old data.
- E gives no memory back, and G and H keep their blocks of 1 MB: after a peak the memory stays in use.
