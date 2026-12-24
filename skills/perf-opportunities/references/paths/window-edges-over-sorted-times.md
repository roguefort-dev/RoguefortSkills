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

- up to about 5 samples for each step: **B** (`tigerbeetle-016` + `haproxy-003`). Faster than A 3.5-27x, C 1.79-4.2x, D 0.83-28x, E 0.76-2.3x, F 1.47-4.0x. Slower in some cases than D (most in "bursts, 5 samples per step, 1 series", all instructions), E (most in "bursts, 5 samples per step, 1 series", all instructions).
- 40 samples or more for each step, samples spread evenly: **F** (`victoriametrics-005` + `croaring-003`). Faster than A 1.16-6.6x, B 3.4-17x, C 1.05-1.78x, D 1.18-6.9x, E 1.3-3.5x.
- 40 samples or more for each step, samples in bursts: **E** (`croaring-003`). Faster than A 2.0-3.6x, B 1.75-3.1x, C 1.76-3.2x, D 1.09-2.4x, F 1.49-1.74x.

## Notes

- One window for each output point, with many samples between two points. If each row has a window of its own, use the path `rows-inside-time-window`.
