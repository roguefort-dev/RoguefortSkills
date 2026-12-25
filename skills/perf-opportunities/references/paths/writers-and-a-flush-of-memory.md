# Writers and a flush of memory

Problem: Writers fill a limited memory whose contents are written to a slower disk in the background; decide when to write out and when to hold the writers back.

Search words: dirty page, throttle, checkpoint, backpressure, buffer pool

## Versions

- **A**: all of the memory is written out when it is full; the writers stop until it is free again
- **B**: the writing starts when the memory is 90% full
- **C** `memcached-123`: the writing starts when the memory is 40% full
- **D** `memcached-123` + `rocksdb-023`: the writing starts at 40%, and from there on the writers are slowed, more and more the fuller the memory is
- **E** `memcached-123` + `rocksdb-023`: the same, but the allowed speed falls from 4 times the speed of the disk, so that the brake is felt later
- **F** `memcached-123` + `rocksdb-023`: the writing starts at 30%, and the allowed speed falls from 3 times that of the disk
- **G**: the memory is cut into units of 64 MB, each written to a file of its own and given back when it is done

## Go straight to

- use: the longest stop of the writers counts; rate: steady, slower than the disk (fewest s longest stop): **C** (`memcached-123`).
- use: the longest stop of the writers counts; rate: steady, faster than the disk (fewest s longest stop): **D** (`memcached-123` + `rocksdb-023`).
- use: the longest stop of the writers counts; rate: short bursts that are faster than the disk (fewest s longest stop): **D** (`memcached-123` + `rocksdb-023`).

## Notes

- See the path `cleaning-paid-by-those-who-take` if those who ask for memory do the cleaning themselves.
- Nothing was timed. Assumed: 1,000 MB of memory, a disk with 100 MB/s and half a second to finish a file.
- Slowing writers down does not create speed: above the speed of the disk every version writes at most what the disk takes. In bursts A, B and C wrote more than the slowed ones, but with stops of more than a second.
- Of the versions without a stop E wrote most in bursts.
- A fixed limit at half of the memory, where rows on the disk count as free already, was counted too: half a second of stop above the speed of the disk, and never more written than with slowed writers.
