# Machine with events

Problem: After each step of a state machine, notice rare conditions: a match, a skip, a dead machine.

Search words: special states, dfa, regex

## Versions

- **A**: one loop with a test for the mode and for each condition
- **B** `mesen2-007`: a copy of the loop for each mode
- **C** `duckdb-035`: the test for a dead state is left out if this machine has none
- **D**: a small loop runs until a flag of the state says that something happened
- **E** `re2-043`: the special states have the highest numbers, so one compare finds them all
- **F** `re2-043`: the special states have the lowest numbers, so one compare finds them all
- **G** `re2-043`: small loop with one compare
- **H** `re2-043` + `mesen2-007`: small loop with one compare, and a copy for each mode

## Go straight to

- rate: an event about every 4 bytes; use: all matches are reported: **A**. Gain over B 0.92-1.00x, C 0.93-0.98x, D 1.11-1.13x, E 0.99-1.03x, F 0.96-1.01x, G 0.98-1.03x, H 1.04-1.07x.
- rate: an event about every 4 bytes; use: nothing is reported: **A**. Gain over B 0.99-1.03x, C 1.00-1.02x, D 1.44-1.77x, E 1.32-1.54x, F 1.30-1.54x, G 1.31-1.55x, H 1.37-1.63x.
- rate: an event every 50 bytes or less often: **A**. Gain over B 0.97-1.01x, C 0.98-1.01x, D 1.00-1.09x, E 0.99-1.07x, F 0.98-1.07x, G 0.98-1.06x, H 0.99-1.06x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `skip-that-may-not-pay` if the question is whether a fast search for the next useful byte pays in a state.
- If some events need no work in the present mode, the one compare stops for them as well.
