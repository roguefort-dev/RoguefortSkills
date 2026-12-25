# Units called for small blocks

Problem: Call many small units of a sound engine one after the other for blocks of samples; each multiplies its input by a gain that is either one number or a signal.

Search words: dsp graph, specialization, audio, virtual call

## Versions

- **A**: for each sample the unit is asked again whether its gain is a signal
- **B**: the question stands inside the loop in the source, and the compiler asks it only once. Not if the compiler cannot know that writing the output leaves the unit unchanged (in C and C++ without restrict, for example).
- **C** `pffft-006`: as B, but a block of one sample has a path of its own without a loop. Not if the compiler cannot know that writing the output leaves the unit unchanged (in C and C++ without restrict, for example).
- **D** `duckdb-109`: the kind is read into a variable before the loop
- **E** `pffft-006` + `duckdb-109`: as D, with the path for a block of one sample
- **F** `duckdb-109`: the kind is asked once, and there is one loop for each kind
- **G** `pffft-006` + `duckdb-109`: as F, with the path for a block of one sample
- **H** `duckstation-341` + `duckdb-109`: when the unit is made it gets a pointer to the function for its kind and for "one sample or more". Not if the kind of the gain or the size of the blocks can change after the unit was made.

## Go straight to

- size: blocks of one sample: **H** (`duckstation-341` + `duckdb-109`). Gain over A 1.43-1.71x, B 1.45-1.64x, C 1.09-1.32x, D 1.51-1.67x, E 1.12-1.25x, F 1.52-1.73x, G 1.18-1.31x.
  - If the kind of the gain or the size of the blocks can change after the unit was made: **E** (`pffft-006` + `duckdb-109`). Gain over A 1.28-1.36x, B 1.30-1.31x, C 0.97-1.05x, D 1.34-1.35x, F 1.36-1.38x, G 1.05-1.06x.
- size: blocks of 4 to 1,024 samples: **D** (`duckdb-109`). Gain over A 1.06-3.9x, B 0.93-1.17x, C 0.92-1.15x, E 0.94-1.04x, F 0.99-1.04x, G 1.00-1.21x, H 1.00-1.72x.
- Anything else: **D** (`duckdb-109`), the best over all measured cases without special needs. Gain over A 0.95-3.9x.

## Notes

- See the path `inner-loop-with-modes` if there are several modes and long runs of the same ones.
- For one unit in three the gain is a signal, and the units come in random order. H was the slowest of B to H at blocks of 4 and 16.
- The path for one sample takes for granted that such a block has no silent start or end.
- Moving the error call out of line (`redis-115`) gave no gain that both runs show.
