# Effort for functions that get hot

Problem: Decide when a function gets good machine code, which is dear to make, instead of simple code.

Search words: tiering, tier up

## Versions

- **A**: good code is made for every function when the program is loaded
- **B**: only simple code, for ever
- **C** `melonds-057`: good code is made at the first call, while the caller waits
- **D**: good code is made by a helper thread after a fixed number of calls. Needs several free threads.
- **E** `dolphin-217`: good code is made after a fixed number of steps run in the function, by a helper thread. Needs several free threads.
- **F** `v8-198`: the number of steps to wait for grows with the size of the function. Needs several free threads.
- **G** `v8-198` + `luajit-118`: the same, and the wait is longer after good code that rested on a wrong guess. Needs several free threads.
- **H** `v8-198` + `luajit-118`: the wait doubles after each wrong guess and has a random part; after some of them the function keeps its simple code. Needs several free threads.
- **I** `v8-198` + `duckstation-091`: the same wait as F also after a wrong guess, and no good code any more after three of them. Needs several free threads.

## Go straight to

- size: a short run or a start with many functions (fewest million units): **E** (`dolphin-217`). Gain over A 6.5-38x, B 1.57-2.9x, C 4.6-27x, D 1.03-1.34x, F 0.95-1.09x.
  - On one thread: **B**. Gain over A 2.3-22x, C 1.62-15x.
- size: a long run; use: preparation of good code is dear (fewest million units): **F** (`v8-198`). Gain over A 1.13x, B 6.9x, C 1.12x, D 1.32x, E 1.01x.
  - On one thread: **A**. Gain over B 6.1x, C 0.99x.
- size: a long run; use: preparation of good code is cheap (fewest million units): **C** (`melonds-057`). Gain over A 1.00-1.82x, B 8.2-9.4x, D 1.80-2.2x, E 1.37-1.59x, F 1.37-1.63x, G 1.72x, H 1.95x, I 1.98x.
- size: a long run; use: guesses in good code can fail (fewest million units): **F** (`v8-198`). Gain over A 1.40x, B 3.5x, C 1.64x, D 1.27x, E 1.00x, G 1.06x, H 1.21x, I 1.22x.
  - On one thread: **A**. Gain over B 2.5x, C 1.17x.

## Notes

- See the path `run-small-instruction-set` for the ways to run a block without machine code.
- The values come from a counted model with assumed costs, not from a clock.
- G, H and I are there to make fewer wrong guesses; look at the time as well.
- In D to I a helper thread makes the good code, and simple code runs until it is ready.
