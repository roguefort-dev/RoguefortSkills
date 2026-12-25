# Hash a record of short texts

Problem: Work out one hash for a record of several short texts, such as the names and values of labels.

Search words: composite key, metrics, fingerprint

## Versions

- **A**: a hash object that is fed with one piece after the other
- **B** `victoriametrics-058` + `abseil-087`: all pieces are copied into one buffer that is used again, then hashed with one call
- **C** `victoriametrics-058` + `abseil-087`: the same with the length of each piece in front of it. Not if the hash must stay the one of the joined bytes, because it is stored or exchanged.
- **D**: a complete hash for each piece, mixed into a running value. Not if the hash must stay the one of the joined bytes, because it is stored or exchanged.
- **E** `abseil-062`: the pieces go straight into the state with loads that may overlap, and the length of each piece is added. Not if the hash must stay the one of the joined bytes, because it is stored or exchanged.
- **F** `abseil-062`: the same, but a piece above 64 bytes goes through four chains of products side by side. Not if the hash must stay the one of the joined bytes, because it is stored or exchanged.

## Go straight to

- size: pieces of up to about 30 bytes: **E** (`abseil-062`). Gain over A 1.95-5.2x, B 1.12-3.8x, C 1.13-4.1x, D 2.0-4.7x, F 1.00-1.50x.
  - If the hash must stay the one of the joined bytes, because it is stored or exchanged: **B** (`victoriametrics-058` + `abseil-087`). Gain over A 1.19-2.6x.
- size: pieces of about 200 bytes: **F** (`abseil-062`). Gain over A 1.71-1.72x, B 1.26-1.57x, C 1.31-1.63x, D 1.38-1.87x, E 1.73-1.75x.
  - If the hash must stay the one of the joined bytes, because it is stored or exchanged: **B** (`victoriametrics-058` + `abseil-087`). Gain over A 1.09-1.36x.
- size: pieces of several KB: **F** (`abseil-062`). Gain over A 1.44-1.82x, B 2.0-2.3x, C 1.99-2.3x, D 1.26-1.86x, E 2.6-2.8x.
  - If the hash must stay the one of the joined bytes, because it is stored or exchanged: **A**. Gain over B 1.28-1.39x.
- Anything else: **B** (`victoriametrics-058` + `abseil-087`), the best over all measured cases without special needs. Gain over A 0.72-2.6x. Slower than A in "10 pairs of 4 KB" (compiled with AVX-512).

## Notes

- A and B cannot tell "ab" and "c" from "a" and "bc". The others can.
- The numbers here have no secret in them. Add one if strangers choose the texts.
- Not exactly the same result: within the number itself: A and B give the same one, the others do not.
