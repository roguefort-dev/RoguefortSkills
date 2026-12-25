# Stored reply that is checked again

Problem: A stored reply is a large body and a small record; when the server says "not changed", only the record gets new values.

Search words: http, revalidation, 304, etag, metadata

## Versions

- **A**: body and record written again into the same file. Not if a reader or a crash must never meet a half-written file.
- **B** `nginx-141`: body and record written to a new file, which is renamed over the old one
- **C** `bevy-083`: the record in a file of its own, only that file is written. Not if a reader or a crash must never meet a half-written file. Needs a storage order of its own.
- **D** `uv-093`: the record behind the body, only the record is written and the file cut to its new length. Not if a reader or a crash must never meet a half-written file.
- **E** `kafka-052`: the record in a slot of 512 bytes in front of the body, only the slot is written. Needs a storage order of its own. Not if a reader or a crash must never meet a half-written file.

## Go straight to

- size: any; use: refresh of the record: **E** (`kafka-052`). Gain over A 1.36-2.0x, B 10-13x, C 2.1-2.3x, D 1.23-1.51x.
  - If the storage order is given: **D** (`uv-093`). Gain over A 0.90-1.56x, B 8.0-10x.
    - If a reader or a crash must never meet a half-written file: **B** (`nginx-141`).
- size: any; use: bytes written count (fewest KB a reply): **D** (`uv-093`). Gain over A 16-3804x, B 16-3804x, C 1.00x, E 1.86x.
  - If a reader or a crash must never meet a half-written file: **B** (`nginx-141`).

## Notes

- Give the record a checksum, so that a half-written one is noticed and the reply is fetched again.
- With the slot in front, a record that outgrows it needs another way.
- Reading a reply back takes longer if the record has a file of its own (C), above all with small bodies; the others are alike.
- Measured without a flush to the disk. To be safe in a crash, B must flush the new file before it is renamed.
