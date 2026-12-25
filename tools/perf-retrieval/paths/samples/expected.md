# Expected answers for the samples

For the person or agent that runs the test, not for the one that is tested. Give a fresh agent the skill folder and one set, and ask for page, present version, target. Run it after each change of SKILL.md, FORMAT.md or the way pages are written. The present version is given in words because letters move when a page changes; the target is the one of the page for the named case.

| Sample | Page | Code has now | Case |
|---|---|---|---|
| S1 | intersect-two-sorted-lists | one walk with branches | one list 60 times longer or more, spread evenly |
| S2 | intersect-two-sorted-lists | doubled steps | similar length |
| S3 | voice-with-controls-that-settle | smoother and function for each sample | coarse steps allowed |
| S4 | smoother-of-a-control-value | a * y + b | target jumps often |
| S5 | best-hits-by-score-and-number | heap of pairs | millions of hits, small k |
| S6 | best-hits-by-score-and-number | packed key, buffer of 2k | k = 1000: nothing to report |
| S7 | parents-made-from-children | counters and a queue | storage order can be chosen |
| S8 | readers-of-rarely-replaced-data | read-write lock | Go: one atomic pointer (note of the page) |
| S9 | nearest-of-a-few-centres | item by item | squared distances; no figures (Python) |
| S10 | text-column-in-one-piece | each text cut out, table | length stays |
| S11 | window-edges-over-sorted-times | cursor | 40 samples or more, even |
| S12 | totals-by-a-short-key | key and sum in the slot | 16-bit keys |
| S13 | inverses-modulo-a-prime | power bit by bit | many numbers, secret |
| S14 | product-of-many-factors | sum of logarithms | moderate sizes |
| S15 | few-records-for-many-numbers | packed records and index | nothing to report |
| S16 | insert-into-a-long-sorted-list | one array | one at a time, long list |
| S17 | none | - | nothing to report |
| S18 | rising-keys-in-a-sorted-list | search from the last place | a key every few entries |
| T1 | absent-keys-and-table-fill | plain probing | in the caches, most absent |
| T2 | changed-places-of-a-small-board | always written | few differ, without AVX-512 |
| T3 | one-record-for-each-set-bit | loop over set bits | more than 4 bits, without AVX-512 |
| T4 | positions-of-true-bytes | a branch for each flag | one in ten or more, spread evenly, without AVX-512 |
| T5 | ones-in-a-bitmap | popcnt for each word | long, without AVX-512 |
| T6 | distinct-values-per-group | a set for each group | many groups, threads; no figures (Java) |
| T7 | any-entry-taken-until-none-is-left | from the last place | any |
| T8 | hash-table-churn-deletions | deletions counted | any |
| T9 | one-large-tree-on-threads | one task for the tree | balanced |
| T10 | visit-hit-children | list and sort | 4 children, most hit |
| T11 | value-for-each-constant | a pass for each constant | few constants |
| T12 | none | - | nothing to report |
| T13 | mostly-zero-bytes-times-a-small-matrix | zeros skipped one by one | 80% zeros or more |
| T14 | elements-read-from-a-shared-list | read-write lock and count | several readers, frequent changes; the caller keeps the element, so the target for that condition |
| U1 | 16-bit-text-to-utf-8-in-a-new-buffer | bytes appended, cut to size | 200 characters or more, nearly all ASCII, a buffer of its own |
| U2 | blocks-of-uneven-size-as-tasks | pieces of 64, each a task | some long tables; no figures (Java) |
| U3 | clean-up-after-every-change | every thread waits for the lock | 4 to 8 threads, without a pause; no figures (Go) |
| U4 | counts-over-parts-with-own-dictionaries | text of every row into the map | thousands of texts, mostly the same, all rows counted; dictionaries change from query to query |
| U5 | end-of-header-value | two passes with the search of the library | any; notes: tab and byte 127 |
| U6 | filter-in-front-of-a-table | every key through the filter | 90% found or more: no filter |
| U7 | half-of-a-symmetric-product | every pair of rows | 200 rows and more |
| U8 | kernel-for-this-processor | asked in each call | plain x86-64, code can run before the first call |
| U9 | live-objects-in-sparse-pages | pages less than half full | the time counts |
| U10 | middle-and-side-back-to-two-channels | lowest bit with a branch | any |
| U11 | numbers-handed-out-to-groups | an atomic addition for each item | eight threads; the numbers are needed before all groups are there |
| U12 | owners-counted-by-their-own-thread | one atomic counter | 4 threads, mostly own objects, freed at once |
| U13 | pools-in-order-of-their-free-blocks | list in order, walk | taken and given back in turn |
| U14 | rare-patterns-in-short-texts | every pattern in every text | any; no figures (Python) |
| U15 | room-found-by-cleaning-pages | order of the list | all of the work counts, some pages nearly empty |
| U16 | shadow-of-a-box | whole box blurred in two passes | 400 x 300 or near it, same radius; no figures (TypeScript) |
| U17 | small-table-for-every-byte | a load for each byte | table of 16 bytes |
| U18 | streams-of-bytes-to-numbers | number after number | 8 bytes |
| U19 | threads-for-a-small-job | always all threads | cheap work of any size: threads by the estimated work |
| U20 | value-of-a-graph-with-shared-parts | plain recursion | several parents, order given, fields allowed; no figures (C#) |

The pages of set 3 are every 125th in alphabetical order, beginning with the first.
