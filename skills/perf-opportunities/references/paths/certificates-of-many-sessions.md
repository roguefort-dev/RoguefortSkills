# Certificates of many sessions

Problem: Every session keeps the certificate of the other side to recognise it when it comes back.

Search words: intern, tls

## Versions

- **A**: a copy of its own for each session
- **B** `nginx-044`: one copy for all equal ones, found in a table by a hash, with a count of its users
- **C** `nginx-044` + `abseil-061`: the same, with a few bits of the hash beside each place of the table
- **D** `nginx-044` + `ppsspp-214`: the same, with a small array of the last certificates that is tried before the hash is made
- **E** `boringssl-088`: only a digest (SHA-256) of the certificate. Not if the certificate itself is needed later.
- **F** `nginx-044` + `boringssl-088`: one shared copy, found by its digest

## Go straight to

- use: speed counts; hits: many sessions show the same certificates: **D** (`nginx-044` + `ppsspp-214`). Gain over A 1.95-8.1x, B 1.21-3.4x, C 1.15-3.3x, E 8.0-38x, F 2.9-11x.
- use: speed counts; hits: nearly every session has another certificate: **A**. Gain over B 1.40-1.42x, C 1.31-1.34x, D 1.34-1.36x, E 2.9-3.0x, F 1.80-1.83x.
- use: memory for each session counts; hits: a few dozen certificates (fewest bytes): **B** (`nginx-044`). Gain over A 113x, C 1.00x, D 1.00x, E 2.9x, F 1.00x.
- use: memory for each session counts; hits: thousands of certificates or more (fewest bytes): **E** (`boringssl-088`). Gain over A 42x, B 4.3-38x, C 4.3-38x, D 4.3-38x, F 4.3-38x.
  - If the certificate itself is needed later: **B** (`nginx-044`). Gain over A 1.10-9.9x, C 1.00x, D 1.00x, F 1.00x.
- Anything else: **D** (`nginx-044` + `ppsspp-214`), the best over all measured cases without special needs. Gain over A 0.73-8.1x. Slower than A in "60,000 senders, nearly all different, a connection" (compiled for plain x86-64).
