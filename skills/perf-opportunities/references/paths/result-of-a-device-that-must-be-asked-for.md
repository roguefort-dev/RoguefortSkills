# Result of a device that must be asked for

Problem: Wait for a result of a device that has to be asked whether it is ready.

Search words: fence, polling, backoff, gpu, busy-wait

## Versions

- **A**: it is asked again and again, and the time slice is given away in between
- **B**: it is asked again and again without a pause
- **C** `postgresql-156`: 16 quick questions, then sleeps that get longer
- **D** `haproxy-124`: the pause between two questions doubles up to 50 us, without sleeping
- **E** `abseil-114`: it is asked for as long as a sleep would cost, then sleeps follow
- **F** `duckstation-062`: one sleep until shortly before the expected end, then questions; the end is guessed from the last waits of the same source
- **G** `dolphin-102`: the thread sleeps until an event of the system wakes it. Not if the device cannot send an event.

## Go straight to

- use: processor time; size: waits of 1 to 20 us (fewest us of the model): **G** (`dolphin-102`). Gain over A 2.1-2.3x, B 2.1-2.2x, C 1.17x, D 3.1-3.3x, E 2.1-2.2x, F 2.1-2.2x.
  - If the device cannot send an event: **C** (`postgresql-156`). Gain over A 1.83-1.95x, B 1.78-1.90x, D 2.6-2.8x, E 1.78-1.90x, F 1.78-1.90x.
- use: processor time; size: waits of 50 us or more, or mixed ones (fewest us of the model): **G** (`dolphin-102`). Gain over A 105-4028x, B 105-4028x, C 4.3-94x, D 110-4034x, E 7.1-125x, F 11-326x.
  - If the device cannot send an event: **C** (`postgresql-156`). Gain over A 16-43x, B 16-43x, D 17-43x, E 1.31-2.3x, F 1.61-3.6x.
- use: how late the result is noticed (fewest us of the model): **B**. Gain over A 4.3-4.4x, C 607-3394x, D 68-367x, E 1.00-1303x, F 1.00-62400x, G 107x.
- use: number of questions (fewest looks): **G** (`dolphin-102`). Gain over A 20-36990x, B 210-406900x, C 18-111x, D 7.9-416x, E 210-1314x, F 210-30270x.
  - If the device cannot send an event: **C** (`postgresql-156`). Gain over A 1.14-334x, B 12-3676x, D 0.44-3.8x, E 12-51x, F 12-280x. Slower than D in "short waits, no pattern: looks per wait".

## Notes

- Nothing was timed: this is a model with assumed costs. A question takes 0.05 us, giving the time slice away 0.5, going to sleep and waking 5 of processor time and 55 to 105 of delay, an event 5 of processor time and 8 of delay.
- No version is best in both: B notices the end first and keeps a core busy; C, E and F save the processor and are late by a sleep.
- F needs waits of about equal length from each source. Without that it can sleep far past the end.
- Put a limit on the whole wait: a device that has failed never answers.
- The time slice is counted as if no other thread wants to run. If one does, A leaves the processor to it, and B and D do not.
