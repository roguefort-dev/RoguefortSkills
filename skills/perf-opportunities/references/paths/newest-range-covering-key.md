# Newest range covering key

Problem: Find for a key the range with the highest number among all ranges that contain it.

Search words: interval, range tombstone, fragment, stabbing

## Versions

- **A**: all ranges are tested, and the highest number is kept
- **B**: the ranges are tested from the highest number down, and the first one that contains the key ends the loop
- **C** `rocksdb-024`: the ranges are cut once into pieces that do not overlap, each with its highest number; a binary search for each key
- **D** `rocksdb-024` + `pebble-169`: the same pieces; the piece of the last key is tested first, and only a key outside of it starts a search
- **E** `rocksdb-024`: the same pieces; the search starts at the piece of the last key and goes on with doubled steps

## Go straight to

- order: the keys come at random: **C** (`rocksdb-024`). Gain over A 3.2-1734x, B 1.67-181x, D 1.06-2.1x, E 2.5-4.0x.
- order: the keys come sorted and close together: **D** (`rocksdb-024` + `pebble-169`). Gain over A 6.5-4428x, B 6.4-105x, C 5.5-7.9x, E 1.02-1.50x.
- order: the keys come sorted with wide gaps; shape: about as many pieces as keys: **E** (`rocksdb-024`). Gain over A 14-15x, B 17x, C 1.22-1.30x, D 1.62-1.71x.
- order: the keys come sorted with wide gaps; shape: far fewer pieces than keys: **E** (`rocksdb-024`). Gain over A 3.5-2637x, B 3.4-18x, C 2.8-3.4x, D 0.86-1.19x. Slower than D in "8 short ranges in 14 pieces, 500 keys, sorted, thin" (compiled for plain x86-64).
- order: the keys come sorted with wide gaps; shape: far more pieces than keys: **C** (`rocksdb-024`). Gain over A 149-263x, B 172-186x, D 1.16-1.24x, E 1.15-1.27x.
- Anything else: **D** (`rocksdb-024` + `pebble-169`), the best over all measured cases without special needs. Gain over A 1.75-4428x.

## Notes

- Cutting the ranges into pieces is not part of the times. It pays when several keys are asked, and a new range means that the pieces must be made again.
- B needs the ranges sorted by their number. This is not part of the times either.
