# Events wanted by a filter

Problem: Describe only those events that a filter of names, prefixes and patterns wants.

Search words: tracing, logging, lazy formatting, predicate, disabled

## Versions

- **A**: the full text of each event is made, then its name is matched
- **B**: each event is copied for the consumer, who matches the name and makes the text
- **C** `envoy-172`: the name is matched first, and the text is made only for wanted events
- **D** `envoy-172` + `envoy-171`: the same with cheap tests first: a table of first words, then prefixes; answers of the patterns are remembered
- **E** `aeron-151` + `h2o-153`: one bit for each kind of event, worked out when the filter is set. Not if new kinds of events can appear while the program runs.

## Go straight to

- use: filter and text together; size: a filter of one to four rules: **E** (`aeron-151` + `h2o-153`). Gain over A 10-11x, B 2.8-3.0x, C 1.07-1.34x, D 1.42-1.58x.
  - If new kinds of events can appear while the program runs: **C** (`envoy-172`). Gain over A 7.8-9.9x, B 2.2-2.6x, D 1.09-1.33x.
- use: filter and text together; size: a filter of ten rules or more: **E** (`aeron-151` + `h2o-153`). Gain over A 17-25x, B 3.9-10x, C 1.25-7.0x, D 1.10-1.74x.
  - If new kinds of events can appear while the program runs: **D** (`envoy-172` + `envoy-171`). Gain over A 13-16x, B 3.5-5.8x, C 1.13-4.0x.
- use: the decision alone; size: a filter of one to four rules: **E** (`aeron-151` + `h2o-153`). Gain over C 9.1-27x, D 32-34x.
  - If new kinds of events can appear while the program runs: **C** (`envoy-172`). Gain over D 1.24-3.6x.
- use: the decision alone; size: a filter of ten rules or more: **E** (`aeron-151` + `h2o-153`). Gain over C 12-269x, D 6.1-34x.
  - If new kinds of events can appear while the program runs: **D** (`envoy-172` + `envoy-171`). Gain over C 2.0-8.1x.
- Anything else: **D** (`envoy-172` + `envoy-171`), the best over all measured cases without special needs. Gain over A 6.6-16x.

## Notes

- Work out the bits of E again when the filter changes.
- The remembered answers of D must go when the filter changes.
