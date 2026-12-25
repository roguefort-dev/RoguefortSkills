# Candidates until one is accepted

Problem: Make the candidates of a state, score them, and try them from the best down until one is accepted.

Search words: lazy sort, quickselect, partial sort

## Versions

- **A**: all candidates are made and scored, the library sorts them, then they are tried
- **B** `dav1d-004`: the same with an insertion sort
- **C** `curl-014` + `dav1d-004`: the candidate remembered from an earlier visit is tried before anything is made; then all are made, scored and sorted by insertion
- **D** `curl-014` + `sqlite-008`: remembered one first; then all are made, and the best of the rest is searched before each trial
- **E** `curl-014` + `embree-012`: remembered one first; then all are made, only those above a limit are put in order while the list is read once
- **F** `curl-014` + `embree-012`: the same, but those above the limit are moved to the front first and then sorted
- **G** `stockfish-028` + `dav1d-004`: stages: the remembered one, then the promising kind is made, sorted and tried, then the rest
- **H** `stockfish-028` + `sqlite-008`: the same stages; the best of a stage is searched before each trial
- **I** `stockfish-028` + `sqlite-008` + `embree-012`: the same stages; the best of the first one is searched before each trial, in the last one only those above a limit are sorted

## Go straight to

- hits: the remembered candidate is accepted: **E** (`curl-014` + `embree-012`). Gain over A 23-107x, B 25-155x, C 1.00-1.17x, D 1.00-1.08x, F 1.00-1.16x, G 0.97-1.16x, H 1.00-1.09x, I 1.00-1.03x.
- hits: one of the best three is accepted: **H** (`stockfish-028` + `sqlite-008`). Gain over A 1.79-4.6x, B 2.5-7.1x, C 2.4-7.1x, D 1.26-2.0x, E 2.0-5.0x, F 2.0-5.0x, G 1.20-1.86x, I 1.14-1.57x.
- hits: any one is accepted, or none: **A**. Gain over B 1.01-1.45x, C 1.02-1.47x, D 1.14-2.7x, E 0.91-1.12x, F 0.91-1.08x, G 0.95-1.28x, H 1.13-2.8x, I 0.93-1.12x.
- hits: a mixture of all these:
  - Compiled for plain x86-64: **I** (`stockfish-028` + `sqlite-008` + `embree-012`). Gain over A 1.89-2.2x, B 2.0-3.2x, C 1.21-1.88x, D 1.18-1.94x, E 1.08-1.41x, F 1.08-1.41x, G 1.08-1.14x, H 1.22-2.0x.
  - Compiled with AVX-512 allowed: **G** (`stockfish-028` + `dav1d-004`). Gain over A 1.83-1.94x, B 2.0-2.9x, C 1.12-1.52x, D 1.19-1.88x, E 1.05-1.27x, F 1.08-1.23x, H 1.16-1.76x, I 0.89-0.99x. Slower than I in "mixture, a trial of 4 ns" (compiled with AVX-512).
- Anything else: **G** (`stockfish-028` + `dav1d-004`), the best over all measured cases without special needs. Gain over A 0.78-100x. Slower than A in "none accepted, a trial of 4 ns" (compiled for plain x86-64).

## Notes

- See the path `choice-among-pins-of-a-package` if the first entry that meets two conditions is wanted.
- The stages need a kind of candidate that always scores higher than the rest and can be made alone. If that is not so, the order of the trials changes.
- Leaving the poor ones without order saves sorting but may need more trials: right only if a trial is cheap or a poor one is hardly ever accepted.
- Lists here had 2 to 80 candidates.
- Before the remembered one is tried, make sure that it is a candidate of this state at all; and leave it out when its turn comes again.
- Not exactly the same result: within which one is accepted if several could be: from C on a remembered one is tried first, E, F and I try those with a poor score in no order, and candidates with the same score come in another order in each version.
