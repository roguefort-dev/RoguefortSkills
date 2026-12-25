# Backlog under a lock

Problem: A large backlog must be worked off under a lock that requests need as well.

Search words: mutex, yield

## Versions

- **A**: the whole backlog with the lock taken once
- **B** `haproxy-023`: the lock is released after each 1,000 items
- **C**: the lock is taken for each item
- **D** `redis-026`: released after 100 us, by a look at the clock
- **E** `seastar-016`: released after 100 us, by a flag that a timer sets
- **F** `nginx-077`: released after 1,000 items, and a pause follows
- **G** `haproxy-123`: the lock is kept until four others wait for it; from then on it is released after each item

## Go straight to

- use: the time until the backlog is gone counts (fewest model ms): **A**. Gain over B 1.00-1.01x, C 1.20-4.6x, D 1.01-1.03x, E 1.01-1.02x, F 1.00-2.0x, G 1.01-4.6x.
- use: the time that requests wait counts (fewest model us): **C**. Gain over A 1469-43487x, B 3.9-45x, D 1.95-45x, E 1.48-45x, F 2.1-30x, G 1.00-21x.

## Notes

- This is a counted model with fixed costs for an item, a lock and the clock.
- Releasing after 1,000 items or 100 us costs nearly nothing and is the middle way: requests wait for one part and not for the whole.
- After a release the state may have changed: look up your place in the backlog again.
- A lock that is not fair can come back to the same thread at once. Then the requests wait on.
