# Cost of many equal decisions

Problem: Add up what a number written as a run of ones and a zero costs under a chance that adapts after each bit.

Search words: rate-distortion, cabac, unary, entropy

## Versions

- **A**: the state of the chance and the likely bit are two fields; a loop looks up cost and next state for each bit
- **B** `x264-034`: state and likely bit are one number, with one table for the cost and one for the next state; still bit by bit
- **C** `x264-033`: two tables give the total cost and the last state for a whole run

## Go straight to

- size: any: **C** (`x264-033`). Gain over A 2.8-18x, B 1.93-14x.

## Notes

- The tables of C take 6 KB for 128 states and runs of up to 14 ones; longer numbers continue in another way.
- The chances must follow a fixed table of states.
