# Take expired fields

Problem: Each item has a time at which it ends. In every millisecond some items get a new time, and all that end now are taken.

Search words: timer wheel, bucket, ttl

## Versions

- **A**: the times of all items are looked at in every millisecond
- **B** `kafka-007`: the smallest time that was seen is kept; the items are looked at only when it has passed
- **C** `haproxy-018`: a tree ordered by time
- **D** `aeron-009`: a binary heap in which each item knows its place
- **E** `aeron-009`: a tree of windows of 16 ms; the items of a window are a list without order
- **F** `aeron-009`: the same with windows of 256 ms
- **G** `aeron-009`: the same with windows of about 4 seconds
- **H** `aeron-009`: the same with windows of about 18 hours
- **I** `aeron-009`: a wheel with a list for each millisecond. Not if an item can live as long as the wheel has slots, here about 16 seconds, or longer.
- **J** `aeron-009`: four wheels of 256 lists, each 256 times as coarse as the one before; a coarse list is dealt out when its time begins
- **K** `h2o-006`: one list in the order of arrival. Not if the items live differently long.

## Go straight to

- size: about 100 items: **B** (`kafka-007`). Gain over A 1.22-1.39x, C 154-199x, D 18-28x, E 20-246x, F 22-104x, G 22-36x, I 3.5-5.7x, J 5.5-17x, K 4.3-4.6x.
- size: about 10,000 items; shape: items live between nothing and 10 seconds: **J** (`aeron-009`). Gain over A 6.9-7.3x, B 6.8-7.1x, C 40-42x, D 5.2-5.5x, E 18-19x, F 12x, G 7.1-7.2x, I 2.8-2.9x.
- size: about 10,000 items; shape: all items live equally long: **B** (`kafka-007`). Gain over A 10x, C 59-60x, D 5.0-5.1x, E 12x, F 6.5-6.6x, G 5.1-5.3x, I 1.41-1.42x, J 1.30-1.35x, K 0.96x.
- size: about a million items; shape: items live between nothing and 10 seconds: **I** (`aeron-009`). Gain over A 92-96x, B 137-143x, C 20x, D 6.8-7.4x, E 7.2-7.5x, F 6.0-6.3x, G 6.8-7.4x, J 1.80-1.85x.
  - If an item can live as long as the wheel has slots, here about 16 seconds, or longer: **J** (`aeron-009`). Gain over A 51-52x, B 76-77x, C 11x, D 3.8-4.0x, E 4.0-4.1x, F 3.3-3.4x, G 3.7-4.1x.
- size: about a million items; shape: all items live equally long: **I** (`aeron-009`). Gain over A 151-152x, B 225-227x, C 28x, D 14-15x, E 11-12x, F 9.2-9.6x, G 9.9-12x, J 1.30-1.32x, K 1.01-1.03x.
  - If an item can live as long as the wheel has slots, here about 16 seconds, or longer: **K** (`h2o-006`). Gain over A 146-151x, B 218-225x, C 27x, D 13-15x, E 11x, F 8.9-9.5x, G 9.8-11x, J 1.28x.
    - If the items live differently long: **J** (`aeron-009`). Gain over A 115-117x, B 171-175x, C 21x, D 10-12x, E 8.5-8.8x, F 7.0-7.4x, G 7.7-8.8x.
- size: 10,000 items or more; shape: items live up to 30 days: **J** (`aeron-009`). Gain over C 19-37x, D 2.6-5.0x, F 41-73x, G 23-71x, H 6.5-11x.
- Anything else: **J** (`aeron-009`), the best over all measured cases without special needs. Gain over A 0.08-117x. Slower than A in "100 items, lives up to 10 s, all work, each ms" (compiled with AVX-512).

## Notes

- See the path `connection-timeouts` if the order of the timeouts or being late is the question.
- See the path `earliest-timer-of-a-list` if a loop wants to know when the next timer fires.
- See the path `timeouts-by-coarse-ticks` if a coarse tick is enough and the timeouts fit into one byte.
- See the path `watched-objects-mostly-not-due` if each object is checked again and again at an interval of its own.
- In each millisecond 200 items got a new time, and this work is part of the times. With far fewer changes the order of the versions can differ.
- The wheels must be turned for every millisecond; if some were missed, go through them one by one.
- Not exactly the same result: within the order of the items that end in the same millisecond.
