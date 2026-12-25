# Certificates read into records

Problem: Read a certificate (nested elements with tag and length) and use some or all of its fields.

Search words: zero-copy, parsing, asn.1, der, x.509

## Versions

- **A**: a general tree with a copy of each element is built first, then the record is made from it
- **B** `envoy-061`: the tree holds only places in the input, then the record is made from it
- **C** `envoy-061`: no tree: a reader walks over the bytes and fills the record; each field lies in a block of memory of its own
- **D** `envoy-061`: no tree, fixed fields inside the record; the reader keeps the last decoded header for the next question
- **E** `envoy-061`: the same, and the reader decodes a header again when it is asked twice
- **F** `redis-049`: the bytes are checked once and copied as a whole; a field is found when it is asked for
- **G** `aeron-041`: checked once; the record holds only places in the received buffer. Not if the received buffer does not stay.

## Go straight to

- use: two fields are read: **G** (`aeron-041`). Gain over A 18-63x, B 13-45x, C 6.4-21x, D 4.2-12x, E 4.1-11x, F 1.29-1.86x.
  - If the received buffer does not stay: **F** (`redis-049`). Gain over A 14-35x, B 10-25x, C 5.0-11x, D 3.3-6.6x, E 3.2-6.2x.
- use: all fields are read: **G** (`aeron-041`). Gain over A 7.2-9.7x, B 5.3-7.3x, C 2.8-3.7x, D 2.0-2.4x, E 1.97-2.4x, F 1.10-1.24x.
  - If the received buffer does not stay: **F** (`redis-049`). Gain over A 6.5-7.9x, B 4.8-5.8x, C 2.6-3.0x, D 1.83-2.0x, E 1.77-1.94x.
- Anything else: **F** (`redis-049`), the best over all measured cases without special needs. Gain over A 6.5-35x.

## Notes

- F and G still check the whole structure at the start, so that all versions refuse the same input.
- A field that is asked for many times is found again each time in F: keep its place then.
- The small cache of the last header (D) cost more than it saved (`sqlite-138`).
- A and B call themselves for each level of nesting: limit the depth, or a hostile input runs the stack over.
- D and E have fixed places in the record: a field that is too long must be refused, or stored elsewhere.
