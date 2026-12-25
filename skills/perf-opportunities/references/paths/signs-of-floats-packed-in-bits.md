# Signs of floats packed in bits

Problem: Give floats their signs from packed bits, eight floats for each byte.

Search words: negate, conditional, branchless, xor

## Versions

- **A**: each float is tested and negated
- **B**: multiply by 1 or -1
- **C** `ffmpeg-115`: the bit is moved to the place of the sign and joined with exclusive or

## Go straight to

- size: any: **C** (`ffmpeg-115`). Gain over A 0.92-1.33x, B 1.09-1.38x.

## Notes

- See the path `signs-packed-in-bits` if the numbers are whole ones.
