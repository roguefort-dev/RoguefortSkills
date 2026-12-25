# Order of steps with few registers

Problem: Choose the order of the steps of a block of code, when results that find no register must be stored and loaded again.

Search words: instruction scheduling, register pressure, spill

## Versions

- **A**: the order in which they were written
- **B**: the step with the longest way to the end goes first
- **C** `duckstation-098`: built from the end: of all steps whose users are placed, the one that leaves the fewest results alive goes last; each choice looks through all steps
- **D** `duckstation-098`: the same, but a list holds the steps that are ready
- **E** `duckstation-098`: the longest way first, and if that needs too many registers, that order goes through D; the last order stays
- **F** `duckstation-098`: longest way, written order and D are each made from the start; the first that fits the registers is taken, else the one that needs the fewest
- **G** `mesa-083` + `duckstation-098`: all three are made, and a model of the machine picks the one with the fewest cycles

## Go straight to

- use: the speed of the finished code counts (fewest cycles): **G** (`mesa-083` + `duckstation-098`). Gain over A 1.00-3.6x, B 1.00-2.0x, C 1.04-7.2x, D 1.04-7.2x, E 1.00-3.7x, F 1.00-1.80x.
- use: as few results as possible must be alive at once (fewest results): **E** (`duckstation-098`). Gain over A 1.02-5.8x, B 2.7-7.9x, C 0.97-1.07x, D 0.97-1.07x, F 0.98-2.6x, G 1.02-4.2x.
- use: the time to find the order counts: **D** (`duckstation-098`). Gain over B 1.12-4.1x, C 3.0-6.6x, E 3.2-5.2x, F 1.54-5.2x, G 3.2-5.4x.

## Notes

- See the path `values-stored-until-the-rest-fits` if the order of the steps is settled, and values must be chosen that go to memory.
- Cycles and results are counted in a model, and G is chosen by the same model; only the time to find the order was measured. Assumed: one step starts in each cycle, a load takes 20 cycles, a sum 1, a product 4, and each result that finds no register costs 8 more.
- C and D give the same order.
- Not exactly the same result: within the order of the steps; every result is the same.
