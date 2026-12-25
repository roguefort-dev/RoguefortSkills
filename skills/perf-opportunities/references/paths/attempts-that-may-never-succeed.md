# Attempts that may never succeed

Problem: A place in a program is examined from time to time for a faster way; if it does not fit now, when is it examined again?

Search words: backoff, retry, exponential, polling

## Versions

- **A**: again after 64 runs
- **B**: again after 1,024 runs
- **C** `luajit-118`: the wait doubles after each failure, up to 4,096 runs
- **D** `memcached-099`: the same, and it goes back to the start after a success
- **E** `kafka-159`: the first repetition comes at once, then the wait doubles
- **F**: after 8 failures the place is given up. Not if a place that failed several times may still become good.

## Go straight to

- size: places that run about 1,000 times (fewest units): **B**. Gain over A 1.00-1.29x, C 1.00-1.16x, D 1.00-2.1x, E 1.00-1.18x, F 1.00-1.14x.
- size: places that run 100,000 times; hits: nearly always or nearly never good (fewest units): **C** (`luajit-118`). Gain over A 1.00-1.30x, B 1.00-1.01x, D 1.00-2.3x, E 1.00x, F 1.00x.
- size: places that run 100,000 times; hits: good after a while, or good and hopeless in turn (fewest units): **B**. Gain over A 1.04-1.21x, C 1.07-1.17x, D 1.07-1.21x, E 1.07-1.17x, F 1.48-3.0x.

## Notes

- See the path `wait-and-count-of-many-places` if the wait and the count of failures need too much room.
- This is a counted model: an examination, a slow and a fast run have fixed costs. With a dearer examination the longer waits win by more.
- Not exactly the same result: within the time at which a place that has become good is noticed.
