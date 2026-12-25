# Records of a log in memory

Problem: Read a log in shared memory and count the values of one tag out of six.

Search words: ring buffer, zero-copy

## Versions

- **A**: for each record the state is asked under a lock, and the record is copied into a new string
- **B** `varnish-163`: the state is asked for each record; the record is read where it lies. Not if the writer can overwrite a record while it is read.
- **C** `varnish-163` + `varnish-172`: the state is asked once before the walk; the tag is compared first, and only a value that is new in the table is copied. Not if the writer can overwrite a record while it is read.

## Go straight to

- size: 20,000 records of 30 to 90 bytes: **C** (`varnish-163` + `varnish-172`). Gain over A 8.8-9.0x, B 7.1-7.4x.
  - If the writer can overwrite a record while it is read: **A**.

## Notes

- C sees only the records that were there when it asked.
- Test the tag before the rest of the record is checked or cut: 5 of 6 records end there.
