# Partners that wake each other

Problem: Two tasks answer each other in turn, while other tasks compute; decide where a scheduler puts the task that was just woken.

Search words: wakeup, yield, run next, ping-pong

## Versions

- **A**: at the end of the queue of its worker
- **B** `tokio-011`: the same, and an idle worker takes half of a queue at once
- **C** `golang-181`: into a slot that is looked at before the queue; it uses up the time slice of the task that woke it; others never take it
- **D** `golang-181`: the same, but idle workers may take it at once
- **E** `golang-181` + `golang-182`: the same, but idle workers must wait 3 us before they take it
- **F**: the slot, with a fresh time slice for each woken task. Not if other tasks must get their turn.
- **G** `haproxy-024`: at the front of the queue. Not if other tasks must get their turn.
- **H** `h2o-096`: the queue is a stack: the newest task runs first. Not if other tasks must get their turn.

## Go straight to

- use: some workers are idle: **C** (`golang-181`). Gain over A 1.54-1.55x, B 1.54-1.55x, D 1.54-1.55x, E 1.00x, F 1.00x, G 1.54-1.55x, H 1.54-1.55x.
- use: every worker has tasks that compute for long: **F**. Gain over A 3.8-201x, B 3.8-201x, C 1.50-4.0x, D 1.50-4.0x, E 1.50-4.0x, G 1.00x, H 1.00x.
  - If other tasks must get their turn: **C** (`golang-181`). Gain over A 2.5-51x, B 2.5-51x, D 1.00x, E 1.00x.
- Anything else: **C** (`golang-181`), the best over all measured cases without special needs. Gain over A 1.54-51x.

## Notes

- See the path `item-passed-between-two-tasks` if one task writes items and the other one reads them, all on one thread.
- Nothing was timed: this is a counted model, not a measurement of real threads. Assumed: a partner works 2 us and stops 1 us after it woke the other one, a task that moves to another worker needs 3 us more, and a time slice is 200 us.
- If nobody else may take the slot, a woken task waits as long as the task that woke it goes on. Let others take it after a few microseconds.
- Without a common time slice, two partners can keep a worker for ever.
- Not exactly the same result: within the order in which the tasks run.
