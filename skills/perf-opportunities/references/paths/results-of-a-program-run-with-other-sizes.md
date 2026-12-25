# Results of a program run with other sizes

Problem: A network of steps runs again and again; each result needs memory until its last reader is done, and its size can change from run to run.

Search words: tensor, memory pool, first fit, arena, inference

## Versions

- **A**: memory of the system for each result
- **B**: a list of freed chunks, the first that is large enough; all are kept for ever. Takes more memory.
- **C**: the same, but a chunk may be at most a third too large. Takes more memory.
- **D** `yyjson-059`: freed chunks sorted by size, the smallest that fits; if none does, the largest is replaced by one of the wished size. Takes more memory.
- **E** `filament-018`: the newest chunk of at most twice the size; after each run one goes if much lies idle. Takes more memory.
- **F** `melonds-141` + `dolphin-169`: a list for each class of size; a chunk goes after ten idle runs. Takes more memory.
- **G** `varnish-071`: places cut from blocks of 16 MB, the first free range that is large enough; neighbours are joined. Takes more memory.
- **H** `varnish-071`: the same, and the free ranges lie in lists by size. Takes more memory.
- **I** `netty-048`: places of fixed classes of size, cut from blocks of 16 MB. Takes more memory.

## Go straight to

- use: every run has the same sizes: **G** (`varnish-071`). Gain over A 27-49x, B 0.93-1.27x, C 1.16-1.62x, D 1.02-1.48x, E 1.05-1.68x, F 1.14-1.60x, H 0.92-1.37x, I 1.53-1.70x.
  - If memory is tight: **A**.
- use: the sizes change from run to run: **H** (`varnish-071`). Gain over A 18-29x, B 1.39-6.8x, C 1.51-5.2x, D 1.47-7.6x, E 1.16-4.6x, F 1.63-5.0x, G 0.87-1.46x, I 1.72-4.0x. Slower than G in "150 layers, any input size, a tensor" (compiled with AVX-512).
  - If memory is tight: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `device-buffers-made-and-freed-over-frames` if the buffers belong to a graphics device and must wait until it has finished.
- A large part of the gain comes from pages that are already in memory: the system hands out empty ones, and the first write to each costs time.
- G to I give nothing back to the system in this form. After a run with very large sizes, drop blocks that stayed empty for some runs.
