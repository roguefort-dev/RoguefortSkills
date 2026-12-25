# Filter in the frequency domain

Problem: A signal too long for one workgroup is filtered on the device: transform, product with the filter, transform back.

Search words: fft convolution, fast convolution, spectrum

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: both dispatches of the forward transform, a dispatch for the product, both dispatches of the inverse one
- **B** `kfr-002`: the product is done in the first dispatch of the inverse transform
- **C** `vkfft-030` + `kfr-002`: the last forward pass, the product and the first inverse pass share one dispatch

## Go straight to

- size: too long for the shared memory of a group (2^16 items or more): **C** (`vkfft-030` + `kfr-002`). Gain over A 1.34-1.40x, B 1.24-1.35x.

## Notes

- See the path `filter-in-the-frequency-domain-in-one-group` if a transform fits into the shared memory of a group.
- Not exactly the same result: within rounding.
