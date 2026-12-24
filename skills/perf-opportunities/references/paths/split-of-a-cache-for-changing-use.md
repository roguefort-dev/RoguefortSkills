# Split of a cache for changing use

Problem: A cache with a part for new keys and a part for proven keys; how large should each be?

## Versions

- **A** `caffeine-025`: a fixed 1% for new keys
- **B**: a fixed 20% for new keys
- **C**: a fixed 80% for new keys
- **D** `caffeine-027`: the border is moved and the hit rate watched
- **E** `caffeine-002`: hits for each slot at the edges compared, the border moves to the better side
- **F** `caffeine-008`: several settings tried on miniature caches
- **G** `memcached-063`: parts sized by the idle time of their last entries

## Go straight to

- the use is not known, or changes: **E** (`caffeine-002`). Better than A 1.0-1.38x, B 0.98-1.25x, C 1.0-5.0x, D 0.98-1.07x, F 1.01-1.12x, G 1.0-1.73x.

## Notes

- In bursts of new keys, moving the border by the hit rate (`caffeine-027`) was up to 1.03x better.
