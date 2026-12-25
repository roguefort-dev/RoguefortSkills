# Pool after a peak

Problem: A pool keeps buffers that were given back, and must shrink again after a time of high need.

Search words: trim, high watermark, decay, release

## Versions

- **A**: every buffer that comes back is kept for good. Not if the memory of the highest need must be given back.
- **B**: no pool: every buffer is made and freed
- **C** `dragonfly-073`: the pool notes its lowest filling in a period, and frees one buffer at the end if some were never used. Not if the memory of the highest need must be given back.
- **D** `dragonfly-073`: the same, but all that were never used are freed at the end of the period
- **E** `haproxy-074`: a slowly falling estimate of the need, raised by each miss; a buffer above 125% of it is freed at once
- **F** `filament-018`: one buffer goes in each short period if there are more than 32, and every one that is 20 short periods old
- **G** `jemalloc-120`: what became free lately may stay, along a curve that falls with its age
- **H** `victoriametrics-039`: at the end of a period the content moves to a second place, and what was still there is freed; requests look in both
- **I**: the whole content is freed at the end of each period

## Go straight to

- use: speed counts; shape: the need stays about the same: **D** (`dragonfly-073`). Gain over A 0.97-1.21x, B 3.6-35x, C 0.97-1.69x, E 1.00-1.11x, F 1.11-1.13x, G 1.00-1.22x, H 0.98-1.03x, I 1.02-1.31x. All versions with a pool lie within the difference between two runs; only the version without a pool is clearly slower.
- use: speed counts; shape: the need has a peak or goes up and down; size: small buffers, about 4 KB:
  - Compiled for plain x86-64: **A**. Gain over B 2.4-3.4x, C 1.02-1.03x, D 1.14-1.20x, E 1.10-1.13x, F 1.16-1.31x, G 1.13-1.23x, H 1.11-1.36x, I 1.12-1.31x.
    - If the memory of the highest need must be given back: **E** (`haproxy-074`). Gain over B 2.1-3.1x, D 1.00-1.09x, F 1.02-1.20x, G 1.00-1.12x, H 0.98-1.24x, I 0.99-1.20x.
  - Compiled with AVX-512 allowed: **E** (`haproxy-074`). Gain over A 0.93-0.99x, B 1.95-2.6x, C 0.94-1.00x, D 1.03-1.12x, F 1.07x, G 1.06-1.08x, H 1.12-1.13x, I 1.09-1.17x.
- use: speed counts; shape: the need has a peak or goes up and down; size: large buffers, about 256 KB: **A**. Gain over B 5.6-60x, C 1.73-6.4x, D 1.31-5.8x, E 1.39-5.0x, F 1.29-5.5x, G 1.26-5.4x, H 1.39-5.7x, I 1.47-5.8x.
  - If the memory of the highest need must be given back: **G** (`jemalloc-120`). Gain over B 3.9-11x, D 0.99-1.08x, E 0.89-1.11x, F 1.01-1.11x, H 0.96-1.16x, I 1.02-1.20x. Slower than E in "waves, buffers of 256 KB" (compiled with AVX-512).
- use: the free buffers held after the peak count (fewest buffers): **I**. Gain over A 27-152x, C 25-134x, D 2.4-2.8x, E 3.5-11x, F 3.4-4.6x, G 2.9-3.9x, H 2.4-2.8x. Counted, no time was measured.
- Anything else: **E** (`haproxy-074`), the best over all measured cases without special needs. Gain over A 0.20-1.09x. Slower than A in "waves, buffers of 256 KB" (compiled for plain x86-64).

## Notes

- See the path `buffers-of-mixed-sizes` if the buffers differ much in size.
- See the path `slots-cleaned-before-the-next-use` if the memory of a slot must be empty again before its next use.
- See the path `surplus-blocks-after-a-phase` if a program works in phases and holds blocks of about 1 MB.
- A large buffer goes back to the operating system when it is freed, and every page of a new one is cleared at its first use.
- The periods must fit your load: the measured waves were longer than a period, so a pool that shrinks had to make many buffers again.
- The version without a pool holds nothing, so it is missing in the count of held buffers.
- Versions D and H free the same number of buffers at the same moments, so a difference between their times is chance. With large buffers and a changing need the versions that shrink differ by about as much as two runs do.
- Not exactly the same result: within how many free buffers are held; every request gets a buffer, but its old content differs.
