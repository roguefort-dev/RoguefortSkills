# Rare requests to a hot loop

Problem: Let a hot loop notice rare requests of other threads (stop, collect, a new version of its code).

Search words: safepoint, interrupt, polling, page protection

## Versions

- **A**: a flag for each kind of request and a version number, all in one cache line, each with its own load and branch in every round
- **B**: the same, but each flag lies beside data that another thread writes all the time
- **C** `melonds-042`: one word with a bit for each request, and the version number apart: two loads and two branches
- **D** `melonds-042` + `haproxy-110`: the version number stands in the upper bits of the same word: one load and one compare with the expected word
- **E** `aeron-031`: the flags are tested in every 64th round only. Not if a request must be seen in the very next round.

## Go straight to

- use: a round takes about 1 ns or less, and the processor can work on several rounds at once: **E** (`aeron-031`). Gain over A 1.69-2.3x, B 1.73-2.3x, C 1.38-2.1x, D 1.30-1.89x.
  - If a request must be seen in the very next round: **C** (`melonds-042`). Gain over A 1.09-1.22x, B 1.12-1.25x, D 0.91-0.95x.
- use: each round waits for the result of the one before: **A**. Gain over B 1.00-1.02x, C 0.96-1.01x, D 0.96-1.01x, E 0.96-1.01x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `candidates-whose-answer-is-not-needed` if work that has begun can be given up.
- A request that comes just after a test waits until the next one: 63 rounds here. If a round can take long, count time or work and not rounds.
- The requests were set by the thread of the loop itself, between the rounds. The one slow round in which a changed cache line comes from another processor core was not timed.
