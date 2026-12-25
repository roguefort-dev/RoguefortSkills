# Item passed between two tasks

Problem: Pass items from a writing task to a reading task when all tasks take turns on one thread.

Search words: channel, wakeup, async, coroutine, yield

## Versions

- **A**: a background task of the channel takes each item, and the writer waits for an event made for that item
- **B** `haproxy-024`: the same, but a woken task goes to the front of the queue. Not if the other tasks must get their turns while items are passed.
- **C** `haproxy-027`: a ring of 32 items; the other side is woken only if it sleeps. Not if the writer may go on only after its item was taken.
- **D** `haproxy-027`: no background task: the item goes straight to a reader that waits, else the writer waits with it

## Go straight to

- shape: hardly any other task is ready: **C** (`haproxy-027`). Gain over A 1.16-46x, B 1.23-49x, D 1.07-20x.
  - If the writer may go on only after its item was taken: **D** (`haproxy-027`). Gain over A 1.09-2.3x, B 1.15-2.4x.
- shape: many other tasks are ready: **B** (`haproxy-024`). Gain over A 14-60x, C 1.21-1.79x, D 7.5-30x.
  - If the other tasks must get their turns while items are passed: **C** (`haproxy-027`). Gain over A 12-34x, D 6.2-17x.
    - If the writer may go on only after its item was taken: **D** (`haproxy-027`). Gain over A 1.91-2.0x.
- use: the number of turns counts; shape: hardly any other task is ready (fewest turns): **C** (`haproxy-027`). Gain over A 46x, B 61x, D 15x.
  - If the writer may go on only after its item was taken: **D** (`haproxy-027`). Gain over A 3.0x, B 4.0x.
- use: the number of turns counts; shape: many other tasks are ready (fewest turns): **C** (`haproxy-027`). Gain over A 34x, B 3.2x, D 17x.
  - If the writer may go on only after its item was taken: **B** (`haproxy-024`). Gain over A 11x, D 5.3x.
    - If the other tasks must get their turns while items are passed: **D** (`haproxy-027`). Gain over A 2.0x.
- Anything else: **D** (`haproxy-027`), the best over all measured cases without special needs. Gain over A 1.09-2.3x.

## Notes

- See the path `partners-that-wake-each-other` if two tasks answer each other while other tasks compute, on one or more threads.
- If the two tasks of B never sleep, the others get no turn at all. Limit how many turns in a row they may take.
