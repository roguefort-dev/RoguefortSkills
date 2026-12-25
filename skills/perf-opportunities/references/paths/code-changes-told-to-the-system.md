# Code changes told to the system

Problem: Generated code was changed in several places; the system must be told so that no processor runs old instructions.

Search words: patch, barrier, icache flush

## Versions

- **A**: a call of the system after each change, for its bytes
- **B** `ppsspp-249`: one call after all changes, for the range that holds them all

## Go straight to

- size: any: **B** (`ppsspp-249`). Gain over A 1.21-8.8x.

## Notes

- See the path `patch-in-protected-code` if the code is also protected against writing.
- Measured on x86-64 under Windows with changes 512 bytes apart. With only two changes the times jumped so much between two runs that they show no clear gain.
- No thread may run the changed code before the call has been made.
- On x86-64 the processor itself keeps code and data in step, so a call does hardly more than enter the system. Where it walks over every line of the range, as on ARM, one call for a large range with few changes can cost more; that was not measured.
