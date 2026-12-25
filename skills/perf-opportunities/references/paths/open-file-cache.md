# Open file cache

Problem: Each request needs an open file and its size; the same files are asked for again and again, and some do not exist.

Search words: file descriptor, open file cache, stat, negative cache, lru

## Versions

- **A**: the file is opened, asked for its size and closed for each request
- **B** `nginx-075`: handle and size are kept; after about 100 requests time and size are asked for by name again. Not if the next request must see a change of the file.
- **C** `nginx-075`: the same, asked again after about 1,000 requests. Not if the next request must see a change of the file.
- **D** `nginx-075`: the same, asked again after about 100,000 requests, which the measurement never reached. Not if the next request must see a change of the file.
- **E** `h2o-061`: handles, sizes and failures are kept until the end of the round; rounds of about 8 requests. Not if the requests do not come in rounds of an event loop, all of them received before their round begins.
- **F** `h2o-061`: the same with rounds of about 64 requests. Not if the requests do not come in rounds of an event loop, all of them received before their round begins.
- **G** `h2o-061`: the same with rounds of about 512 requests. Not if the requests do not come in rounds of an event loop, all of them received before their round begins.

## Go straight to

- size: a few hundred files; use: each is asked for about fifteen times on average: **D** (`nginx-075`). Gain over A 14x, B 6.4-6.6x, C 2.3x, E 12x, F 9.0-9.2x, G 4.3x.
  - If the next request must see a change of the file: **G** (`h2o-061`). Gain over A 3.2-3.3x, E 2.8-2.9x, F 2.1x.
    - If the requests do not come in rounds of an event loop, all of them received before their round begins: **A**.

## Notes

- See the path `small-files-served-again-and-again` if the contents are sent too.
- See the path `files-looked-for-in-many-folders` if the place of the file is searched as well.
- See the path `parsed-file-used-again` if the file is parsed after it is read.
- Failures are kept as well: in B to D until the file is asked for again, in E to G until the end of the round.
- Limit the number of open handles.
- Measured on Windows, with all files in the cache of the system.
- How old an answer may be decides between B, C and D. The gain grows with the number of requests between two looks at a file.
- Not exactly the same result: within the time for which an old state of a file is accepted: A always sees the present one.
