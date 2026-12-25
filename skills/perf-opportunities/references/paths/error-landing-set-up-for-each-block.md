# Error landing set up for each block

Problem: Small blocks of work can meet a rare fatal error that ends them from deep inside.

Search words: exception, longjmp, trap, unwind

## Versions

- **A**: setjmp of the library before each block
- **B**: a few own instructions before each block save the registers that a call must keep, and the control words of the floating-point unit
- **C** `pcsx2-206`: the same without the control words
- **D**: the exceptions of the language, a guarded region for each block
- **E** `csound-101`: no landing for a block; the error goes to the one of the caller. Not if the caller has no place where such errors land, or the block must handle the error itself.

## Go straight to

- size: a block takes a few nanoseconds: **D**. Gain over A 1.70-1.73x, B 1.57-1.60x, C 1.14x, E 1.00x.
- size: a block takes longer: **A**. Gain over B 1.00-1.01x, C 1.00-1.01x, D 0.96-1.00x, E 0.96-1.00x.
- Anything else: **D**, the best over all measured cases without special needs. Gain over A 1.00-1.73x.

## Notes

- In A to C a jump back leaves the functions in between without their clean-up.
- In E the block must tell the caller what to clean up.
- In C the control words of the floating-point unit are not saved. A block that changes them must put them back.
