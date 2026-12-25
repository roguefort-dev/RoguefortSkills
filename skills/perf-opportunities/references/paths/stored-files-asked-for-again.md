# Stored files asked for again

Problem: A program needs the same files from servers in every run and keeps copies; decide when a copy has to be asked for again.

Search words: package manager, etag, stale-while-revalidate, revalidate

## Versions

- **A**: a copy is used for a set time, then the file is fetched again
- **B** `nginx-076`: when the time is over, the server is asked whether the file has changed
- **C** `nginx-076` + `uv-036`: the same, but a file of which the server says that it never changes is not asked for again
- **D** `postgresql-114`: every copy counts as fresh for one day, whatever the server says. Not if a copy must not be up to a day older than the one on the server.

## Go straight to

- hits: the servers can answer "not changed": **C** (`nginx-076` + `uv-036`). Gain over A 68x, B 2.1x, D 1.09x.
- hits: the servers cannot answer "not changed" for the files, only for the indexes: **C** (`nginx-076` + `uv-036`). Gain over A 80x, B 78x, D 27x.
- use: the number of requests counts (fewest requests): **C** (`nginx-076` + `uv-036`). Gain over A 11x, B 11x, D 3.6-3.8x.
- use: the bytes count; hits: the servers can answer "not changed" (fewest MB): **D** (`postgresql-114`). Gain over A 103x, B 1.14x, C 1.14x.
  - If a copy must not be up to a day older than the one on the server: **B** (`nginx-076`). Gain over A 91x, C 1.00x.
- use: the bytes count; hits: the servers cannot answer "not changed" for the files, only for the indexes (fewest MB): **C** (`nginx-076` + `uv-036`). Gain over A 120x, B 116x, D 40x.
- Anything else: **C** (`nginx-076` + `uv-036`), the best over all measured cases without special needs. Gain over A 68-80x.

## Notes

- Nothing was timed: requests and bytes were counted, and the time was worked out from 30 ms for a round trip, 20 MB a second and 50 requests at once.
- Counted for 60 runs in 30 days with 200 files of 2 KB to 5 MB and 20 indexes that change every few days.
- C trusts the promise of the server. If a file is changed under the same name after all, the old copy stays.
- Not exactly the same result: within the age of an answer: A to C use a copy without asking for the set time (10 minutes here), D for a day; after that a change on the server is seen.
