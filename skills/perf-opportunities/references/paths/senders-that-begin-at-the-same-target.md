# Senders that begin at the same target

Problem: Several senders deal out their batches in turn to a number of targets.

Search words: round-robin, random offset, load balance, sharding, exchange

## Versions

- **A**: each sender begins at target 0
- **B** `datafusion-117`: sender i begins at i times the number of targets divided by the number of senders
- **C**: sender i begins at target i, modulo the number of targets
- **D**: sender i begins at a hash of its number

## Go straight to

- use: the load of one target in one step counts (fewest times the mean): **C**. Gain over A 2.5-16x, B 1.00-1.07x, D 1.00-4.0x.
- use: the sum of all batches of one target counts (fewest times the mean): **B** (`datafusion-117`). Gain over A 1.00-16x, C 0.97-1.33x, D 1.00-4.0x.

## Notes

- See the path `files-shared-out-among-workers` if the workers can take work by themselves.
- This is counted work, not measured time.
- Only for batches that may go to any target.
- In B each sender must know its number and how many senders there are; in C and D its number is enough.
- Not exactly the same result: within the choice of the target: every batch is sent once, but to another target.
