# Softmax of scores

Problem: Turn scores into shares that add up to 1: scale them, find the largest, take exponentials, divide by the sum.

Search words: neural network, normalize

## Versions

- **A**: a new array for each pass
- **B** `speexdsp-052`: one new block that is cut in two
- **C** `nginx-054` + `redis-084`: two arrays are kept between the calls. Takes more memory.
- **D** `opus-104`: the passes write into the array of the scores, which becomes the result. Not if the scores are still needed afterwards.
- **E** `speexdsp-052`: the same, and the scaling and the search for the largest are one loop. Not if the scores are still needed afterwards.

## Go straight to

- size: any: **E** (`speexdsp-052`). Gain over A 1.55-5.1x, B 1.57-3.6x, C 1.10-1.43x, D 1.06-1.10x.
  - If the scores are still needed afterwards: **C** (`nginx-054` + `redis-084`). Gain over A 1.42-4.0x, B 1.42-2.9x.
    - If memory is tight: **B** (`speexdsp-052`). Gain over A 0.99-1.46x.

## Notes

- The kept arrays of C belong to one thread, and a long list leaves large ones behind.
- The number of scores was a multiple of 8. Others need a last step that does not write behind the end.
- The exponential must have the same lanes in all versions, or the last bits differ.
