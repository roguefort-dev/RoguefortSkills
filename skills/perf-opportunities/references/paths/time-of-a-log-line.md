# Time of a log line

Problem: Write a point in time as text with date and time of day.

Search words: rfc 3339, strftime, iso 8601, civil date, format

## Versions

- **A**: a layout is read each time and the parts are written as it says
- **B** `ares-096`: the same, with the date worked out by a formula for a year that begins in March
- **C** `sqlite-124`: code made for this one layout
- **D** `sqlite-124` + `ares-096`: code for this layout, with the year that begins in March
- **E** `sqlite-124` + `ares-096` + `fmt-079`: the same, and hour, minute and second are split with one multiplication
- **F** `sqlite-124` + `ares-096` + `nginx-068`: the same as D, but the text is kept until the second changes, and only the milliseconds are written anew

## Go straight to

- order: many times within the same second: **F** (`sqlite-124` + `ares-096` + `nginx-068`). Gain over A 123-130x, B 91x, C 5.4-5.6x, D 3.2-3.3x, E 3.1-3.3x.
- order: each time has another second: **D** (`sqlite-124` + `ares-096`). Gain over A 37-38x, B 27-28x, C 1.52-1.71x, E 0.96-1.00x, F 0.93-1.00x.
- Anything else: **F** (`sqlite-124` + `ares-096` + `nginx-068`), the best over all measured cases without special needs. Gain over A 37-130x.

## Notes

- See the path `log-line-from-its-parts` if the time is one part of a whole line.
- C to F write the year with exactly four digits: they need years up to 9999.
