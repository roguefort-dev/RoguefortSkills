# Variable of each thread

Problem: Read and change a variable of which each thread has its own copy.

Search words: tls, base pointer, cached, local copy

## Versions

- **A**: the system is asked for the address at each use, with the number of the slot
- **B** `pcsx2-039`: the variable is declared as local to the thread, so the compiler knows its place

## Go straight to

- size: any: **B** (`pcsx2-039`). Gain over A 2.0x.

## Notes

- Measured in one program file on Windows. In a library that is loaded later the second form can also need a call.
