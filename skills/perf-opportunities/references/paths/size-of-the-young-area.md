# Size of the young area

Problem: New objects go into an area whose living objects are copied out when it is full; choose its size for programs that behave differently.

Search words: nursery, hysteresis, oscillation, survival

## Versions

- **A**: a fixed size for every program
- **B** `netty-061`: the size is doubled if the last pause was shorter than half the limit, and halved if it was longer than the limit
- **C** `netty-061`: the same without a gap: doubled below the limit, halved above it
- **D** `netty-061`: as B, but doubled only after three short pauses in a row
- **E** `redis-026`: the size is computed from the last pause, so that the next one would take three quarters of the limit

## Go straight to

- use: pauses must stay below a limit (fewest of 100): **B** (`netty-061`). Gain over A 2047x, C 1024x, D 1.00x, E 63-88x.

## Notes

- Nothing was timed: a model counted this. Assumed: a pause of 0.1 ms and 1 ms more for each MB that lives, a limit of 2 ms, sizes from 256 KB to an eighth of a heap of 256 MB.
- When most objects die at once, B, C, D and E let the area grow and stop the program about a third as long in all as the fixed 4 MB of A.
- When many objects live on, C swings between two sizes and half of its pauses are too long. E changes the size after most pauses.
- When a program suddenly changes its behaviour, the next pause is too long in B, C, D and E alike, because the area had grown.
- A small fixed area keeps every pause short, but stops the program longest in all.
- Not exactly the same result: within the size of the area and the moments of the pauses.
