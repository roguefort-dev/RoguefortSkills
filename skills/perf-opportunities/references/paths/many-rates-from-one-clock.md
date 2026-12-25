# Many rates from one clock

Problem: Many voices each act at every p-th tick of a common clock, with p out of a table of 32 rates.

Search words: envelope, countdown, modulo, divider, synthesizer

## Versions

- **A**: each voice has a counter of its own, which is counted down at every tick
- **B** `snes9x-152`: one counter for all; a voice that asks takes the remainder of counter plus offset by its period
- **C**: at the start of a tick 32 counters give one word with a bit for each rate that fires; the voices test their bit
- **D** `mgba-181`: the same word is read from a table with an entry for each tick, until all rates repeat. Takes more memory.

## Go straight to

- rate: every voice asks at every tick: **A**. Gain over B 3.4-3.7x, C 1.12-1.83x, D 1.04-1.48x.
- rate: about 1 voice in 16 asks, the others are silent; size: about 64 voices: **D** (`mgba-181`). Gain over A 10-14x, B 2.3-3.0x, C 1.06-2.2x.
  - If memory is tight: **C**. Gain over A 6.2-9.6x, B 1.33-2.1x.
- rate: about 1 voice in 16 asks, the others are silent; size: about 500 voices:
  - Compiled for plain x86-64: **D** (`mgba-181`). Gain over A 14x, B 3.1x, C 1.37x.
    - If memory is tight: **C**. Gain over A 10x, B 2.3x.
  - Compiled with AVX-512 allowed: **C**. Gain over A 13x, B 3.0x, D 1.22x.
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.55-13x. Slower than A in "8 voices, all ask at every tick" (compiled for plain x86-64).

## Notes

- See the path `counters-that-seldom-reach-their-target` if the counters move by different steps, and hardly any reaches its end.
- C and D let a rate fire at the same ticks for all voices, and so does B with one offset for each rate. If each voice counts from its own start, take A, or give each voice an offset of its own in B; that was not measured.
- B: let the common counter begin again after a number of ticks that all periods divide. If it simply overflows, the rates fire at wrong ticks from then on.
- The counters of A run for silent voices too. If a silent voice may stand still, leave it out of the loop.
- D needs as many entries as the ticks after which all rates repeat, here 30,720 words.
