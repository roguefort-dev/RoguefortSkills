# Slots cleaned before the next use

Problem: The slots of a pool are used by one user after the other; the pages of a slot must be empty again before the next user gets it.

Search words: madvise, decay, dirty pages, lazy cleanup, munmap

## Versions

- **A**: the pages of a slot are given back to the system as soon as its user is done, one call for each slot
- **B**: used slots wait in a queue; when there are 50, one call gives back the pages of all. Not if nearly all slots can be in use at once.
- **C** `jolt-013`: the same, and the queue is also emptied when no clean slot is left
- **D** `jolt-013`: the same with a queue of 10
- **E** `jemalloc-120` + `jemalloc-121`: used slots wait for 10 ms and are then given back together; a slot that is taken before that is cleared by hand. Takes more memory.
- **F** `jemalloc-121`: a used slot is taken first and cleared by hand; at most 16 of them wait, the oldest one is given back when there are more

## Go straight to

- use: the work for each request counts (fewest us for each request): **E** (`jemalloc-120` + `jemalloc-121`). Gain over A 2.4-2.6x, B 1.51-2.1x, C 1.95-2.1x, D 1.98-2.1x, F 1.02-2.2x.
  - If memory is tight: **F** (`jemalloc-121`). Gain over A 1.10-2.4x, B 0.70-1.99x, C 0.90-1.99x, D 0.92-2.0x. Slower than B in "100 slots, bursts: work".

## Notes

- See the path `pool-after-a-peak` if the question is how long unused memory of a pool is kept.
- See the path `slots-prepared-for-a-kind` if a slot can be used again without cleaning by a request of the same kind.
- Nothing was timed: a model counted this. Assumed: 5.5 us for a call, 0.3 us for each further slot in it, 0.1 us for each page given back, 0.5 us for the first touch of a page, 0.06 us to clear one by hand.
- In bursts F gives back a slot with nearly every request that ends, and does no better than C.
- In a pool of 100 slots B refused a quarter to a third of all requests, the others at most 14 in 100, because the pool was really empty.
- Until it is cleaned, a slot holds memory and the data of its last user. If that must not lie around, take A.
- Not exactly the same result: within the moment of cleaning: each user gets clean memory, but B refuses requests that the others serve.
