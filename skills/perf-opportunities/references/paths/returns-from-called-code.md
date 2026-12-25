# Returns from called code

Problem: Come back from a called function in generated machine code.

Search words: return address, return stack, branch prediction

## Versions

- **A**: the return address is popped into a register and jumped to
- **B** `dolphin-145`: a RET that belongs to the CALL

## Go straight to

- shape: the function is called from a single place: **A**. Gain over B 1.40x.
- shape: the function is called from several places in turn: **B** (`dolphin-145`). Gain over A 1.08-1.38x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Every RET needs its CALL; a guest that changes its return address needs a check before the RET.
