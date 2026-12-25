# Relation asked by all threads

Problem: Many threads ask again and again whether one type is derived from another; types change seldom or never.

Search words: subtype, isinstance, class hierarchy, rcu, lock-free

## Versions

- **A**: one read-write lock around the table of types, then a walk up the parents
- **B** `crossbeam-066`: a read-write lock for each thread on its own cache line; a reader takes its own, a writer takes all
- **C** `nats-071`: each thread keeps the answers it has got, and empties its table when the shared number of the last change differs. Takes more memory.
- **D** `nats-071`: each thread keeps the answers it has got, and nothing is compared. Not if types can change while the program runs. Takes more memory.

## Go straight to

- threads: 1; rate: types never change: **D** (`nats-071`). Gain over A 3.2-7.2x, B 3.1-7.3x, C 1.04-1.52x.
  - If types can change while the program runs: **C** (`nats-071`). Gain over A 3.1-5.9x, B 3.0-5.8x.
    - If memory is tight: **A**. Gain over B 0.94-1.01x.
- threads: 2 or 8; rate: types never change: **C** (`nats-071`). Gain over A 15-176x, B 1.86-5.8x, D 0.90-1.07x.
  - If memory is tight: **B** (`crossbeam-066`). Gain over A 3.2-54x.
- threads: 2 or 8; rate: each thread changes a type after every 5,000 questions: **B** (`crossbeam-066`). Gain over A 2.9-25x, C 1.76-15x.
- Anything else: **B** (`crossbeam-066`), the best over all measured cases without special needs. Gain over A 0.99-54x.

## Notes

- See the path `readers-of-rarely-replaced-data` if the data is replaced as a whole and read directly.
- See the path `answers-in-a-small-shared-cache` if the threads should share one cache of answers.
- The questions came again and again here (about 16,000 different ones). Private answers are worth nothing if most questions are new.
- The writer changes the table first and the number after it, and a reader reads the number before it looks into its own table.
- Limit the number of private answers: the tables here are emptied at 20,000.
