# Transform of awkward length on the device

Problem: A graphics processor computes many Fourier transforms whose length is a prime number of about 500 to 2,000.

Search words: bluestein, rader, chirp, fft, zero padding

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A** `kfr-003`: a convolution with a chirp in five dispatches: times chirp and padded, forward transform, product, transform back, times chirp and cropped
- **B** `kfr-003` + `vkfft-030` + `ncnnvk-042`: the same in one kernel: the zeros are made in shared memory, which holds the points from the load to the store
- **C** `liquiddsp-011` + `vkfft-030` + `ncnnvk-042`: one kernel; the points are put in the order of the powers of a primitive root, which makes a cyclic convolution, also padded to a power of two
- **D** `opencv-050`: the defining sum, with one row of factors and an index that wraps around

## Go straight to

- size: any: **B** (`kfr-003` + `vkfft-030` + `ncnnvk-042`). Gain over A 1.63-2.0x, C 1.14-1.25x, D 18x.

## Notes

- See the path `transform-whose-length-has-an-odd-factor` if the length has only small factors.
- See the path `dft-of-composite-size` if the length is a product of small numbers.
- See the path `small-transform-of-any-length` if a processor does a short one.
- The padded length must fit into shared memory. A longer transform needs several passes.
- Reduce the square of the index before taking sine and cosine of the chirp, or the result loses digits.
- C needs a prime length. A and B work for every length.
- Not exactly the same result: within rounding.
