# Many multiples of one point

Problem: Multiply one point of a curve by many secret numbers.

Search words: scalar multiplication, elliptic curve, comb, window

## Versions

- **A**: a doubling and an addition for each bit; a mask chooses between zero and the point
- **B**: windows of 4 bits: 4 doublings and one addition; the entry is read out of 16 with masks
- **C** `boringssl-036`: windows of 4 bits with signed digits: a table of 9 entries, and a mask for the sign
- **D** `boringssl-035`: a comb: 5 bits far apart choose one of 32 sums, one doubling and one addition for each step. Not if the point changes with each product, or for each few of them.
- **E** `boringssl-035` + `boringssl-037`: the comb with 5 bits; entries with scale one, so the addition is shorter. Not if the point changes with each product, or for each few of them.
- **F** `boringssl-035` + `boringssl-037` + `fmt-099`: the comb with 4 bits and scale one, the small table. Not if the point changes with each product, or for each few of them.
- **G** `boringssl-035` + `boringssl-037` + `fmt-099`: the comb with 6 bits and scale one, the large table. Not if the point changes with each product, or for each few of them.
- **H** `boringssl-035` + `boringssl-037`: the comb with 6 bits, but only the wanted entry is read: the cache shows the number. Its time depends on the input: not for secrets. Not if the point changes with each product, or for each few of them.
- **I** `libsodium-018` + `boringssl-037`: a row of 16 multiples for each of 63 digits; no doubling. Not if the point changes with each product, or for each few of them. Takes more memory.
- **J** `libsodium-018` + `boringssl-037`: a row of 16 for every second digit; 4 doublings in the middle serve the other half. Not if the point changes with each product, or for each few of them. Takes more memory.
- **K** `libsodium-018` + `boringssl-036` + `boringssl-037`: rows of 9 for every second digit, with signed digits. Not if the point changes with each product, or for each few of them. Takes more memory.

## Go straight to

- size: any; use: time of a product: **I** (`libsodium-018` + `boringssl-037`). Gain over A 5.3x, B 3.5x, C 3.5x, D 1.56-1.57x, E 1.37-1.45x, F 1.56-1.59x, G 1.27-1.41x, H 1.07-1.09x, J 1.05x, K 1.03-1.05x.
  - If the point changes with each product, or for each few of them: **B**. Gain over A 1.51-1.52x, C 1.01x.

## Notes

- See the path `table-of-one-base-with-scale-one` if the time to build the table counts.
- See the path `sum-of-multiples-of-points` if multiples of several points are added and the factors are public.
- See the path `coordinate-nobody-reads-in-doublings` if the windows are there already and the doublings between two additions are slow.
- The time to build the table is not in the time of a product.
- Every entry of a row must be read for each digit, else the cache shows the secret number.
- The addition must be right for any two points, also for zero and for equal ones. Special cases for them would show the number through the time.
- The digits must cover every bit that the number can have. The point can come out with another scale in each version: divide by it before points are compared or sent.
