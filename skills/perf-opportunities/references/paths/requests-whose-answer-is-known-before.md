# Requests whose answer is known before

Problem: Send changes of a table to a device or server, where only a full table can make a change fail; costs are those of a model.

Search words: round trip, quota, credit, reservation, async

## Versions

- **A**: the caller waits for the answer to each change
- **B** `dpdk-024`: the caller counts its own entries: a delete, and an insert within its reserved share, count as done at once; it waits only for the rest. Not if no places of the table are reserved for the caller.
- **C**: 32 changes are sent, then one wait for all their answers. Not if the caller cannot take back what it built on a change that is refused later.
- **D**: the caller goes on with up to 32 answers open. Not if the caller cannot take back what it built on a change that is refused later.
- **E** `dpdk-024`: as B, but the changes that can fail are sent 32 to a wait. Not if no places of the table are reserved for the caller. Not if the caller cannot take back what it built on a change that is refused later.

## Go straight to

- hits: the caller stays within its share; use: how often it stands still (fewest for 1,000 requests): **B** (`dpdk-024`).
  - If no places of the table are reserved for the caller: **C**. Gain over A 32x, D 9.7x.
    - If the caller cannot take back what it built on a change that is refused later: **A**.
- hits: the caller is above its share half of the time or more; use: how often it stands still (fewest for 1,000 requests): **E** (`dpdk-024`). Gain over A 60-121x, B 32x, C 1.87-3.8x, D 18-37x.
  - If no places of the table are reserved for the caller: **C**. Gain over A 32x, D 9.7x.
    - If the caller cannot take back what it built on a change that is refused later: **A**.
- use: how soon the answer is known (fewest model us): **B** (`dpdk-024`). Gain over A 1.83-54x, C 2.2-64x, D 1.86-55x, E 1.00-2.0x.
  - If no places of the table are reserved for the caller: **A**. Gain over C 1.19x, D 1.02x.

## Notes

- A counted model, no time was measured: 8 us for an answer, 0.1 us to write a request and 0.05 us to count are assumed. How often the caller stands still depends on them only for D.
- Full must be the only way to fail. Read a counter of other faults (a broken device, a bad request) now and then.
- The changes must reach the table in the order in which they were sent.
- In E the number of own entries is not known while answers are open. Count each open insert as a place taken and no open delete as a place freed; the model knew the answers at once.
- Not exactly the same result: within the moment at which the caller learns the answer; the answers are the same.
