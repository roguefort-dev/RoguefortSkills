# Calls through slots that may be empty

Problem: Hand each item to the function of its port through a function pointer; some ports may have no function.

Search words: null object, dispatch table, vtable, indirect call, driver

## Versions

- **A**: before each call the port number is compared with the number of ports and the pointer with null
- **B** `curl-117`: the table has a place for every number that the type of the port can hold, so only the pointer is tested
- **C** `dolphin-304`: the same table, and empty places hold a function that does nothing: no test
- **D** `mesen2-123`: as A, and a flag beside the pointer says that the function only does a simple step, which the caller then does itself
- **E** `mesen2-123` + `dolphin-304`: the flag of D and the full table with a function that does nothing

## Go straight to

- order: all items to one port; use: its function only does a simple step: **D** (`mesen2-123`). Gain over A 2.3-2.4x, B 1.93-2.0x, C 2.4-3.5x, E 1.04-1.10x.
- order: all items to one port; use: its function does more:
  - Compiled for plain x86-64: **D** (`mesen2-123`). Gain over A 1.43x, B 1.28x, C 1.56x, E 1.55x.
  - Compiled with AVX-512 allowed: **E** (`mesen2-123` + `dolphin-304`). Gain over A 1.57x, B 1.29x, C 1.57x, D 1.14x.
- order: ports in random order; hits: all have a function: **D** (`mesen2-123`). Gain over A 1.07-1.14x, B 1.49-1.53x, C 1.04-1.06x, E 1.00x.
- order: ports in random order; hits: one in four has none: **A**. Gain over B 1.04x, C 0.98x, D 0.98x, E 0.97-0.98x.
- order: all items to one port; hits: it has no function: **A**. Gain over B 1.00x, C 4.9x, D 1.49x, E 3.0-4.4x.
- Anything else: **D** (`mesen2-123`), the best over all measured cases without special needs. Gain over A 0.67-2.4x. Slower than A in "one port without a driver" (compiled for plain x86-64).

## Notes

- See the path `commands-with-something-to-release` if a list of commands is walked and only a few kinds have something to do.
- Half of the functions were the simple step, so in random order the flag saves half of the calls but is itself hard to predict.
- B, C and E are safe only if no port number can be larger than the table.
- The flag must change together with the function.
