# Is this message wanted

Problem: Decide whether a message of some level is wanted, when each logger takes its level from the nearest parent that has one.

Search words: log level, hierarchy, invalidation

## Versions

- **A**: the loggers are walked up to the first one with a level of its own
- **B** `abseil-029`: each logger keeps its answers in a small hash table by level; all are cleared at a change
- **C** `abseil-029`: each logger keeps its answers as bits; all are cleared at a change
- **D** `sqlite-087` + `mgba-084`: each logger keeps the level that it found with the number of the settings; a change only raises that number
- **E** `abseil-029`: a level beside each place in the code; a change writes all places anew

## Go straight to

- rate: levels change after 10,000 questions or never: **E** (`abseil-029`). Gain over A 3.4-7.4x, B 2.1-3.0x, C 1.43-2.0x, D 1.33-1.67x.
- rate: levels change after about 100 questions; size: about 50 loggers, so that each is asked again before the next change: **D** (`sqlite-087` + `mgba-084`). Gain over A 1.24x, B 1.97-2.0x, C 1.34-1.35x, E 2.2-2.3x.
- rate: levels change after about 100 questions; size: thousands of loggers, most of them asked only once between two changes: **A**. Gain over B 14-17x, C 13x, D 1.18-1.20x, E 3.3x.
- Anything else: **E** (`abseil-029`), the best over all measured cases without special needs. Gain over A 0.30-7.4x. Slower than A in "20000 loggers, a level changed after 100" (compiled with AVX-512).

## Notes

- E must know all places in the code, also those that are loaded later. There were 400 of them here.
- With several threads the kept answers must be written and read in one step each, and a question asked during a change may get the old answer.
