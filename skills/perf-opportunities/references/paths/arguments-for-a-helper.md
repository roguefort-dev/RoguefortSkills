# Arguments for a helper

Problem: Generated code hands a few arguments to a helper function.

Search words: calling convention, function call

## Versions

- **A**: the arguments are pushed on the stack and read from there by the helper
- **B** `pcsx2-187`: the arguments are put into the registers of the calling convention

## Go straight to

- size: any: **B** (`pcsx2-187`). Gain over A 1.20-1.21x.

## Notes

- Beyond the registers of the convention (four on Windows, six on Linux) further arguments go over the stack all the same.
