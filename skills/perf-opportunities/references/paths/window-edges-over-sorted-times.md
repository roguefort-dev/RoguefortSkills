# Window edges over sorted times

Problem: Find both edges of a sliding time window in a sorted list of times, for many output points.

## Versions

- **A**: a binary search in everything behind the last edge
- **B** `tigerbeetle-016` + `haproxy-003`: a cursor that steps forward
- **C** `victoriametrics-005`: a search around the place that the last step predicts
- **D** `pebble-012`: the next entry tested, then a search
- **E** `croaring-003`: doubled steps from the last edge
- **F** `victoriametrics-005` + `croaring-003`: the predicted place, then doubled steps

## Go straight to

- size: up to about 5 samples for each step: **B** (`tigerbeetle-016` + `haproxy-003`). Gain over A 3.5-27x, C 1.79-4.2x, D 0.83-28x, E 0.77-2.3x, F 1.47-4.0x. Slower than D in "bursts, 5 samples per step, 1 series" (compiled with AVX-512), E in "bursts, 5 samples per step, 1 series" (compiled with AVX-512).
- size: about 40 samples for each step; shape: samples in bursts: **E** (`croaring-003`). Gain over A 2.0-3.6x, B 1.75-3.1x, C 1.76-3.2x, D 1.09-2.4x, F 1.49-1.74x.
- size: about 40 samples or more for each step; shape: samples spread evenly: **F** (`victoriametrics-005` + `croaring-003`). Gain over A 1.16-6.6x, B 3.4-17x, C 1.05-1.78x, D 1.18-6.9x, E 1.30-3.5x.
- size: about 1,000 samples for each step; shape: samples in bursts: **F** (`victoriametrics-005` + `croaring-003`). Gain over A 0.86-2.3x, B 2.2-13x, C 0.98-1.61x, D 0.83-2.3x, E 1.07-1.65x. Slower than A in "bursts, 1000 samples per step, 1 series" (compiled with AVX-512), D in "bursts, 1000 samples per step, 1 series" (compiled with AVX-512).
- Anything else: **E** (`croaring-003`), the best over all measured cases without special needs.

## Notes

- See the path `rows-inside-time-window` if each row has a window of its own.
- See the path `rising-keys-in-a-sorted-list` if the values to look up do not come at even steps.
- The output points must come in rising order: each search starts at the last edge.
