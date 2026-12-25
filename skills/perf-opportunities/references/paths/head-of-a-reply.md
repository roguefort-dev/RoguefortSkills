# Head of a reply

Problem: Write the head of an HTTP reply: status, server, date, content type, length and a few more lines.

Search words: template, precompute, format

## Versions

- **A**: a new text for each line, then all lines are joined and copied into the output
- **B** `aeron-047`: one format call that writes straight into the output
- **C** `aeron-047`: the parts are appended to the output one by one; the digits come from divisions by powers of ten
- **D** `aeron-047` + `ripgrep-033`: the same, with the digits written from the last one into a small array
- **E** `aeron-047` + `ripgrep-033` + `mesen2-001`: and the whole status line comes from a table by the code
- **F** `aeron-047` + `ripgrep-033` + `mesen2-001` + `rocksdb-088`: and the lines that depend only on the settings are made when the settings change
- **G** `aeron-047` + `ripgrep-033` + `envoy-083`: one ready text for each pair of status and content type, up to the length; the date is written over its place
- **H** `aeron-047` + `ripgrep-033` + `envoy-083` + `fmt-020`: the same, and the digits come from a table of 10,000 ready pieces; each store is 4 bytes wide, also for fewer digits

## Go straight to

- size: any: **H** (`aeron-047` + `ripgrep-033` + `envoy-083` + `fmt-020`). Gain over A 29-37x, B 5.1-6.3x, C 1.91-2.9x, D 1.71-2.5x, E 1.34-1.61x, F 1.34-1.60x, G 1.18-1.30x.

## Notes

- See the path `date-in-each-response` for the text of the date.
- The ready texts have to be made again when a setting changes. A code or a type without a ready text must take the general way.
- In G and H the date must always have the same length.
- Names and values that come from outside must be free of line breaks in every version.
- In H the output needs room for up to 3 bytes more than the text.
