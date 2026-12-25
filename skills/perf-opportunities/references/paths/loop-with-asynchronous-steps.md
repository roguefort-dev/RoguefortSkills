# Loop with asynchronous steps

Problem: Run a loop of a few hundred turns, some of which must wait for a result.

Search words: await, suspend, event loop, coroutine

## Versions

- **A**: a new continuation is allocated for each turn
- **B** `seastar-094`: one object holds the state of the loop; it is put into the queue again when it had to wait, and goes on at once when the result is ready

## Go straight to

- size: any: **B** (`seastar-094`). Gain over A 16-18x.

## Notes

- See the path `steps-without-a-wait-between-them` if there is no loop, only a few steps in a row.
- A loop that never waits must give the thread back after some turns, or other tasks stand still.
