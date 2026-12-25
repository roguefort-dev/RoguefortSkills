# First of each equal record

Problem: Keep the first of each group of equal records, in the old order.

Search words: unique, stable, distinct

## Versions

- **A**: a hash table with a copy of every kept record as its key
- **B**: a hash table whose keys are references to the records
- **C** `folly-080`: the slots of the table hold only the number of the record
- **D** `folly-080` + `highway-018`: the slots hold the number and spare bits of the hash, which are compared first
- **E** `mold-003`: a set of two 64-bit hashes of each record; the records themselves are never compared. Goes wrong for some inputs.
- **F** `harfbuzz-022`: the positions are sorted by record, then by number; all but the first of equal neighbours are dropped
- **G** `harfbuzz-022`: the same, with the first 8 bytes of each record beside its position
- **H** `ffmpeg-024` + `folly-080` + `highway-018`: no search as long as each record is larger than the one before; from the first that is not, the table of D
- **I** `folly-002`: all records are taken without a search. Not if records can be equal.

## Go straight to

- order: rising: **I** (`folly-002`). Gain over A 19-2641x, B 9.5-1193x, C 2.9-1056x, D 3.0-1039x, E 9.3-905x, F 4.3-110x, G 4.1-90x, H 1.48-42x.
  - If records can be equal: **H** (`ffmpeg-024` + `folly-080` + `highway-018`). Gain over A 13-74x, B 6.4-32x, C 1.96-29x, D 1.98-28x, E 6.2-24x, F 2.3-3.1x, G 1.29-2.8x.
- order: any; size: records of 16 bytes; hits: few repeats, or only some ten records: **C** (`folly-080`). Gain over A 1.92-6.4x, B 0.78-3.3x, D 0.89-1.03x, E 0.72-3.2x, F 1.86-4.0x, G 0.81-2.4x, H 0.90-1.12x, I 0.00-0.34x. Slower than B in "100000 records of 16 bytes, none repeated, ns per record" (compiled for plain x86-64), D in "1000 records of 16 bytes, each about twice, ns per record" (compiled with AVX-512), E in "100000 records of 16 bytes, none repeated, ns per record" (compiled for plain x86-64), G in "100000 records of 16 bytes, none repeated, ns per record" (compiled for plain x86-64), I in "100000 records of 16 bytes, none repeated, ns per record" (compiled with AVX-512).
- order: any; size: records of some 200 bytes; hits: few repeats, or only some ten records: **G** (`harfbuzz-022`). Gain over A 2.0-8.6x, B 1.28-4.4x, C 1.39-2.9x, D 1.32-2.8x, E 1.29-4.1x, F 1.07-3.2x, H 1.32-2.9x, I 0.00-0.21x. Slower than I in "1000 records of 200 bytes, none repeated, ns per record" (compiled with AVX-512).
- order: any; size: 100,000 records of some 200 bytes; hits: about half of them repeated: **E** (`mold-003`). Gain over A 2.1-2.3x, B 1.07-1.17x, C 1.26-1.37x, D 1.16-1.27x, F 1.86-2.1x, G 1.16-1.33x, H 1.17-1.30x.
  - If the input is not known to be harmless: **B**. Gain over A 1.91-1.94x, C 1.17-1.18x, D 1.08-1.09x, F 1.74-1.76x, G 1.08-1.14x, H 1.09-1.12x.
- order: any; size: 1,000 records or more; hits: only some 30 different ones: **A**. Gain over B 0.95-1.19x, C 1.08-1.67x, D 0.99-1.27x, E 0.82-1.43x, F 2.6-17x, G 1.88-15x, H 1.02-1.29x. Slower than E in "1000 records of 16 bytes, 30 different, ns per record" (compiled with AVX-512).
- Anything else: **H** (`ffmpeg-024` + `folly-080` + `highway-018`), the best over all measured cases without special needs. Gain over A 0.77-74x. Slower than A in "100000 records of 200 bytes, 30 different, ns per record" (compiled with AVX-512).

## Notes

- E goes wrong when two different records have the same two hashes; somebody who can choose the records may be able to cause that.
- References and positions are only good as long as the records stay where they are.
- If it is known that no record repeats, I gives the right result in every case, whatever the order.
