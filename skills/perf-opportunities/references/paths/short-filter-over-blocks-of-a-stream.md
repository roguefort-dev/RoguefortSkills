# Short filter over blocks of a stream

Problem: Run a filter (a weighted sum of neighbouring samples) over a stream that arrives in blocks; the first outputs of a block need samples of the block before.

Search words: history, delay line, resampler

## Versions

- **A**: the last samples of the old block and the new block are copied into a new buffer each time
- **B** `duckstation-066`: one buffer is kept, with room for the old samples in front; the block is copied behind them, its end moves to the front afterwards
- **C** `abseil-088`: a ring whose first samples are repeated behind its end, as large as a block or larger
- **D** `abseil-088`: the same with a small ring; a block goes through it in pieces of 256
- **E** `r8brain-023`: only the first outputs use a small buffer with old and new samples; the rest reads the block of the caller directly

## Go straight to

- shape: up to about 15 weights; size: blocks of up to about 500 samples: **B** (`duckstation-066`). Gain over A 1.08-2.4x, C 1.07-1.53x, D 1.07-1.39x, E 1.01-1.38x.
- shape: up to about 15 weights; size: blocks of thousands of samples or more: **E** (`r8brain-023`). Gain over A 0.98-1.27x, B 1.00-2.6x, C 1.08-1.87x, D 1.07-1.40x.
- shape: 63 weights or more; size: blocks of about 64 samples: **B** (`duckstation-066`). Gain over A 1.05-1.23x, C 1.06-1.15x, D 1.06-1.11x, E 0.99-1.15x.
- shape: 63 weights or more; size: blocks of about 500 samples or more: **A**. Gain over B 0.95-1.02x, C 1.02-1.22x, D 1.04-1.15x, E 1.01-1.12x.
- Anything else: **B** (`duckstation-066`), the best over all measured cases without special needs. Gain over A 0.39-2.4x. Slower than A in "7 weights, blocks of 65536, input from the memory" (compiled with AVX-512).

## Notes

- See the path `text-with-both-neighbours` if the whole text lies in memory and only its two ends are special.
- The buffer of B and the ring of C must be made for the largest block that can arrive: a larger one overwrites samples in C that are still needed.
- E reads the block of the caller while it writes: the output must not go to the same place. A to D copy the samples first.
- E keeps the last samples itself: the block of the caller may be gone when the next one comes. A block may also be shorter than the filter; then the old samples only move up.
- Not exactly the same result: within rounding: the border between vector code and rest lies elsewhere, so the products may be added in another order.
