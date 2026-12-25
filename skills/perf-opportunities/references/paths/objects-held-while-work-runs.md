# Objects held while work runs

Problem: Hold all objects that a job names while it runs, by raising their counts, and let them go at its end.

Search words: pin, reference count, resource tracking

## Versions

- **A**: a hash set of the objects of the job, so that each one is counted once
- **B** `v8-140`: no test: each name raises the count and goes into a list, so an object is held as often as it is named
- **C** `v8-140`: the same, but at 1,024 entries the list is sorted, and repeated objects are taken out and given back
- **D** `sqlite-061`: the object itself notes the number of the job that holds it already. Not if several jobs run at the same time over the same objects.
- **E** `rocksdb-004`: the names are collected and sorted, repeated ones are taken out, then each object is counted once

## Go straight to

- hits: no object is named twice: **B** (`v8-140`). Gain over A 1.92-2.5x, C 0.96-3.0x, D 0.97-1.05x, E 1.03-2.2x.
- hits: 1 name in 3 has been named before: **B** (`v8-140`). Gain over A 2.0-2.9x, C 0.95-2.6x, D 0.97-1.16x, E 2.1-2.5x.
- hits: 9 names in 10 have been named before: **D** (`sqlite-061`). Gain over A 1.24-1.93x, B 1.27-2.4x, C 1.36-6.6x, E 1.28-2.3x.
  - If several jobs run at the same time over the same objects: **A**. Gain over B 1.02-1.32x, C 1.09-3.9x, E 0.98-1.36x.
- Anything else: **B** (`v8-140`), the best over all measured cases without special needs. Gain over A 0.76-2.9x. Slower than A in "1 million objects, 20000 names, 90% again" (compiled for plain x86-64).

## Notes

- In B the count of an object can become as high as the number of names in all jobs. It must not overflow.
- Nothing may read a count in B or C as the number of jobs.
- In D the number of a job must never come again while an old mark can still be there: clear all marks before the counter wraps.
