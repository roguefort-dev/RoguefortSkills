# One question to several sources

Problem: Ask three distant services the same question.

Search words: parallel requests, round trip, concurrency, fan-out

## Versions

- **A**: ask one, wait, then ask the next one
- **B** `redis-163`: ask all three at once, then take the answers in the order of preference. Not if a service that is not needed must not be asked.

## Go straight to

- use: the best answer of all services is wanted: **B** (`redis-163`). Gain over A 2.8x.
  - If a service that is not needed must not be asked: **A**.
- use: the first service that knows the answer wins: **B** (`redis-163`). Gain over A 1.31x.
  - If a service that is not needed must not be asked: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `questions-to-a-distant-source` if one service is asked for many items.
- Nothing was timed: a clock is computed. Assumed: 30 ms from question to answer, and that the first service mostly knows the answer.
- If the first answer wins, B asks more than twice as many questions for a quarter less time. If all answers are wanted, both ask the same number.
