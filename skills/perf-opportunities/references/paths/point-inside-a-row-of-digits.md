# Point inside a row of digits

Problem: Make a decimal text from 16 digits and the place of the point, with zeros in front or behind where they are needed.

Search words: dtoa, float to string, fixed notation, store forwarding

## Versions

- **A**: a loop writes byte by byte and tests at each step for the place of the point
- **B**: the digits before and behind the point are copied as two pieces of varying length
- **C** `yyjson-034`: the area is filled with "0", all digits are written, a fixed block behind the point is moved by one, then the point is stored
- **D** `simdutf-031`: the same, but the digits behind the point are shifted out of the two 8-byte registers that hold all 16, not loaded from the text again

## Go straight to

- shape: the point always behind the first digit; use: the digits are made from a number right before: **A**. Gain over B 1.04-1.21x, C 0.99-1.13x, D 1.06-1.11x.
- shape: the point at any place; use: the digits are made from a number right before: **C** (`yyjson-034`). Gain over A 1.27-1.87x, B 1.77-2.6x, D 0.95-1.26x.
- shape: the point at any place, or always behind the first digit; use: the 16 digits stand ready in memory or in a register: **D** (`simdutf-031`). Gain over A 1.23-4.7x, B 2.4-6.1x, C 0.93-2.7x.
- Anything else: **D** (`simdutf-031`), the best over all measured cases without special needs. Gain over A 0.90-4.7x.

## Notes

- See the path `digits-of-a-16-digit-number` for the digits themselves.
- See the path `text-of-a-number-with-few-decimals` if a float with at most 6 decimals is written.
- C and D always write 40 bytes, more than the text has. The output needs this room, counted from the start of the text.
- With ready digits, C and D are equal if the point stands in front of them; with all places mixed, C was a little faster on 16 texts and clearly slower on 2,048.
- Measured with at most five zeros in front or behind. For a larger exponent another notation is needed.
