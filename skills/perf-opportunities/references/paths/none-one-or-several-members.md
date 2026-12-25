# None one or several members

Problem: Tell whether a 64-bit set has no member, one, or several.

Search words: popcount, bit trick, set bits, power of two

## Versions

- **A**: the members are counted with shifts, masks and a multiplication
- **B** `blake3-018`: a loop takes the lowest member away, at most twice
- **C** `blake3-018`: a test for zero, then x AND (x - 1) and a second test
- **D** `blake3-018`: the same two tests added up without a branch
- **E** `mgba-142`: the instruction that counts bits

## Go straight to

- size: any: **E** (`mgba-142`). Gain over A 1.00-8.4x, B 0.99-2.4x, C 0.99-1.32x, D 1.20-1.55x.

## Notes

- See the path `each-member-of-a-set-as-a-mask` if each member is visited.
- See the path `even-or-odd-number-of-bits` if only even or odd is asked.
- Compilers replace the count by shifts and masks with the instruction only if the target processor is known to have it.
