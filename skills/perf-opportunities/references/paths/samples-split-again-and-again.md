# Samples split again and again

Problem: The same set of samples is priced again and again for splits, so work done once before can be left out of the count.

Search words: decision tree, rate-distortion

## Versions

- **A** `libjxl-014`: every sample is counted by value, then a sweep over the thresholds
- **B** `libjxl-014` + `faiss-019`: equal samples were joined once, with a number of copies; the count adds that number

## Go straight to

- hits: most samples are different: **A** (`libjxl-014`). Gain over B 0.98-1.09x.
- hits: most samples have equals: **B** (`libjxl-014` + `faiss-019`). Gain over A 2.4-21x.
- Anything else: **B** (`libjxl-014` + `faiss-019`), the best over all measured cases without special needs. Gain over A 0.91-21x.

## Notes

- See the path `question-that-splits-samples-best` if each set of samples is split only once.
- The joining itself is not in the time. It pays only if the samples are used several times afterwards.
