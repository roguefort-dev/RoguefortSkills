# Input that comes in pieces

Problem: Read records with a head and a short body from a source that delivers its bytes in pieces, whose borders can lie inside a record.

Search words: streaming, reassembly, parser

## Versions

- **A**: two small reads for each record, head and body, copied by the source
- **B**: reads of 4 KB into a buffer; the unfinished rest is moved to its front
- **C**: all pieces are joined in one buffer first
- **D**: the unfinished rest and the whole next piece are joined in a growing buffer; pieces without a rest are read in place
- **E** `mgba-101`: the source lends its pieces; a state machine reads them and never needs two bytes in a row
- **F** `mgba-101` + `uws-018`: the source lends its pieces; only a record that crosses a border is gathered in a small buffer

## Go straight to

- shape: pieces of about 50 bytes, not much longer than a record: **B**. Gain over A 1.56-2.5x, C 1.00-1.08x, D 1.32-1.44x, E 1.71-1.95x, F 1.34-1.50x.
- shape: pieces of 1,500 bytes or more: **D**. Gain over A 1.81-2.8x, B 0.95-1.15x, C 0.93-1.13x, E 1.27-1.99x, F 0.86-1.04x. Slower than F in "bodies of 0 to 200 bytes, about 64 KB, ns per record" (compiled with AVX-512).
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 1.56-2.7x.

## Notes

- A, B and F have buffers of a fixed size. A record that is longer than the buffer must be refused or handled apart.
- C needs room for the whole input and gives the first record only when the last piece is there.
- An input that ends inside a record needs a rule of its own: A can stop there without an error, the others find a rest that is left over.
- E suits work that takes one byte after the other. If the work needs the whole record in a row, take F.
