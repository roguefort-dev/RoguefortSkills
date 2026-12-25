# Product brought below a long modulus

Problem: Bring a number of up to 510 bits (a product) below 2^255 - 19.

Search words: modular reduction, reciprocal, barrett, field arithmetic

## Versions

- **A**: the modulus is shifted up and subtracted bit by bit wherever it fits. Its time depends on the input: not for secrets.
- **B** `boringssl-003`: the same, but it starts at the highest bit of the number. Its time depends on the input: not for secrets.
- **C** `fmt-050`: a stored reciprocal gives the quotient, one long product back, then a subtraction behind an if. Its time depends on the input: not for secrets.
- **D** `fmt-050` + `boringssl-040`: the same with the last subtraction under a mask
- **E** `libsodium-034`: the bits from 255 on, times 19, are added to the lower part, twice; an if at the end. Its time depends on the input: not for secrets.
- **F** `libsodium-034` + `boringssl-040`: the same with a mask at the end
- **G** `libsodium-034`: the first fold at bit 256 with the factor 38, which needs no shifts; an if at the end. Its time depends on the input: not for secrets.
- **H** `libsodium-034` + `boringssl-040`: the same with a mask at the end

## Go straight to

- size: any: **G** (`libsodium-034`). Gain over A 127-403x, B 127-410x, C 1.67-2.5x, D 2.0-3.4x, E 0.89-1.20x, F 1.41-1.54x, H 1.25-2.1x. Slower than E in "list of 1,024 products" (compiled with AVX-512).
  - If the input is secret: **F** (`libsodium-034` + `boringssl-040`). Gain over D 1.34-2.2x, H 0.82-1.36x. Slower than H in "chain: product with the last remainder, then its remainder" (compiled with AVX-512).

## Notes

- See the path `long-division-by-a-secret-number` if the divisor is not a fixed prime but any long number, and must stay secret.
- Folding (`libsodium-034`) needs a modulus just below a power of two; for any other one the stored reciprocal (`fmt-050`) is the way.
