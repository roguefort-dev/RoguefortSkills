# Register one waiter

Problem: One task waits for one event: it asks whether the event has happened, and if not, leaves its handle to be woken.

Search words: waker, async, park, future

## Versions

- **A**: flag and handle lie behind one lock
- **B** `tokio-070`: the flag can be read without the lock; the handle lies behind it
- **C** `polars-096`: the handle is stored with one atomic write, then the flag is looked at again; no lock
- **D** `polars-096`: flag and handle share one atomic word, which is exchanged at once. Not if a handle does not fit into one word together with the "done" mark.

## Go straight to

- threads: asker and waker come at different times: **D** (`polars-096`). Gain over A 3.0-12x, B 1.23-2.0x, C 0.87-2.2x. Slower than C in "10,000 events, already finished, asked 10 times" (compiled with AVX-512).
  - If a handle does not fit into one word together with the "done" mark: **C** (`polars-096`). Gain over A 2.0-10x, B 0.64-1.43x. Slower than B in "1,000,000 events, already finished, asked 10 times" (compiled for plain x86-64).
- threads: asker and waker come at the same moment: **A**. Gain over B 1.13-1.28x, C 1.16-1.24x, D 1.14-1.23x.
- Anything else: **C** (`polars-096`), the best over all measured cases without special needs. Gain over A 0.81-10x. Slower than A in "100 events, two threads at once" (compiled with AVX-512).

## Notes

- C needs the strongest memory order for the write of the handle and the second look at the flag, and the same on the other side; with a weaker one a wake-up can get lost.
- All versions hold one handle: a second waiter overwrites the first. With the lock of A or B a list of waiters is easy to add, with C and D it is not.
- A wake-up can come after the question was answered with yes: the task must bear it.
- In D the asker takes a failed exchange as "done". This is right only if nobody but the waker writes the word: with two askers at once, one gets a false yes. The empty word and the "done" mark must not be possible handles.
- For "different times" one thread asked and finished by turns, so the way of the word from one core to another is not in these times.
