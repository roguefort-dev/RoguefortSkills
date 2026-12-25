# Zeros behind the last digit of a text

Problem: Write a number of 16 digits as text without the zeros at its end.

Search words: float to string, itoa, swar, decimal, bcd

## Versions

- **A**: a loop from the back, one byte at a time
- **B** `yyjson-014`: the digits are written in pairs; pairs that are zero are passed over, and a table of 100 entries gives the zeros of the last other pair
- **C** `haproxy-086`: the last eight bytes as one word, XOR with eight times "0", leading zero bits counted; then the first eight bytes
- **D**: all 16 bytes compared with "0" by one vector instruction (SSE2); the highest bit of the mask that is not set gives the end

## Go straight to

- size: any: **D**. Gain over A 1.39-3.0x, B 1.03-2.5x, C 1.35-2.6x.

## Notes

- See the path `zeros-at-the-end-of-a-number` if the number itself is needed without its zeros.
- See the path `text-of-a-number-with-few-decimals` if the whole text is still to be made from a float with at most 6 decimals.
- Writing the digits is in all times and is their larger part in D.
- The number zero keeps no digit in any version: treat it before.
