# Items of flows through a scheduler

Problem: A scheduler hands items to several workers, and the items of one flow must stay in order, so a flow is with one worker at a time. All waits are from a counted model, not timings of real code.

Search words: batching, coalesce, event device, affinity, deadline

## Versions

- **A**: every item is an event of its own
- **B** `h2o-027`: neighbours of one flow in a burst that has arrived make one event; nothing waits
- **C** `nginx-018`: a list for each flow; it goes out as one event when it has 32 items or its first one has waited 2 us. Not if no item may be held back on purpose.
- **D** `nginx-018`: the same with 32 items or 20 us. Not if no item may be held back on purpose.
- **E** `nginx-018`: the same with 256 items or 20 us. Not if no item may be held back on purpose.

## Go straight to

- rate: the scheduler could hand out every item singly; use: the mean wait in the model: **B** (`h2o-027`). Gain over A 1.04-3.4x, C 1.16-3.0x, D 5.1-18x, E 6.3-20x.
- rate: the scheduler could hand out every item singly; order: the flows are mixed; use: the wait in the model that 1 item in 100 exceeds: **C** (`nginx-018`). Gain over A 1.99-3.0x, B 1.86-2.3x, D 3.9-5.7x, E 3.9-6.0x.
  - If no item may be held back on purpose: **B** (`h2o-027`). Gain over A 1.07-1.33x.
- rate: the scheduler could hand out every item singly; order: runs of about 8 items of one flow; use: the wait in the model that 1 item in 100 exceeds: **B** (`h2o-027`). Gain over A 2.4-4.1x, C 1.21-1.50x, D 5.2-7.4x, E 5.5-7.6x.
- rate: more items than the scheduler can hand out singly; order: a few flows, mixed; use: the time for an item in the model, until all are done (fewest ns for an item): **C** (`nginx-018`). Gain over A 2.4x, B 2.2x, D 1.00x, E 1.01x.
  - If no item may be held back on purpose: **B** (`h2o-027`). Gain over A 1.12x.
- rate: more items than the scheduler can hand out singly; order: a thousand flows, mixed; use: the time for an item in the model, until all are done (fewest ns for an item): **D** (`nginx-018`). Gain over A 2.4x, B 2.3x, C 1.46x, E 1.00x.
  - If no item may be held back on purpose: **B** (`h2o-027`). Gain over A 1.02x.
- rate: more items than the scheduler can hand out singly; order: runs of about 8 items of one flow; use: the time for an item in the model, until all are done (fewest ns for an item): **B** (`h2o-027`). Gain over A 2.3-2.4x, C 0.99-1.00x, D 0.99-1.01x, E 0.99-1.01x.
- use: as few events as possible, whatever the wait (fewest for 1,000 items): **E** (`nginx-018`). Gain over A 1.98-62x, B 1.54-47x, C 1.34-6.9x, D 1.00-2.1x.
  - If no item may be held back on purpose: **B** (`h2o-027`). Gain over A 1.02-7.4x.
- Anything else: **B** (`h2o-027`), the best over all measured cases without special needs. Gain over A 1.04-4.1x.

## Notes

- See the path `when-to-flush-messages` if the group goes to another machine as one message.
- See the path `owner-of-each-item-in-a-batch` if one thread handles the items itself and only looks something up for each owner.
- Nothing was timed: this is a counted model with assumed costs. Assumed: the scheduler needs 60 ns for an event, a worker 40 ns for an event and 100 ns for an item; 6 workers; bursts of 32 items, on average one item in 100 or in 25 ns.
- With one item in 25 ns A falls behind for good, B too if the flows are mixed, and C if a thousand flows are mixed: their waits have no limit. Among the versions that keep up, the ones that hold items back for the shorter time have the lower mean wait.
- The work of gathering, a list for each flow and a look at the time limits, costs nothing in the model.
- Look first at how much a short limit joins: with 16 mixed flows C made about 250 events of 1,000 items, with 1,024 mixed flows about 730.
- Not exactly the same result: within the order between items of different flows; the items of one flow stay in order.
