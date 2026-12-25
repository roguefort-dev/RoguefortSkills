# Integer to all lanes in generated code

Problem: Generated code brings a number from an integer register into all lanes of a vector register.

Search words: broadcast, movd, splat, vpbroadcast

## Versions

- **A**: a store to memory, a load into the vector register, a shuffle
- **B** `pcsx2-248`: movd straight into the vector register, then a shuffle

## Go straight to

- size: any: **B** (`pcsx2-248`). Gain over A 1.25-1.40x.
