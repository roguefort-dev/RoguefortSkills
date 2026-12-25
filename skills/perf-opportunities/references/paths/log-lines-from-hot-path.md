# Log lines from hot path

Problem: Write a line to the access log for each request.

Search words: buffered write, group commit

## Versions

- **A**: a general formatter makes the text, and each line is written to the file at once
- **B** `aeron-152`: the general formatter writes into one buffer that is used again; the file gets 100 lines at a time. Not if each line must be in the file before the request goes on.
- **C** `h2o-154`: digits, fixed parts and escapes are copied by hand; each line is written at once
- **D** `aeron-152` + `h2o-154`: copied by hand into one buffer; the file gets 100 lines at a time. Not if each line must be in the file before the request goes on.
- **E** `varnish-157`: the fields go as a binary record into a ring in memory, and no text is made. Not if the log must be a text file without a separate reader. Not if each line must be in the file before the request goes on.
- **F** `varnish-157` + `varnish-163`: binary records in a ring; a reader makes the text later and writes 100 lines at a time. Not if each line must be in the file before the request goes on.

## Go straight to

- size: any: **E** (`varnish-157`). Gain over A 272-755x, B 44-89x, C 178-519x, D 22-32x, F 23-34x.
  - If the log must be a text file without a separate reader: **D** (`aeron-152` + `h2o-154`). Gain over A 12-27x, B 1.97-2.9x, C 8.0-21x, F 0.95-1.06x.
    - If each line must be in the file before the request goes on: **C** (`h2o-154`). Gain over A 1.28-1.54x.

## Notes

- See the path `lines-of-a-log-in-a-buffer` if the text is cheap to make and only the writing costs.
- Lines that are still in memory are lost in a crash.
- A ring overwrites records that no reader has taken yet, unless the writer waits. The ring here has a single writer; several threads need a ring each or an atomic step to reserve their place.
- Not exactly the same result: within the time at which a line reaches the file.
