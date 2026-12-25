# Details behind a list

Problem: Fetch a list from a distant service, choose an entry, and fetch the details of this entry.

Search words: speculative, round trip, prediction

## Versions

- **A**: the details are asked for when the choice is made
- **B** `ares-139`: the details of the most likely entry are asked for before the choice is made; a wrong guess is thrown away, and the program waits for its answer before it ends. Not if a wrong guess may not send a question that nobody needed.
- **C** `ares-139` + `esbuild-072`: the same, but the program ends without waiting for an answer that nobody needs. Not if a wrong guess may not send a question that nobody needed.

## Go straight to

- hits: the guess is right in 8 of 10 cases or more: **B** (`ares-139`). Gain over A 1.08-1.20x, C 0.93-1.00x.
  - If a wrong guess may not send a question that nobody needed: **A**.
- hits: the guess is right in 1 of 10 cases: **A**. Gain over B 1.27x, C 0.98x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `questions-to-a-distant-source` if many items are asked for until one passes.
- Nothing was timed: a clock is computed. Assumed: 30 ms from question to answer, a line of 20 MB/s, 1 MB for the answer to a wrong guess, which makes way for an answer that is waited for.
- Only guess questions that change nothing at the service.
