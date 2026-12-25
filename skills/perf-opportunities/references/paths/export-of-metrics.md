# Export of metrics

Problem: Write all metrics of a store as lines of text, again and again.

Search words: prometheus, exposition

## Versions

- **A**: all metrics are copied into a list, a text is made for each, and the texts are joined
- **B** `envoy-167`: a walk over the store under its lock; a text for each metric is added to one buffer that is large enough
- **C**: the walk writes names, labels and numbers straight into one buffer that is kept between exports; labels are escaped each time
- **D** `seastar-157`: name and escaped labels are made into one text when the metric is created; the walk copies it and writes the number
- **E** `seastar-157`: the same finished texts, but the metrics are copied into a list first
- **F** `seastar-157`: finished texts, and a metric whose value is still zero is left out. Not if every metric must have a line, also one that was never used.

## Go straight to

- hits: all metrics in use: **D** (`seastar-157`). Gain over A 22-53x, B 13-32x, C 1.90-2.1x, E 7.2-16x.
- hits: most metrics never used: **F** (`seastar-157`). Gain over A 302-304x, B 191-196x, C 13-14x, D 4.8-4.9x, E 84-88x.
  - If every metric must have a line, also one that was never used: **D** (`seastar-157`). Gain over A 61-63x, B 39-41x, C 2.7-2.9x, E 18x.
- Anything else: **D** (`seastar-157`), the best over all measured cases without special needs. Gain over A 22-63x.

## Notes

- B, C, D and F hold the lock of the store while the text is made. Take E if writers must not wait so long.
- The finished text must be made again if a label changes.
- F tests for the value zero: a metric that was used and is back at zero is left out too. Keep a flag if that matters.
- D, E and F keep the finished text of every metric beside its labels.
- Not exactly the same result: within the lines of metrics that were never used: F leaves them out.
