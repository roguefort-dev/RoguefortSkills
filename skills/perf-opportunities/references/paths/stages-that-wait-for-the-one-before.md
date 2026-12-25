# Stages that wait for the one before

Problem: Six stages work in a chain on one shared ring; each has to know how far it may go.

Search words: disruptor, sequence, barrier

## Versions

- **A**: each stage waits for the position of the source and then for that of the stage before it. Needs several free threads.
- **B** `disruptor-037`: each stage waits only for the position of the stage before it. Needs several free threads.

## Go straight to

- size: any: **B** (`disruptor-037`). Gain over A 1.01-3.5x.

## Notes

- See the path `items-through-several-stages` if the whole arrangement of the stages can still be chosen.
- See the path `room-behind-the-slowest-reader` if the sender waits for free places in the ring.
