# Instant with rare corrections

Problem: Add to each instant of a raw clock a correction that changes only a few times a year, such as leap seconds and summer time.

Search words: time zone, transition

## Versions

- **A**: the rules are worked out for each value
- **B** `haproxy-082`: the correction is kept as long as the second is the same
- **C** `duckdb-094`: the correction is kept for the same day, except on a day with a change. Not if the instant of the next change cannot be asked for.
- **D** `questdb-042`: the correction is kept for the next 5 minutes, or up to the next change if that comes first. Not if the instant of the next change cannot be asked for.
- **E** `questdb-042`: the same, with start, end and correction in one object that is published through one pointer. Not if the instant of the next change cannot be asked for.
- **F** `questdb-042`: the correction is kept from the first value seen up to the next change. Not if the instant of the next change cannot be asked for.
- **G** `questdb-042`: the correction is kept with the range where it is known to hold; the range grows by 19 days if the rules give the same answer at its new end. Not if two changes can lie within 19 days of each other.
- **H**: a sorted table of all changes, searched by halves. Not if the instant of the next change cannot be asked for.
- **I** `pebble-012`: the same table, but the place of the last value and the one after it are tested first. Not if the instant of the next change cannot be asked for.

## Go straight to

- order: values nearly in order, less than a second apart: **D** (`questdb-042`). Gain over A 48-49x, B 1.32-1.39x, C 1.43-1.47x, E 1.03x, F 1.00-1.01x, G 1.57-1.65x, H 6.5-6.9x, I 1.42-1.68x.
  - If the instant of the next change cannot be asked for: **B** (`haproxy-082`). Gain over A 35-37x, G 1.15-1.25x.
- order: values nearly in order, seconds to an hour apart: **F** (`questdb-042`). Gain over A 47-49x, B 48-51x, C 1.43-4.4x, D 2.6-56x, E 3.6-81x, G 1.56-4.4x, H 6.4-6.9x, I 1.42-1.68x.
  - If the instant of the next change cannot be asked for: **G** (`questdb-042`). Gain over A 11-30x, B 12-31x.
    - If two changes can lie within 19 days of each other: **A**. Gain over B 1.01-1.04x.
- order: two clocks in turn, a month apart: **F** (`questdb-042`). Gain over A 49-50x, B 51x, C 57x, D 56-57x, E 85x, G 51-52x, H 6.7-6.9x, I 1.48-1.68x.
  - If the instant of the next change cannot be asked for: **A**. Gain over B 1.03-1.04x, G 1.04x.
- order: any order over many years: **H**. Gain over A 7.2-7.4x, B 7.5-7.6x, C 8.6-8.8x, D 8.4-8.5x, E 13x, F 8.2-8.3x, G 7.6-7.7x, I 1.86-1.88x.
  - If the instant of the next change cannot be asked for: **A**. Gain over B 1.03-1.04x, G 1.05x.
- Anything else: **B** (`haproxy-082`), the best over all measured cases without special needs. Gain over A 0.96-37x.

## Notes

- For several threads, only E is made to be read while another thread changes it. The old object must stay until no thread can read it any more.
- H and I give wrong answers outside the years that the table covers. C to F are wrong if a change is missing among the known ones; F then keeps the old correction without end.
- F starts its range at the first value that it saw. A value a little before it works the rules out again, once.
- If the rules themselves change, for instance by a new leap second, throw away every kept correction and table.
