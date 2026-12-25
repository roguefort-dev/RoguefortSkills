# Register picked by its number

Problem: Read or write the field that a small number names, some of them through a mask; some numbers name nothing.

Search words: register file, mmio, emulation

## Versions

- **A**: a function with a switch over the number
- **B** `duckstation-278`: a function that finds place and mask of the field in a table under the number. Not if reading or writing a register does more than touch its field.
- **C**: a table of functions for the valid numbers, behind a test of the range
- **D** `pcsx2-043`: a table of functions for all numbers; the empty ones get a function that gives nothing
- **E**: the switch is built into the loop. Not if the access has to be a function that is called.
- **F** `duckstation-278`: the table of places and masks is built into the loop. Not if the access has to be a function that is called. Not if reading or writing a register does more than touch its field.

## Go straight to

- use: reading: **F** (`duckstation-278`). Gain over A 3.9-14x, B 1.44-2.6x, C 3.5-13x, D 3.5-12x, E 3.3-12x.
  - If the access has to be a function that is called: **B** (`duckstation-278`). Gain over A 1.58-6.3x, C 2.0-5.7x, D 1.54-5.8x.
    - If reading or writing a register does more than touch its field: **A**. Gain over C 0.90-1.27x, D 0.89-0.97x. Slower than D in "reads, all registers, any order" (compiled with AVX-512).
- use: writing: **B** (`duckstation-278`). Gain over A 1.27-5.9x.
  - If reading or writing a register does more than touch its field: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Between two calls the fields changed, within a loop they did not when they were read.
- D gained up to a third over C if one register was asked for most of the time and the build had all instructions, otherwise nothing.
- Writing was timed with called functions only.
- For C the valid numbers were given new numbers without gaps beforehand.
