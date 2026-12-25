# Messages kept for two rounds

Problem: Keep messages readable for two rounds, then drop them.

Search words: double buffering, arena

## Versions

- **A**: at the end of a round the messages that are young enough are copied to a new list
- **B**: old messages are removed from the list in place, by the stamp of their round
- **C**: the old part is cut off the front of the list, and the rest moves up
- **D**: a ring; the end of a round moves its start
- **E**: two lists; the older one is freed and a new one is made for each round
- **F** `bevy-102` + `haproxy-068` + `ppsspp-252`: two lists change places; the older one is cleared and filled again

## Go straight to

- size: a few messages in each round: **F** (`bevy-102` + `haproxy-068` + `ppsspp-252`). Gain over A 12x, B 1.41-1.42x, C 1.29-1.72x, D 1.15-1.33x, E 5.0-5.4x.
- size: thousands of messages in a round, always or once: **D**. Gain over A 2.5-5.8x, B 1.28-1.31x, C 1.02-1.15x, E 1.24-2.3x, F 0.99-1.01x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 2.5-10x.

## Notes

- Every reader must look at least once in each round, or it misses messages.
- The versions that use their memory again keep room for the largest round there ever was.
