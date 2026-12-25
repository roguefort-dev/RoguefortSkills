# Transform modulo a small prime

Problem: A number transform of 256 values modulo a small prime (3,329) in passes of products, sums and differences.

Search words: ntt, barrett, butterfly, kyber, modular

## Versions

- **A**: loops of any length; each product is reduced fully, each sum and difference is brought back below the prime by choosing one of two results with a mask
- **B**: as A, the mask hidden from the compiler
- **C** `boringssl-040`: the prime is added back under a mask instead of choosing
- **D** `boringssl-040` + `boringssl-067`: as C, the passes written out one by one, so that each inner loop has a constant length
- **E** `boringssl-040` + `boringssl-067` + `jpegturbo-041`: as D, the reciprocal is multiplied into each factor before, so that 16 bits are enough
- **F** `boringssl-067` + `boringssl-054`: constant lengths, a 64-bit reciprocal; sums and differences may grow and are reduced once at the end
- **G** `jpegturbo-041` + `h2o-075`: loops of any length, the reciprocal in each factor, values may grow
- **H** `boringssl-067` + `jpegturbo-041` + `h2o-075`: the same with constant lengths
- **I** `golang-108` + `boringssl-054`: factors scaled by 2^16, signed values that may grow, loops of any length
- **J** `golang-108` + `boringssl-054` + `boringssl-067`: the same with constant lengths
- **K** `golang-108` + `boringssl-054` + `cmsisdsp-037`: the same with 8 butterflies in SSE2 lanes, also in the passes with short blocks

## Go straight to

- size: any: **K** (`golang-108` + `boringssl-054` + `cmsisdsp-037`). Gain over A 7.1-9.2x, B 30-42x, C 7.9-8.2x, D 5.1-7.1x, E 3.3-4.2x, F 1.73-5.2x, G 3.6-3.8x, H 2.4-3.1x, I 4.2-5.8x, J 1.06-2.7x.

## Notes

- See the path `differences-in-loose-words` if the numbers are long and lie in several words.
- See the path `chain-of-loose-differences` if a chain of sums and differences of long numbers is worked out.
- See the path `sum-of-loose-differences` if differences of long numbers are added up.
- See the path `power-modulo-a-long-number` if the modulus has several words.
- See the path `sum-of-products-modulo-a-prime` if products of two lists are added up.
- See the path `sum-of-products-of-polynomials` if products of polynomials are added up.
- The inputs must be below the prime, and the growth must fit into 16 bits for your prime and number of passes: work out the bound anew for another prime.
- For secret values look at the machine code: a compiler may turn the masks into a branch.
