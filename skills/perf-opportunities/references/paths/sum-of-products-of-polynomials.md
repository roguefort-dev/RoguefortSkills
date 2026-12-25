# Sum of products of polynomials

Problem: Add up products of polynomials with 256 coefficients modulo 3,329, as in a product of a matrix and a vector; one factor of each product is given in transformed form.

Search words: ntt, kyber, lazy reduction, ml-kem, modular

## Versions

- **A**: no transform: every coefficient is multiplied with every other one
- **B**: each product is made in transformed form and transformed back alone
- **C** `ffmpeg-283`: the products of a sum are added in transformed form, and the sum is transformed back once
- **D** `ffmpeg-283` + `h2o-075`: the same with one remainder for the whole sum; the odd coefficients of the given factors are multiplied by their constant once before
- **E** `ffmpeg-283` + `h2o-075` + `ffmpeg-111`: the same, and the sums inside the transforms get no remainder; only products do
- **F** `ffmpeg-283` + `h2o-075` + `ffmpeg-111` + `golang-108`: the same, and the factors of the transforms are stored in scaled form

## Go straight to

- size: any: **E** (`ffmpeg-283` + `h2o-075` + `ffmpeg-111`). Gain over A 7.2-22x, B 2.1-5.2x, C 1.20-2.5x, D 1.06-2.1x, F 0.92-1.01x.

## Notes

- See the path `transform-modulo-a-small-prime` if the transform itself is the question.
- See the path `sum-of-products-modulo-a-prime` if single numbers are multiplied.
- See the path `power-modulo-a-long-number` if the modulus has several words.
- The limits hold for this prime: at most 128 products in a sum before a remainder, and all sums inside the transform below 2^32. Work them out again for another one.
