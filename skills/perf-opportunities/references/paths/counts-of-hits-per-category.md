# Counts of hits per category

Problem: Count the hits of a query by category and give the used categories in order, each with its count.

Search words: facet, group by, bucket

## Versions

- **A**: a new array with a counter for each category, scanned at the end
- **B**: a hash map, sorted at the end
- **C**: the hits are sorted, then equal ones counted
- **D** `lucene-111`: the hash map if there are fewer hits than a tenth of the categories, else the array
- **E** `tantivy-070`: pages of 1,024 counters, made when the first hit falls into them
- **F**: four arrays, each hit goes to the next one; added up at the end
- **G** `tantivy-069` + `tantivy-070`: four arrays up to 256 categories, one array up to 65,536, pages above that, a hash map above 16 million
- **H** `eigen-021`: an array that is kept from query to query and a list of the used places; at the end the list is sorted or the array scanned, whichever is cheaper. Takes more memory.

## Go straight to

- size: about 100 categories and as few hits: **H** (`eigen-021`). Gain over A 1.53-1.54x, B 10-11x, C 3.5-3.6x, D 1.53-1.54x, E 3.0-4.1x, F 1.75x, G 1.52x.
  - If memory is tight: **A**. Gain over B 6.5-6.9x, C 2.3x, D 0.99-1.00x, E 1.97-2.6x, F 1.14x, G 0.98-0.99x.
- size: about 100 categories, 100,000 hits: **F**. Gain over A 1.06-3.0x, B 5.7-6.4x, C 10-16x, D 1.05-3.0x, E 1.89-2.8x, G 1.00x, H 1.65-3.3x.
- size: 100,000 categories or more, at least a thousand times fewer hits: **C**. Gain over A 68-866x, B 3.6-4.0x, D 3.3-3.7x, E 32-158x, F 601-2049x, G 33-163x, H 0.79-1.75x. Slower than H in "100000 categories, 100 hits, ns per hit" (compiled with AVX-512).
- size: 100,000 categories or more, about a tenth as many hits: **C**. Gain over A 1.53-1.85x, B 2.4-3.4x, D 1.48-1.85x, E 1.25-1.77x, F 3.9-5.7x, G 1.00-1.85x, H 0.91-1.10x.
- size: about 100,000 categories, several times more hits: **D** (`lucene-111`). Gain over A 1.13-1.15x, B 8.0-8.3x, C 8.3-8.9x, E 1.43-1.47x, F 2.6x, G 1.16-1.25x, H 1.79-1.93x.
- Anything else: **D** (`lucene-111`), the best over all measured cases without special needs. Gain over A 1.00-245x.

## Notes

- H keeps a counter for every category in each thread, and must leave them all at zero, also after an error.
