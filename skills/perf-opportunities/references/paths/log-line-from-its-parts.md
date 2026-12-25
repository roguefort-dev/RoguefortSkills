# Log line from its parts

Problem: Write a line of a log from time, level, path, status, size and duration.

Search words: format string, itoa, timestamp, json

## Versions

- **A**: a layout is read to format the time, each part becomes a text, the texts are joined
- **B** `ares-096`: the same, with the date worked out by a formula for a year that begins in March
- **C**: the format function of the library writes into the output
- **D** `sqlite-124` + `folly-040` + `ares-096`: code made for this one layout, two digits at a time; the parts are still texts of their own
- **E** `varnish-054` + `haproxy-099`: all parts are written directly into the output buffer
- **F** `varnish-054` + `haproxy-099` + `ares-096`: the same, with the year that begins in March
- **G** `varnish-054` + `haproxy-099` + `ares-096` + `fmt-079`: the same, and hour, minute and second are split with one multiplication
- **H** `varnish-054` + `haproxy-099` + `ares-096` + `nginx-068`: directly into the output, and the text of the time is kept until the second changes

## Go straight to

- order: many lines within the same second: **H** (`varnish-054` + `haproxy-099` + `ares-096` + `nginx-068`). Gain over A 24-26x, B 20x, C 5.7x, D 4.8x, E 1.57-1.60x, F 1.29x, G 1.28-1.29x.
- order: each line has another second: **F** (`varnish-054` + `haproxy-099` + `ares-096`). Gain over A 19x, B 15-16x, C 5.1x, D 3.7x, E 1.34-1.37x, G 0.99-1.00x, H 0.97-0.98x.
- Anything else: **H** (`varnish-054` + `haproxy-099` + `ares-096` + `nginx-068`), the best over all measured cases without special needs. Gain over A 20-26x.

## Notes

- See the path `time-of-a-log-line` if only the date and time are written.
- See the path `line-of-texts-and-numbers` if the line holds no time.
- D to H write the year with exactly four digits: they need years up to 9999.
