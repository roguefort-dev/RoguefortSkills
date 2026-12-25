# Chain of squares modulo a prime

Problem: Square numbers of 255 bits modulo 2^255 - 19, many times in a row or for a list.

Search words: field arithmetic, elliptic curve

## Versions

- **A** `libsodium-034`: a product of the number with itself in four words of 64 bits, with a carry after each partial product; the upper half comes back times 38
- **B** `libsodium-034` + `dotnet-124`: four full words; each product of two different words is made once and doubled
- **C** `libsodium-034` + `boringssl-059`: five pieces of 51 bits, all products, carries only at the end
- **D** `libsodium-034` + `boringssl-059` + `dotnet-124`: five pieces of 51 bits; each product of two different pieces is made once with a doubled factor
- **E** `golang-108`: four words in scaled form (Montgomery), reduced by adding a multiple of the modulus

## Go straight to

- order: each square needs the one before: **A** (`libsodium-034`). Gain over B 1.15x, C 1.14-1.24x, D 0.92-1.04x, E 1.71-1.83x.
- order: a list of squares that do not need each other: **B** (`libsodium-034` + `dotnet-124`). Gain over A 0.97-1.27x, C 1.31-1.50x, D 1.01-1.15x, E 1.93-2.2x.
- Anything else: **A** (`libsodium-034`), the best over all measured cases without special needs.

## Notes

- See the path `products-modulo-a-prime-in-a-chain` if two different numbers are multiplied.
- See the path `chain-of-loose-differences` if numbers are subtracted, not squared.
- The forms hold the same value in different ways between the steps, some of them above the modulus: bring it into its one form before it is compared or sent.
- All versions take the same steps for every number, so they may be used for secrets.
- The scaled form is for a modulus that is not close to a power of two.
