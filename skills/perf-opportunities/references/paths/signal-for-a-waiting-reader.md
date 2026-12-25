# Signal for a waiting reader

Problem: One thread puts messages into a ring and another reads them; the reader sleeps when nothing is there.

Search words: spsc, wakeup, futex, store-load

## Versions

- **A**: the sender takes a lock and signals for each message, and the reader also wakes up every millisecond to look. Not if the reader must not wake up while nothing comes.
- **B** `kafka-100`: the sender signals for each message, and the reader sleeps until a signal comes
- **C** `onetbb-042` + `netty-114`: the reader sets a flag before it sleeps; the sender exchanges the flag after each message and signals only if it was set. The reader loads the position of the sender once and uses that value for all it does
- **D** `onetbb-042` + `libuv-044` + `netty-114`: the sender looks at the flag first, behind a fence, and exchanges it only if it is set
- **E** `onetbb-042` + `duckstation-186`: the reader looks some thousand times before it sets the flag and sleeps
- **F** `aeron-098`: no signals: the reader looks, gives its time slice away, then sleeps for a short time and looks again. Not if a message must be read within microseconds after a pause. Not if the reader must not wake up while nothing comes.

## Go straight to

- rate: messages follow each other without a pause: **F** (`aeron-098`). Gain over A 42-85x, B 46-85x, C 23-42x, D 9.0-21x, E 17-33x.
  - If a message must be read within microseconds after a pause: **D** (`onetbb-042` + `libuv-044` + `netty-114`). Gain over A 4.0-4.6x, B 4.0-5.1x, C 1.99-2.5x, E 1.55-1.84x.
- rate: messages come 1 us or 50 us apart: **B** (`kafka-100`). Gain over A 1.00x, C 1.00x, D 1.00-1.01x, E 0.93-1.00x, F 0.93-1.07x.
- use: the delay of a message after a pause counts: **B** (`kafka-100`). Gain over A 0.99-1.01x, C 1.00-1.03x, D 1.03-1.06x, E 0.99-1.04x, F 10x.
- use: the time of the sender counts: **F** (`aeron-098`). Gain over A 1483-1519x, B 1478-1515x, C 1449-1484x, D 1471-1515x, E 1410-1522x.
  - If a message must be read within microseconds after a pause: **B** (`kafka-100`). Gain over A 1.00x, C 0.96-1.00x, D 1.00x, E 0.95-1.00x.
- Anything else: **E** (`onetbb-042` + `duckstation-186`), the best over all measured cases without special needs. Gain over A 0.97-2.6x.

## Notes

- See the path `partners-that-wake-each-other` if two tasks answer each other in turn.
- See the path `signal-to-one-waiting-thread` if the question is which object of Windows carries the signal.
- See the path `wait-for-next-item` for how long the reader looks before it sleeps.
- See the path `hand-items-to-other-thread` if the items go through a queue under a lock.
- The fence between the message and the look at the flag must stay. Without it a signal can get lost, and the reader sleeps on.
- A and B differ by less than two runs do. So does C from a form that loads the position a second time.
- F reads a message after a pause of 50 us about ten times later than the others, and wakes up all the time while nothing comes. After longer pauses the delay can grow to the shortest sleep of the system (not measured).
- In a stream the times of C, D and E differ much between runs, as they depend on how often the reader catches up.
- The times of messages 1 us or 50 us apart contain the pause itself, so they can hardly differ. The time of the sender in F lies below one step of the clock: read it as almost nothing.
