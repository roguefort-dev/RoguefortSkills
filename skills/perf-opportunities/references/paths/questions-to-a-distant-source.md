# Questions to a distant source

Problem: Go through a ranked list and take the first item that passes a test, when each item must be asked for from a service far away.

Search words: speculative, round trip

## Versions

- **A**: ask for one item, wait, test it, ask for the next
- **B** `nats-082`: the next item is always asked for while the present one is tested
- **C** `postgresql-177`: eight questions are always under way
- **D** `postgresql-177`: fifty questions are always under way. Not if the service must not get dozens to hundreds of questions whose answers nobody uses.
- **E** `rocksdb-141`: one by one for five items; from the sixth on as many at once as were tried so far
- **F** `jemalloc-024`: a batch is asked for, and the next batch is twice as large when it was used up
- **G**: all items are asked for at once. Not if the service must not get dozens to hundreds of questions whose answers nobody uses.

## Go straight to

- hits: the first item passes: **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.00x, F 1.00x, G 1.00x.
- hits: about the fourth item is the first to pass: **C** (`postgresql-177`). Gain over A 3.6x, B 1.85x, D 1.00x, E 3.6x, F 2.8x, G 1.00x.
- hits: the thirtieth item or a later one passes first, or the place is hard to foresee: **D** (`postgresql-177`). Gain over A 8.9-28x, B 4.8-14x, C 1.71-3.6x, E 1.84-4.5x, F 1.56-3.0x, G 1.00x.
  - If the service must not get dozens to hundreds of questions whose answers nobody uses: **F** (`jemalloc-024`). Gain over A 5.2-15x, B 2.6-7.4x, C 0.72-1.88x, E 1.14-1.50x. Slower than C in "accepted at place 30: time".
- Anything else: **C** (`postgresql-177`), the best over all measured cases without special needs. Gain over A 1.00-7.9x.

## Notes

- See the path `reports-for-a-list-of-ids` if the ids are known and all are needed.
- See the path `one-question-to-several-sources` if several services can answer the same question.
- See the path `details-behind-a-list` if the second question depends on the answer to the first.
- See the path `trips-to-a-shared-store` if threads fetch units for a private stock from a store in the same program.
- Nothing was timed: a clock is computed. Assumed: 30 ms from question to answer, a line of 20 MB/s, 20 KB for each answer, 0.05 ms for a test. E and F have at most 50 questions under way; G asks for the whole list whatever its length.
- B wastes one answer, C seven, D forty-nine. E and F waste few if the item comes early, and at most about as many as were used.
- E asks nothing in vain while the first five items decide, which is common in a good ranking.
