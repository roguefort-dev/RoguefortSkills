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
| S10 | text page about letters of a column | each text cut out, table | length stays |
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
| T4 | positions-of-matching-slots | a branch for each | half pass, without AVX-512 |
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
