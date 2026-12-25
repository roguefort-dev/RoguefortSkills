# Text for a result code

Problem: Give the message that belongs to a result code.

Search words: string table

## Versions

- **A**: a new text is made at each call
- **B** `rocksdb-082`: a pointer to a fixed text of the program

## Go straight to

- size: any: **B** (`rocksdb-082`). Gain over A 23-31x.

## Notes

- See the path `texts-for-known-numbers` if there are hundreds of numbers that lie far apart.
- The caller must not change or free the text.
