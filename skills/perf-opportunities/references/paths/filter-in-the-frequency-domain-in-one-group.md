# Filter in the frequency domain in one group

Problem: Many short signals are filtered on the device: transform, product with the filter, transform back; each transform fits into one workgroup.

Search words: fft convolution, fast convolution, spectrum

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: three dispatches: forward transform, product, inverse transform
- **B** `kfr-002`: two dispatches: the product is done when the inverse transform loads its input
- **C** `vkfft-030` + `kfr-002`: one dispatch does all three in shared memory

## Go straight to

- size: transforms that fit into the shared memory of a group (about 2^12 items): **C** (`vkfft-030` + `kfr-002`). Gain over A 1.66-3.0x, B 1.16-2.0x.

## Notes

- See the path `filter-in-the-frequency-domain` if a transform needs several dispatches.
- Not exactly the same result: within rounding.
