# Wide result of a helper

Problem: A helper returns a value of 16 bytes to generated code.

Search words: calling convention, xmm, abi

## Versions

- **A**: the helper writes the value to a place whose address it was given; the caller loads it from there
- **B** `pcsx2-240`: the helper leaves the value in a vector register

## Go straight to

- size: any: **B** (`pcsx2-240`). Gain over A 2.0x.

## Notes

- Both sides must agree on it: in C and C++ the usual Windows convention returns a structure of 16 bytes by address; a vector type or `__vectorcall` returns it in a register.
