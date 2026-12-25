# Dot product in generated code

Problem: Generated code multiplies four pairs of floats and adds the products.

Search words: dpps, horizontal add

## Versions

- **A**: one dpps. Not if a processor without SSE4.1 must run it.
- **B** `ppsspp-224`: mulps, then two shuffles and two additions

## Go straight to

- size: any: **B** (`ppsspp-224`). Gain over A 1.78-1.82x.

## Notes

- Both add the first two and the last two products and then the two sums. Another order of the additions can change the last bits.
