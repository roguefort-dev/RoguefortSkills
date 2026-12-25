# Jobs that wait under overload

Problem: Decide what a queue in front of a few workers does when more jobs arrive than can be done and callers give up after a while. All figures are counts and waits from a model, not timings of real code.

Search words: load shedding, admission, timeout, backpressure

## Versions

- **A**: no limit; all jobs are done, also those whose caller has given up
- **B** `seastar-033` + `haproxy-040`: no limit, but a job whose time is over is skipped before the work begins. Not if an answer still has a use after the caller gave up.
- **C** `varnish-113` + `seastar-027`: a new job is refused if the waiting jobs need about a third of the time limit. Not if no job may be refused or dropped before its time is over.
- **D** `varnish-113` + `seastar-027`: a new job is refused, but the limit is so high that the wait is longer than the callers stay. Not if no job may be refused or dropped before its time is over.
- **E** `flycast-198`: the oldest job is dropped for a new one, with the low limit. Not if no job may be refused or dropped before its time is over.
- **F** `flycast-198`: the oldest job is dropped for a new one, with the limit that is too high. Not if no job may be refused or dropped before its time is over.
- **G** `varnish-113` + `seastar-027` + `seastar-033`: new jobs refused at the high limit, and expired ones are skipped. Not if no job may be refused or dropped before its time is over. Not if an answer still has a use after the caller gave up.
- **H** `flycast-198` + `seastar-033`: the oldest job dropped at the high limit, and expired ones are skipped. Not if no job may be refused or dropped before its time is over. Not if an answer still has a use after the caller gave up.
- **I** `flycast-198` + `seastar-033`: the same, and the newest job is done first. Not if no job may be refused or dropped before its time is over. Not if an answer still has a use after the caller gave up. Not if jobs must be done in the order in which they came.

## Go straight to

- rate: more jobs than can be done, all the time; use: jobs failed (lowest share): **E** (`flycast-198`). Gain over A 2.0-5.8x, B 1.80-3.1x, C 1.00-1.01x, D 2.0-5.8x, F 1.64-5.8x, G 1.78-3.1x, H 1.53-3.1x, I 1.00-1.01x.
  - If no job may be refused or dropped before its time is over: **B** (`seastar-033` + `haproxy-040`). Gain over A 1.11-1.84x.
    - If an answer still has a use after the caller gave up: **A**.
- rate: short bursts of many jobs; use: jobs failed (lowest share): **H** (`flycast-198` + `seastar-033`). Gain over A 2.2x, B 1.22x, C 1.06x, D 1.42x, E 1.05x, F 1.18x, G 1.11x, I 1.04x.
  - If no job may be refused or dropped before its time is over: **B** (`seastar-033` + `haproxy-040`). Gain over A 1.81x.
    - If an answer still has a use after the caller gave up: **A**.
- rate: more jobs than can be done, all the time or in bursts; use: the usual wait of the answers in time, in the model: **I** (`flycast-198` + `seastar-033`). Gain over A 111-3408x, B 27-463x, C 12-146x, D 111-230x, E 13-73x, F 111-2195x, G 108-462x, H 232-727x.
  - If no job may be refused or dropped before its time is over: **B** (`seastar-033` + `haproxy-040`). Gain over A 0.48-126x. Slower than A in "120% load: median wait of good answers" (compiled for plain x86-64).
    - If an answer still has a use after the caller gave up: **A**.
- rate: about twice as many jobs as can be done, all the time; use: the longest waits of the answers in time, in the model: **I** (`flycast-198` + `seastar-033`). Gain over A 21x, B 22x, C 8.8x, D 21x, E 4.4x, F 22x, G 22x, H 22x.
  - If no job may be refused or dropped before its time is over: **A**. Gain over B 1.03x.
- rate: fewer jobs than can be done; use: the usual wait of the answers in time, in the model: **I** (`flycast-198` + `seastar-033`). Gain over A 4.9x, B 4.9x, C 4.9x, D 4.9x, E 4.9x, F 4.9x, G 4.9x, H 4.9x.
  - If no job may be refused or dropped before its time is over: **A**. Gain over B 1.00x.
- rate: fewer jobs than can be done; use: the longest waits of the answers in time, in the model: **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.00x, F 1.00x, G 1.00x, H 1.00x, I 2.2x.
- rate: a little more jobs than can be done all the time, or short bursts of many; use: the longest waits of the answers in time, in the model: **E** (`flycast-198`). Gain over A 3.0-3.2x, B 3.1-3.4x, C 1.26-1.40x, D 3.0-3.2x, F 3.0-3.2x, G 3.1-3.3x, H 3.1-3.2x, I 1.18-2.9x.
  - If no job may be refused or dropped before its time is over: **A**. Gain over B 1.04x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The model has 4 workers. A refusal costs nothing in it, and refused callers do not come back.
- The limit must follow from the time: waiting jobs times the time for a job, divided by the workers, must stay well below the patience of the callers.
- The waits count only jobs that were answered in time. Under overload some rules answer few jobs in time, so compare the share of failed jobs first.
- Not exactly the same result: within the choice of the jobs that fail; every rule lets other jobs fail.
