# Settings beside changing fields

Problem: Several threads read settings that hardly ever change, while another thread keeps writing to counters of the same object.

Search words: false sharing, cache line, read-mostly, contention

## Versions

- **A**: settings and counters stand beside each other
- **B** `rocksdb-162`: settings and counters each start on a line of 64 bytes of their own. Takes more memory.
- **C** `haproxy-107`: settings and counters each have 128 bytes of their own. Takes more memory.
- **D** `rocksdb-162`: 120 bytes of padding between settings and counters, but the object may start anywhere. Takes more memory.
- **E**: the settings of all objects lie in an array of their own

## Go straight to

- size: one object; rate: the writer stores without a pause: **E**. Gain over A 2.2-5.2x, B 0.99-1.07x, C 0.98-1.00x, D 0.98-1.02x.
- size: thousands of objects in an array; rate: the writer stores without a pause: **E**. Gain over A 2.0-5.0x, B 0.90-1.05x, C 0.91-1.21x, D 2.0-5.1x.
- rate: a store about each microsecond; threads: 1 to 3 readers: **A**. Gain over B 0.95-1.02x, C 0.95-1.48x, D 0.94-1.03x, E 0.95-0.99x.
- rate: a store about each microsecond; threads: 7 readers: **E**. Gain over A 1.04-1.22x, B 1.00-1.09x, C 1.00-1.20x, D 1.00-1.11x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 1.01-5.2x.

## Notes

- See the path `read-fields-beside-a-written-one` if a single structure has only one written field among those that are read.
- Padding between the fields alone does not help in an array: the counters of one object share a line with the settings of the next.
- With a store each microsecond there is little to gain. In an array of objects C was the slowest there, because its settings are spread over the most memory.
- Measured with 1, 3 and 7 readers and one writer, each on a core of its own.
