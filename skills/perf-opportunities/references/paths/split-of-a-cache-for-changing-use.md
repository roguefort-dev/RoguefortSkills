# Split of a cache for changing use

Problem: A cache with a part for new keys and a part for proven keys; how large should each be?

Search words: slru, window, tinylfu, hill climbing, arc

## Versions

- **A** `caffeine-025`: a fixed 1% for new keys
- **B**: a fixed 20% for new keys
- **C**: a fixed 80% for new keys
- **D** `caffeine-027`: the border is moved and the hit rate watched
- **E** `caffeine-002`: hits for each slot compared between the two parts, the border moves so that the better part grows
- **F** `caffeine-008`: several settings tried on miniature caches
- **G** `memcached-063`: parts sized by the idle time of their last entries

## Go straight to

- use: bursts of new keys that are asked again soon (highest share): **D** (`caffeine-027`). Gain over A 1.01-1.42x, B 1.00x, C 1.02-1.03x, E 1.00-1.03x, F 1.02-1.05x, G 1.00-1.05x.
- use: some keys stay popular, with or without scans in between (highest share): **A** (`caffeine-025`). Gain over B 1.01-1.03x, C 1.09-1.22x, D 1.01-1.03x, E 1.00x, F 1.01-1.02x, G 1.07-1.37x.
- use: the kind of use changes over time (highest share): **E** (`caffeine-002`). Gain over A 1.00-1.06x, B 1.04-1.06x, C 1.24-1.42x, D 1.01-1.07x, F 1.02-1.05x, G 1.06-1.52x.
- use: loops over the same keys (highest share): **A** (`caffeine-025`). Gain over B 1.24x, C 4.9x, D 1.00-1.01x, E 0.99x, F 1.11x, G 1.36-1.72x.

## Notes

- If the use is not known or changes, no fixed border is safe: take E, or D. Each is close to the best in every measured use, while A loses many hits in bursts and B in loops.
- Not exactly the same result: within which keys stay in the cache: an answer from it is always right.
