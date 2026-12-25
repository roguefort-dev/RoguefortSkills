# Rule sets split for a size limit

Problem: Turn many rules over a few bytes (each byte in a range) into tables that are walked byte by byte, where one table for all rules may become too large.

Search words: packet filter, acl, classification, multibit trie, dfa

## Versions

- **A**: a table for every 8 rules; each key walks through all tables
- **B**: a table for every 32 rules
- **C** `dpdk-007`: a limit of 8 KB for each rule is given; all rules go into one table, and while the limit is passed the number of rules for a table is halved and all is built again. Takes more memory.
- **D** `dpdk-007`: the same with a limit of 64 KB for each rule. Takes more memory.
- **E** `dpdk-007`: limit of 64 KB; after the halving three more sizes between the last two are tried. Takes more memory.
- **F** `dpdk-007`: limit of 64 KB; the rules are sorted by their first byte before they are divided. Takes more memory.
- **G**: no tables: each key is compared with rule after rule

## Go straight to

- size: about 32 rules: **B**. Gain over A 2.8-2.9x, C 0.99-1.01x, D 0.99-1.01x, E 0.99-1.00x, F 0.98-1.04x, G 16-22x.
- size: hundreds of rules or more; shape: most rules want one value in two bytes or more: **C** (`dpdk-007`). Gain over A 20-65x, B 5.0-17x, D 0.99-1.01x, E 1.00-1.06x, F 0.99-1.05x, G 80-282x.
  - If memory is tight: **B**. Gain over A 3.8-4.1x, G 12-19x.
- size: hundreds of rules or more; shape: many rules want one value in a single byte only: **E** (`dpdk-007`). Gain over A 17-30x, B 4.4-8.6x, C 1.44-3.0x, D 1.00-1.26x, F 1.00-1.34x, G 58-87x.
  - If memory is tight: **B**. Gain over A 3.5-3.9x, G 8.4-15x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 2.8-4.1x.

## Notes

- See the path `rules-that-need-one-name` if nearly every rule asks for one exact name.
- The limit is what you tune: a larger one gives fewer tables and faster lookups. The tables of C took about twice the memory of those of B, those of D to F up to about seven times.
- An attempt can stop as soon as it passes the limit, so failed attempts cost at most the limit each.
- If the rules are sorted (F), each needs its old place as a number, so that the right one still wins when several fit.
- Only look-ups were timed, not the building of the tables, which C to F do several times.
- One rule alone needs a table for each byte: a limit below that cannot be met.
