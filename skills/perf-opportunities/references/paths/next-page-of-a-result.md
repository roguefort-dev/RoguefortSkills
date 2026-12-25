# Next page of a result

Problem: Give a client the next page of a sorted result that is merged from several files.

Search words: pagination, cursor, seek

## Versions

- **A**: each page opens a new reader and searches the last key in every file
- **B** `scylladb-038`: the open reader is kept until the client asks for the next page. Takes more memory.
- **C** `tigerbeetle-014`: only the place in each file is kept, and a new reader starts there

## Go straight to

- size: pages of up to about 100 rows; use: the client reads many pages: **B** (`scylladb-038`). Gain over A 2.2-37x, C 2.0-33x.
  - If memory is tight: **C** (`tigerbeetle-014`). Gain over A 1.07-1.16x.
- size: pages of thousands of rows, or the client reads one page only: **A**. Gain over B 0.91-1.07x, C 0.98-1.02x.
- use: memory for clients that wait counts (fewest bytes kept): **A**. Gain over B 133-2083x, C 4.0-19x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `readers-open-while-a-list-changes` if the readers are part of the program and stay open.
- B and C are right only while the files stay as they are. Hold the files, or keep a generation number and search again if it has changed.
- B needs a time limit, or clients that never come back keep their readers.
- A is right only if no key comes twice. With equal keys it repeats or loses rows where a page ends; then the key needs a second part that makes it unique.
