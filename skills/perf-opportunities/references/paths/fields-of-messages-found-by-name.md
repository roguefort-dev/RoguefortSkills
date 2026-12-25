# Fields of messages found by name

Problem: A reader of messages finds, for each name in a message, the field of a record that is known in advance.

Search words: protobuf, json, perfect hash, expected order

## Versions

- **A**: a hash map of the library with its strong hash
- **B**: a table of its own with a simple hash over all bytes of the name
- **C** `dragonfly-006`: a list of the fields; the length is compared first, then the bytes
- **D** `folly-060`: a list; names are compared with two loads that may overlap
- **E** `velox-004`: a list of 64-bit keys made from the first seven bytes and the length; long names are compared further
- **F** `velox-004`: the same keys in a hash table
- **G** `haproxy-009`: a table with a hash that was chosen so that no two fields collide
- **H** `haproxy-008`: a table of 64-bit hashes; an equal hash counts as the same name. Goes wrong for some inputs.
- **I** `v8-058`: the field that followed the last one in the message before is tried first
- **J** `entt-012`: the next field of the record is tried first, a search starts only if it is another one

## Go straight to

- size: about 5 fields: **D** (`folly-060`). Gain over A 4.7-7.0x, B 1.32-1.91x, C 1.87-2.2x, E 1.08-1.16x, F 1.03-1.45x, G 1.07-1.52x, H 0.83-1.12x, I 1.77-2.3x, J 1.75-2.7x. Slower than H in "5 fields, random order" (compiled for plain x86-64).
- size: about 20 fields or more: **H** (`haproxy-008`). Gain over A 6.4-7.7x, B 1.76-1.96x, C 3.0-14x, D 2.0-12x, E 2.5-12x, F 1.35-1.50x, G 1.29-1.60x, I 1.81-19x, J 1.82-19x.
  - If the input is not known to be harmless: **F** (`velox-004`). Gain over A 4.5-5.2x, B 1.25-1.40x, C 2.1-10x, D 1.39-8.2x, E 1.75-8.6x, G 0.91-1.07x, I 1.23-13x, J 1.22-13x.
- Anything else: **F** (`velox-004`), the best over all measured cases without special needs. Gain over A 3.9-5.2x.

## Notes

- See the path `few-fields-by-name` if the names of each request are new and must first be stored.
- See the path `few-texts-as-keys-of-a-map` if the names are not known in advance: many small maps, each with keys of its own.
- See the path `rows-with-the-same-names` if the names are not known in advance but repeat from row to row.
- See the path `fields-of-records-in-order` if record follows record, and the names mostly come in the same order.
- Not exactly the same result: within the trust in a hash: H takes an unknown name for a field if their 64-bit hashes are equal, all others compare the texts.
