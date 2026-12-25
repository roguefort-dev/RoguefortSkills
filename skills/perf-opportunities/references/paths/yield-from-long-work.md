# Yield from long work

Problem: Let a long loop on a shared thread look for other work about every half millisecond.

Search words: preemption, cooperative, time slicing, budget, clock

## Versions

- **A**: the clock is read after each item
- **B** `mesen2-065`: the clock is read after every 64 items
- **C** `mesen2-065`: the clock is read after every 1,024 items
- **D** `aeron-030`: other work is looked for after every 1,000 items, without a clock. Not if the items do not all cost about the same, or their cost is not known.
- **E** `aeron-030`: the same after every 50,000 items. Not if the items do not all cost about the same, or their cost is not known.
- **F** `seastar-016`: a timer sets a flag; the loop tests it after each item. Not if no other thread or signal can tick.
- **G** `seastar-016` + `seastar-018`: the same, but the flag is tested after every 64 items. Not if no other thread or signal can tick.
- **H**: the cost of each item is added up, and the loop stops at a fixed sum. Not if the program cannot tell what each single item costs.
- **I** `seastar-016`: a timer thread counts up a shared number; each job has its own number at which it stops. Not if no other thread or signal can tick.
- **J** `seastar-016` + `seastar-018`: the same, tested after every 64 items. Not if no other thread or signal can tick.

## Go straight to

- size: items of about a nanosecond; use: the time for an item counts: **C** (`mesen2-065`). Gain over A 25x, B 1.23x, D 1.00x, E 0.99x, F 0.98x, G 0.98-0.99x, H 0.98-0.99x, I 0.98-0.99x, J 0.98-0.99x.
- size: items of about 25 ns, or a few that take 20 us; use: the time for an item counts: **C** (`mesen2-065`). Gain over A 1.62-2.0x, B 1.01-1.02x, D 0.99-1.00x, E 0.99-1.00x, F 1.00x, G 0.98-1.00x, H 0.99-1.00x, I 0.99-1.00x, J 0.99-1.00x.
- Anything else: **C** (`mesen2-065`), the best over all measured cases without special needs. Gain over A 1.62-25x.

## Notes

- Looking for other work cost next to nothing here. If it is a system call, D with its many looks is no longer cheap.
- With a fixed number of items the time between two looks follows the cost of the items: 50,000 items took from 0.05 ms to about 1 ms here.
- Between two looks at the clock B can do 63 items more and C 1,023: with items of 20 us that alone is 1 ms or 20 ms.
- The longest stretch was about half a millisecond with a clock and about one with a timer: the timer of Windows was asked for half a millisecond and took one.
