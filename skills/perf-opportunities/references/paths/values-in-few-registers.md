# Values in few registers

Problem: Turn straight code into code for few registers: when none is free, choose the value that leaves its register.

Search words: spill, belady, linear scan, furthest next use

## Versions

- **A**: the register that was filled first; its value is stored if memory has no copy yet, even if nobody needs it any more
- **B** `luajit-031`: the same, but a constant is never stored; it is made again
- **C** `ppsspp-130`: registers of values that are not needed any more are free; else the one filled first
- **D** `ppsspp-130` + `dolphin-066`: free ones first, then the value whose last use is latest
- **E** `ppsspp-130` + `dolphin-330`: free ones first, then a score: a value without a copy in memory costs more, and one that is used within the next 64 instructions too
- **F** `ppsspp-130` + `dolphin-066`: free ones first, then the value whose next use is furthest away
- **G** `ppsspp-130` + `dolphin-330` + `luajit-031`: the score, and constants are made again
- **H** `ppsspp-130` + `dolphin-066` + `luajit-031`: the furthest next use, and constants are made again

## Go straight to

- size: 64 instructions, 8 registers; use: the code made should be cheap (fewest units): **G** (`ppsspp-130` + `dolphin-330` + `luajit-031`). Gain over A 3.9x, B 3.0x, C 1.67x, D 1.52x, E 1.29x, F 1.30x, H 1.06x.
- size: 64 instructions, 16 registers or more; use: the code made should be cheap (fewest units): **C** (`ppsspp-130`). Gain over A 2.6-4.1x, B 2.1-3.2x, D 1.00x, E 1.00x, F 1.00x, G 1.00x, H 1.00x.
- size: 2,000 instructions; use: the code made should be cheap (fewest units): **H** (`ppsspp-130` + `dolphin-066` + `luajit-031`). Gain over A 3.1-3.7x, B 2.4-2.8x, C 1.81-2.0x, D 1.73-1.88x, E 1.53-1.87x, F 1.34-1.52x, G 0.98-1.13x.
- size: any; use: the pass itself should be fast: **C** (`ppsspp-130`). Gain over A 1.20-2.4x, B 1.28-2.4x, D 0.90-1.01x, E 0.99-1.56x, F 0.86-1.08x, G 1.04-1.72x, H 0.87-1.03x. Slower than D in "2000 instructions, 32 registers: ns per instruction for the pass" (compiled with AVX-512), F in "2000 instructions, 32 registers: ns per instruction for the pass" (compiled with AVX-512), H in "2000 instructions, 32 registers: ns per instruction for the pass" (compiled for plain x86-64).

## Notes

- See the path `values-stored-until-the-rest-fits` if the values to be stored are chosen for the whole program before registers are given out.
- See the path `registers-needed-by-straight-code` if the question is how many registers would be enough.
- Loads and stores were counted. The cost of the code is a model: 3 units for a load, 1 for a store, 1 for a constant made again. The code that was made was not timed.
- All but the first two need the last or the next use of each value, found by one walk from the end to the front. It is in the time of the pass.
- This holds for code without branches.
- Not exactly the same result: within the number of loads and stores in the code that is made; that code gives the same results.
