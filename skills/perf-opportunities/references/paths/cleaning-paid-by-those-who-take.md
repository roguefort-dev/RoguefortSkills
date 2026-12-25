# Cleaning paid by those who take

Problem: Old room has to be looked through before it can be given out again; choose when this is done, while requests wait.

Search words: sweep, garbage collector, reclaim

## Versions

- **A**: everything is cleaned when a round begins
- **B**: nothing is cleaned until a request finds no room; it cleans until there is enough
- **C**: after each request its share of the cleaning is done, as a debt
- **D** `aeron-033`: before each request its share of the cleaning is done, with some credit more
- **E** `nginx-022`: two units are looked at in each request
- **F** `nginx-022`: 64 units are looked at in each request
- **G** `jemalloc-025`: a slice of 50 us every 2 ms, inside a request
- **H** `filament-073`: up to 50 us in each pause between two requests
- **I** `memcached-123`: in the pauses, only while fewer than 8,000 units are free
- **J** `memcached-123`: in the pauses, only while fewer than 25,000 units are free

## Go straight to

- rate: pauses between the requests; use: short waiting on average and for the slowest: **H** (`filament-073`). Gain over A 5.8-5238x, B 2.5-1459x, C 2.3-1572x, D 2.3-1585x, E 2.4-1458x, F 2.4-2072x, G 2.4-1459x, I 1.15-778x, J 0.73-1.95x. Slower than J in "1 in 200 is large: slowest" (compiled for plain x86-64).
- rate: no pauses; use: short time on average: **A**. Gain over B 0.99-1.00x, C 1.00x, D 1.00x, E 0.99-1.00x, F 1.00x, G 0.99-1.00x, H 0.99-1.00x, I 0.99-1.00x, J 0.99-1.00x.
- rate: no pauses; use: no request that takes very long: **F** (`nginx-022`). Gain over A 1.94-1552x, B 1.94-118x, C 4.0-220x, D 3.6-219x, E 1.97-117x, G 3.0-118x, H 1.94-118x, I 1.94-118x, J 1.94-118x.
- Anything else: **H** (`filament-073`), the best over all measured cases without special needs. Gain over A 0.05-5238x. Slower than A in "1 in 500 is large, without pauses: 99.9th percentile" (compiled for plain x86-64).

## Notes

- See the path `room-found-by-cleaning-pages` if the question is which page to clean, not when.
- This is a count in a model with assumed costs (1 us for a request, 0.25 us for a unit), not a measured time.
- H, I and J do nothing if there are no pauses: they need one of the others beside them for that time.
- F cleans more in each request than it takes, so there is always room; the number must fit the largest usual request.
- The reserve of I and J must be larger than what a burst takes.
- In the model H stops at the moment the next request comes. A real program must look for new requests after every few units.
- Not exactly the same result: within the waiting time of each request; the total work is nearly the same.
