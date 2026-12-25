# Trips to a shared store

Problem: Each thread keeps a private stock of units from a shared store; decide how many units to fetch when the stock is empty.

Search words: per-cpu, thread cache, refill, slow start, allocator

## Versions

- **A**: one unit for each miss
- **B**: always 4 units
- **C**: always 16 units. Not if units that lie unused in each thread are too dear.
- **D** `onetbb-013`: one unit at the first miss, two from the second miss in a row on
- **E**: twice as many as last time while misses follow each other, up to 16; one again after a longer rest. Not if units that lie unused in each thread are too dear.
- **F** `jemalloc-024`: twice as many if the stock ran dry soon again, up to 16; a quarter less if units of the last fetch stayed unused. Not if units that lie unused in each thread are too dear.

## Go straight to

- use: few trips to the store; size: threads with about 20 requests (fewest trips): **C**. Gain over A 5.4-10x, B 1.66-2.5x, D 4.3-7.0x, E 2.5-3.3x, F 2.5-3.5x.
  - If units that lie unused in each thread are too dear: **B**. Gain over A 3.3-4.0x, D 2.5-2.8x.
- use: few trips to the store; size: threads with 2,000 requests or more (fewest trips): **C**. Gain over A 6.2-16x, B 1.90-4.0x, D 4.8-11x, E 1.00-3.7x, F 1.00-2.6x.
  - If units that lie unused in each thread are too dear: **B**. Gain over A 3.3-4.0x, D 2.4-2.8x.
- use: few unused units (fewest units): **A**. Gain over B 1.05-7.0x, C 1.22-31x, D 1.00-1.40x, E 1.00-3.2x, F 1.00-3.0x.

## Notes

- See the path `questions-to-a-distant-source` if the units are answers fetched from far away.
- Nothing was timed: a model counts trips and unused units. Multiply the trips by the cost of your lock or system call.
- If each unit is given back before the next one is taken, all versions make the same few trips.
- In all versions a thread with more than 32 unused units gives back those above 16 in one trip.
- With 2,000 requests or more E and F kept nearly as many unused units as C; with about 20 requests they kept far fewer.
- Not exactly the same result: within the number of units that lie unused in the threads.
