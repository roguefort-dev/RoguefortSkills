# State seen before

Problem: Has the present state occurred before since the last change that cannot be undone? The question can come several times for one state.

Search words: repetition, zobrist, chess, bloom

## Versions

- **A**: the earlier states are searched at each question
- **B** `sqlite-082`: the first question searches and keeps the answer in the state; a mark says that it is known
- **C** `rocksdb-088`: the answer is worked out when the state is entered and kept in it

## Go straight to

- rate: one question for each state: **A**. Gain over B 0.99-1.21x, C 1.00-1.14x.
- rate: about six questions for each state: **C** (`rocksdb-088`). Gain over A 2.3-4.3x, B 1.00-1.13x.
- Anything else: **C** (`rocksdb-088`), the best over all measured cases without special needs. Gain over A 0.88-4.3x. Slower than A in "seen before, asked 1 times, window around 6" (compiled for plain x86-64).

## Notes

- See the path `step-that-joins-two-states` if the question is whether the next move can repeat a state.
- B is right for states that are often not asked at all. C has no test at the question, but always pays for the search.
- The answer is right only as long as the earlier states stay the same: throw it away if the list of states is changed.
