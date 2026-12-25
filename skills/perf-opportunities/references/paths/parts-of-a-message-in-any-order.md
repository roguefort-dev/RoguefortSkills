# Parts of a message in any order

Problem: Put the parts of a message together that arrive in any order and sometimes twice, and notice when it is complete.

Search words: reassembly, fragment, udp, packet

## Versions

- **A**: a mark for each byte; after each part all marks are read from the beginning
- **B**: the same marks, read in blocks of 256
- **C** `nginx-020`: the same marks, read on from where the last look stopped
- **D** `dav1d-076`: one bit for each byte, and the first gap is remembered
- **E** `aeron-011`: a sorted list of the ranges behind the first gap; only the end of the finished beginning is moved
- **F** `dav1d-076`: the bits, with new memory for each message
- **G** `boringssl-120` + `dav1d-076`: the parts wait in a list until as many bytes have arrived as the message has, then the bits
- **H** `boringssl-120` + `dav1d-076`: the same, with new memory for each message

## Go straight to

- size: messages of up to some ten thousand bytes; use: speed counts: **E** (`aeron-011`). Gain over A 15-141x, B 2.4-8.5x, C 9.9-16x, D 1.38-2.1x, F 1.77-3.6x, G 6.3-14x, H 6.6-14x.
- size: messages of about 100,000 bytes; order: parts nearly in order; use: speed counts: **E** (`aeron-011`). Gain over A 610-674x, B 24-33x, C 12-13x, D 1.81-2.0x, F 2.2-2.7x, G 7.3-8.1x, H 11-19x.
- size: messages of about 100,000 bytes; order: parts in any order; use: speed counts: **D** (`dav1d-076`). Gain over A 15-20x, B 2.2-2.5x, C 6.3-7.4x, E 1.20-1.33x, F 1.15-1.26x, G 3.8-4.9x, H 4.4-7.4x.
- use: the memory held for unfinished messages counts, as under an attack (fewest bytes): **G** (`boringssl-120` + `dav1d-076`). Gain over A 5.5-276x, B 5.5-276x, C 5.5-276x, D 3.1-155x, E 2.8-138x, F 3.1-155x, H 1.00x.
- Anything else: **E** (`aeron-011`), the best over all measured cases without special needs. Gain over A 12-674x.

## Notes

- Limit the number of ranges or waiting parts for each message, or a sender with tiny parts fills the memory.
- Refuse a part that reaches past the end of the message; no version here tests it. If a part comes twice with other bytes, the versions keep different ones.
