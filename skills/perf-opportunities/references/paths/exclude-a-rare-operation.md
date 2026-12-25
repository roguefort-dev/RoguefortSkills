# Exclude a rare operation

Problem: A frequent operation runs in many threads, and a rare one must not run at the same time as any of them.

Search words: read-write lock, sharded lock, asymmetric, exclusive

## Versions

- **A**: one plain lock for both
- **B** `libuv-058` + `nats-100`: a read-write lock: the frequent operation shares it, the rare one takes it alone. Not if the frequent operations change data that they share with each other.
- **C** `libuv-058`: each thread raises a flag of its own; the rare operation raises one for all and waits until the others are down. Not if the frequent operations change data that they share with each other.

## Go straight to

- threads: 1 (most ops/us): **C** (`libuv-058`). Gain over A 1.02-1.25x, B 0.93-1.07x.
  - If the frequent operations change data that they share with each other: **A**.
- threads: 4 or more; size: the frequent operation takes about 10 ns (most ops/us): **C** (`libuv-058`). Gain over A 20-61x, B 13-54x.
  - If the frequent operations change data that they share with each other: **A**.
- threads: 4 or more; size: the frequent operation takes 1 us or more (most ops/us): **C** (`libuv-058`). Gain over A 3.7-14x, B 0.90-1.13x.
  - If the frequent operations change data that they share with each other: **A**.

## Notes

- C is right only if a thread raises its flag before it looks at the common one, both in sequentially consistent order.
- Each thread of C needs a flag in a cache line of its own.
