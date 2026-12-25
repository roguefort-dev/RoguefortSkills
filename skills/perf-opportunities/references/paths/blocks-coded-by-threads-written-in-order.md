# Blocks coded by threads written in order

Problem: Cut the input into blocks, let threads code them, and write the results in the order of the input.

Search words: reorder, ordered output, thread pool

## Versions

- **A**: every worker owns fixed slots, one for each; the writer waits for the next block in order
- **B** `pcsx2-051`: fixed slots, two for each worker
- **C** `ffmpeg-210`: one queue that any free worker takes from, one slot for each worker
- **D** `ffmpeg-210` + `pcsx2-051`: the shared queue with two slots for each worker
- **E** `ffmpeg-210` + `pcsx2-051`: the shared queue with four slots for each worker
- **F** `ffmpeg-210` + `pcsx2-051` + `filament-060`: the shared queue, two slots each and two more; the writer codes a block while it waits
- **G** `ffmpeg-210` + `pcsx2-051` + `questdb-087`: the same, but the writer helps only if no block is being coded
- **H** `ffmpeg-210` + `pcsx2-051` + `filament-060` + `onetbb-064`: whoever finishes the next block in order writes it and all finished ones behind it
- **I** `highway-100`: each thread has a range of blocks and takes from others when it is done; all results are kept to the end. Not if the blocks are not all known in advance or their results do not fit into memory.
- **J** `ffmpeg-210` + `pcsx2-051`: the shared queue with two slots each and two more, the writer only waits and writes
- **K** `ffmpeg-210` + `pcsx2-051` + `flac-044`: the same, and threads that find no work again and again are put to sleep
- **L** `ffmpeg-210` + `pcsx2-051` + `filament-060` + `flac-044`: the writer helps, and surplus threads are put to sleep
- **M**: one thread does everything

## Go straight to

- shape: uneven blocks (a few take many times as long): **I** (`highway-100`). Gain over A 2.2-2.5x, B 1.80-1.86x, C 2.2-2.4x, D 1.43-1.61x, E 1.11-1.30x, F 1.30-1.67x, G 1.37-1.61x, H 1.27-1.59x, J 1.30-1.63x, K 1.43-1.62x, L 1.31-1.68x, M 3.5-6.5x.
  - If the blocks are not all known in advance or their results do not fit into memory: **E** (`ffmpeg-210` + `pcsx2-051`). Gain over A 1.73-2.3x, B 1.39-1.63x, C 1.65-2.1x, D 1.10-1.45x, F 1.01-1.51x, G 1.05-1.46x, H 0.98-1.44x, J 1.00-1.47x, K 1.10-1.46x, L 1.01-1.52x, M 2.7-5.9x.
- shape: even blocks of about 10 us or more: **H** (`ffmpeg-210` + `pcsx2-051` + `filament-060` + `onetbb-064`). Gain over A 1.10-3.0x, B 1.08-1.41x, C 1.07-2.5x, D 1.05-1.85x, E 1.01-1.82x, F 0.99-1.85x, G 1.01-1.89x, I 0.96-1.49x, J 1.00-1.91x, K 0.99-1.34x, L 0.99-1.28x, M 1.67-7.6x.
- shape: very short blocks (a few us): **H** (`ffmpeg-210` + `pcsx2-051` + `filament-060` + `onetbb-064`). Gain over A 1.53-2.6x, B 1.34-1.57x, C 1.44-1.53x, D 1.40-1.51x, E 1.37-1.51x, F 1.40-1.51x, G 1.38-1.52x, I 0.66-1.41x, J 1.39-1.50x, K 0.90-1.37x, L 0.90-1.39x, M 2.1-3.4x. Slower than I in "7 workers and the writer, very short blocks of 3 us: ns per block" (compiled with AVX-512), L in "7 workers and the writer, very short blocks of 3 us: ns per block" (compiled with AVX-512).
- Anything else: **H** (`ffmpeg-210` + `pcsx2-051` + `filament-060` + `onetbb-064`), the best over all measured cases without special needs. Gain over A 1.10-3.0x.

## Notes

- See the path `owner-of-a-query-takes-tasks-back` if many queries share the workers and each thread needs only its own results.
- See the path `parts-written-as-they-finish` if the parts may stand in the file in any order.
- See the path `restore-block-order` if the results go into one array in memory.
