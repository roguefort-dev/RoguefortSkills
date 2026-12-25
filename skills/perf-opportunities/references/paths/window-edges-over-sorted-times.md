# Window edges over sorted times

Problem: Find both edges of a sliding time window in a sorted list of times, for many output points.

Search words: two pointers, sliding window, promql, range query, cursor

## Versions

- **A**: a binary search in everything behind the last edge
- **B** `tigerbeetle-016` + `haproxy-003`: a cursor that steps forward
- **C** `victoriametrics-005`: a search around the place that the last step predicts
- **D** `pebble-012`: the next entry tested, then a search
- **E** `croaring-003`: doubled steps from the last edge
- **F** `victoriametrics-005` + `croaring-003`: the predicted place, then doubled steps

## Go straight to

- size: up to about 5 samples for each step: **B** (`tigerbeetle-016` + `haproxy-003`). Gain over A 3.5-27x, C 1.73-4.2x, D 0.81-28x, E 0.73-2.3x, F 1.49-3.1x. Slower than D in "bursts, 5 samples per step, 1 series" (compiled with AVX-512), E in "bursts, 5 samples per step, 1 series" (compiled with AVX-512).
- size: about 40 samples for each step; shape: samples in bursts: **E** (`croaring-003`). Gain over A 2.0-3.4x, B 1.74-3.1x, C 1.79-3.1x, D 1.09-2.2x, F 1.38-1.76x.
- size: about 40 samples or more for each step; shape: samples spread evenly: **F** (`victoriametrics-005` + `croaring-003`). Gain over A 1.18-6.1x, B 3.6-17x, C 1.17-1.84x, D 1.19-6.1x, E 1.15-3.5x.
- size: about 1,000 samples for each step; shape: samples in bursts: **F** (`victoriametrics-005` + `croaring-003`). Gain over A 1.10-2.2x, B 4.1-16x, C 1.24-1.61x, D 1.03-1.89x, E 0.99-1.29x.
- Anything else: **E** (`croaring-003`), the best over all measured cases without special needs. Gain over A 0.88-17x. Slower than A in "bursts, 1000 samples per step, 1 series" (compiled with AVX-512).

## Notes

- See the path `rows-inside-time-window` if each row has a window of its own.
- See the path `rising-keys-in-a-sorted-list` if the values to look up do not come at even steps.
- The output points must come in rising order: each search starts at the last edge.
