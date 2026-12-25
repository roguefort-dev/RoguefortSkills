# Links between blocks after each pass

Problem: Passes over the blocks of a function sometimes change a branch; keep the lists of predecessors right for those who read them.

Search words: invalidation, cfg

## Versions

- **A**: the lists are made again after every pass
- **B** `mgba-083`: a pass that changes a branch sets a mark; the lists are made again after it
- **C** `flycast-083`: a hash over all targets is compared with the one of the last lists after every pass
- **D** `mgba-083`: a change sets a mark; the next one who reads the lists makes them again

## Go straight to

- size: any: **D** (`mgba-083`). Gain over A 1.27-3.3x, B 1.00-1.71x, C 1.08-1.93x.

## Notes

- In D, blocks that nobody reaches any more stay in the passes until the next reader. Every place that changes a branch must set the mark; C finds the change by itself.
- C misses a change if two hashes are equal, which is very rare with 64 bits.
