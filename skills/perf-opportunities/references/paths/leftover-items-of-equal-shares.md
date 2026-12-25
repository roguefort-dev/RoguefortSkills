# Leftover items of equal shares

Problem: Cut n items of about equal cost into shares for t threads, when n does not divide by t.

Search words: static schedule, remainder, chunk, ceil

## Versions

- **A**: equal shares; whoever comes last gets the whole rest as one more block
- **B** `eigen-122`: equal shares, then the rest one item at a time
- **C**: the first threads get one item more
- **D**: a shared counter, one item at a time
- **E** `faiss-094`: shares that shrink towards the end
- **F** `fftw-019`: the share is rounded up, and the last one ends at the end of the list

## Go straight to

- size: a few items for each thread: **B** (`eigen-122`). Gain over A 1.00-3.6x, C 0.96-1.16x, D 0.97-1.18x, E 0.97-1.20x, F 0.96-1.28x.
- size: about a hundred items for each thread: **A**. Gain over B 0.88-1.00x, C 0.88-1.00x, D 1.05-1.18x, E 0.89-1.00x, F 0.88-1.00x. Slower than B in "16 threads, 100 for each thread and t - 1 left, equal items: until the last is done" (compiled for plain x86-64), C in "16 threads, 100 for each thread and t - 1 left, equal items: until the last is done" (compiled for plain x86-64), E in "16 threads, 100 for each thread and t - 1 left, equal items: until the last is done" (compiled for plain x86-64), F in "16 threads, 100 for each thread and t - 1 left, equal items: until the last is done" (compiled for plain x86-64).
- size: fewer items than threads: **B** (`eigen-122`). Gain over A 2.6-13x, C 1.00x, D 1.00x, E 1.00x, F 1.00x.
- Anything else: **B** (`eigen-122`), the best over all measured cases without special needs. Gain over A 1.00-13x.

## Notes

- See the path `share-out-last-tasks` if large tasks can be cut again.
- See the path `tiles-that-do-not-divide-by-the-threads` if the items are tiles of a picture or matrix with borders of their own.
- See the path `blocks-whose-costly-ones-stand-together` if some items cost much more than others.
- Counted in a model with an assumed cost for an item and for taking a share, not timed with real threads.
- With F some threads can stay without work, for example 9 items for 8 threads make shares of 2. C never leaves a thread without work while another has two items more.
