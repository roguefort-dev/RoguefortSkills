# One of two models that is read

Problem: A function fits two models to the same items (a scale, and two end points), and its caller reads only one of them.

Search words: dead code, specialization

## Versions

- **A**: both models are always worked out
- **B** `sqlite-044`: the caller says which model it reads, and only this one is worked out

## Go straight to

- size: any: **B** (`sqlite-044`). Gain over A 1.66-2.2x.

## Notes

- See the path `sums-with-weights-and-their-complements` if the question is how one model is fitted.
- Look at all callers: one that reads both models needs both.
