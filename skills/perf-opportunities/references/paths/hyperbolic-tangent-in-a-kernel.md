# Hyperbolic tangent in a kernel

Problem: A kernel applies the hyperbolic tangent to vectors of four 32-bit floats, some of which are so large that the result is 1 or -1.

Search words: tanh, activation function, divergence, saturate

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: each component goes through branches: four ranges with a polynomial each, and the sign of the input from 9 on
- **B** `kfr-019`: the coefficients of the four ranges are picked with select, then one polynomial runs for the whole vector
- **C** `ncnnvk-011`: the input is clamped to -9 and 9, then one formula with e = exp(2x): (e - 1) / (e + 1)
- **D** `volk-002`: the input is clamped to -5 and 5, then a quotient of two short polynomials, and the result is clamped to -1 and 1. Not exact.
- **E** `ncnnvk-011`: the input is clamped to -9 and 9, then the built-in tanh

## Go straight to

- size: any: **C** (`ncnnvk-011`). Gain over A 4.8x, B 6.1x, D 1.52x, E 2.2x.

## Notes

- See the path `hyperbolic-sine-and-tangent` if the processor computes it.
- See the path `mish-in-a-kernel` if the function is Mish.
- One input in twenty lay far outside the middle.
- The built-in tanh of the tested driver gave NaN for large inputs. Clamp the input, as E does.
- Not exactly the same result: within a small absolute error: D is wrong by up to about 0.0001, and C loses digits of numbers near zero.
