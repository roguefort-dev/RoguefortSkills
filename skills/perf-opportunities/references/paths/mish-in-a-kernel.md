# Mish in a kernel

Problem: A kernel applies the activation function Mish, x * tanh(ln(exp(x) + 1)), to vectors of four 32-bit floats.

Search words: softplus, divergence, overflow

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: each component goes through branches: the full formula in the middle, x itself above 20, x * tanh(exp(x)) below -20
- **B**: all three formulas are computed for the whole vector, and select picks one for each component
- **C** `ncnnvk-011`: the full formula for the whole vector, with the input of exp limited to 10
- **D** `filament-026`: the full formula for the whole vector, without a limit. Not if large inputs can occur.

## Go straight to

- hits: no input above 20 or below -20: **A**. Gain over C 1.02x, D 0.95x.
- hits: half of the inputs lie above 20 or below -20: **C** (`ncnnvk-011`). Gain over A 1.64x, B 1.92x.
- Anything else: **C** (`ncnnvk-011`), the best over all measured cases without special needs. Gain over A 0.99-1.64x.

## Notes

- See the path `hyperbolic-tangent-in-a-kernel` if only the tangent is needed.
- Without a limit exp overflows for large inputs, and the built-in tanh of the tested driver gave NaN for large ones.
- Not exactly the same result: within rounding; far below zero C and D give zero, where A and B give a tiny number.
