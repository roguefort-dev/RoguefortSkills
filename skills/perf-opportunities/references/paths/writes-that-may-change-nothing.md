# Writes that may change nothing

Problem: Writes mark elements as changed and a reader works on each marked one, but most writes bring the value that is there already.

Search words: dirty flag, change detection, redundant, emulation

## Versions

- **A** `pebble-041`: every write sets the bit of the element. Not if several readers look, each at times of its own.
- **B** `sqlite-157` + `pebble-041`: old and new value are compared, the bit is set only if they differ. Not if several readers look, each at times of its own.
- **C** `bevy-027`: every write stores the time of the change, and the newest one of the block
- **D** `sqlite-157` + `bevy-027`: old and new value are compared, the time is stored only if they differ

## Go straight to

- rate: most writes change nothing: **B** (`sqlite-157` + `pebble-041`). Gain over A 7.4-40x, C 8.0-38x, D 1.01-2.6x.
  - If several readers look, each at times of its own: **D** (`sqlite-157` + `bevy-027`). Gain over C 5.0-38x.

## Notes

- See the path `changes-since-the-last-look` for the choice between times, bits and lists when writes really change something.
- C and D: if the time has 32 bits, compare it by age and limit the age now and then, also for the newest time of a block.
- Not exactly the same result: within what is reported: B and D leave out elements whose value stayed the same.
