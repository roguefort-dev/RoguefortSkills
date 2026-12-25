# Numbers in a text log

Problem: Write a log of small events with start time, length and thread, and read it again.

Search words: json, tracing, binary format, varint

## Versions

- **A**: JSON with every number in all its digits, the long thread numbers and all fields
- **B** `skia-122`: JSON with times relative to the first event, rounded to three digits behind the point
- **C** `skia-122`: the same, and the threads are numbered from 1 and the field that nobody reads is left out. Not if a reader needs the category or the original number of the thread.
- **D** `skia-122` + `nats-047`: binary records: a byte for the name, then differences of the times in thousandths and the thread as numbers of variable length. Not if other programs must read the log as JSON. Not if a reader needs the category or the original number of the thread.

## Go straight to

- use: the time to write counts: **D** (`skia-122` + `nats-047`). Gain over A 6.3-11x, B 1.86-3.1x, C 1.99-2.8x.
  - If other programs must read the log as JSON: **B** (`skia-122`). Gain over A 3.1-3.8x, C 0.88-1.07x. Slower than C in "machine up for a second, 20000 events, writing, ns per event" (compiled for plain x86-64).
- use: the time to read counts: **D** (`skia-122` + `nats-047`). Gain over A 14-18x, B 11-13x, C 8.5-9.9x.
  - If other programs must read the log as JSON: **C** (`skia-122`). Gain over A 1.63-1.92x, B 1.35-1.39x.
    - If a reader needs the category or the original number of the thread: **B** (`skia-122`). Gain over A 1.21-1.40x.
- use: the size counts (fewest bytes): **D** (`skia-122` + `nats-047`). Gain over A 14x, B 11x, C 6.7-7.2x.
  - If other programs must read the log as JSON: **C** (`skia-122`). Gain over A 1.91-2.1x, B 1.57-1.64x.
    - If a reader needs the category or the original number of the thread: **B** (`skia-122`). Gain over A 1.22-1.28x.
- Anything else: **B** (`skia-122`), the best over all measured cases without special needs. Gain over A 1.21-3.8x.

## Notes

- Write the start time once at the head of the log if someone needs the real time.
- B, C and D look for the smallest start time first. If events are written as they come, take the start of the log instead. They write a length below zero as zero.
- Not exactly the same result: within a thousandth of a microsecond, and times relative to the first event.
