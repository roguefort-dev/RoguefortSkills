# Common versions over a network

Problem: Two sides have histories that share the older part: find over the network which versions both have, so that only the missing ones are sent.

Search words: set reconciliation, negotiation, git, skip list

## Versions

- **A**: the receiver names one version in each round trip, newest first, until the sender knows one
- **B**: batches of versions, 16 first and then doubled, every version named
- **C** `git-165`: the same batches, but with growing gaps between the named versions
- **D** `nginx-017`: one version in a trip: distances doubled until one is known, then halved. Not if the histories have branches or merges.
- **E** `nginx-017`: distances doubled, then 16 evenly spread versions in each trip. Not if the histories have branches or merges.
- **F** `postgresql-060`: one request with 256 versions at growing distances
- **G** `rocksdb-154`: the receiver has kept the last common version and names only that one. Not if the receiver does not know what the sender had the last time.
- **H**: nothing is asked, everything is sent

## Go straight to

- size: the receiver has no versions of its own; rate: 5 to 30 ms for a round trip: **A**. Gain over B 1.02-1.12x, C 1.02-1.12x, D 1.00x, E 1.00x, F 1.03-1.19x, G 1.60-9.5x, H 3196-19048x.
- size: about 3 own versions; rate: 5 to 30 ms for a round trip: **B**. Gain over A 3.6-3.9x, C 1.00x, D 3.6-3.9x, E 1.80-1.96x, F 1.01-1.06x, G 1.57-8.5x, H 3133-17021x.
- size: up to about 3 own versions; rate: 150 ms for a round trip: **G** (`rocksdb-154`). Gain over A 3.1-12x, B 3.1x, C 3.1x, D 3.1-12x, E 3.1-6.2x, F 3.1x, H 1998x.
  - If the receiver does not know what the sender had the last time: **B**. Gain over A 1.00-4.0x, C 1.00x, D 1.00-4.0x, E 1.00-1.99x, F 1.00x, H 637x.
- size: 200 own versions or more; rate: 5 ms for a round trip: **E** (`nginx-017`). Gain over A 62-3647x, B 1.82-34x, C 4.0-148x, D 5.0-5.5x, F 4.0-147x, G 1.74-3.0x, H 3473-5911x.
  - If the histories have branches or merges: **G** (`rocksdb-154`). Gain over A 21-2098x, B 0.62-20x, C 1.34-85x, F 1.34-85x, H 1998x. Slower than B in "200 own versions, 5 ms a trip" (compiled for plain x86-64).
    - If the receiver does not know what the sender had the last time: **B**. Gain over A 34-107x, C 2.2-4.3x, F 2.2-4.3x, H 102-3243x.
- size: about 200 own versions; rate: 30 ms or more for a round trip: **G** (`rocksdb-154`). Gain over A 126-628x, B 2.7-13x, C 1.86-4.4x, D 10-50x, E 1.90-9.4x, F 1.86-4.4x, H 1998x.
  - If the receiver does not know what the sender had the last time: **C** (`git-165`). Gain over A 68-144x, B 1.45-2.9x, D 5.4-11x, E 1.02-2.2x, F 1.00x, H 459-1076x.
- size: about 20,000 own versions; rate: 30 ms or more for a round trip: **G** (`rocksdb-154`). Gain over A 12506-62469x, B 33-95x, C 86-91x, D 19-94x, E 3.2-16x, F 85-88x, H 1998x.
  - If the receiver does not know what the sender had the last time: **E** (`nginx-017`). Gain over A 3937-3988x, B 6.1-10x, C 5.8-27x, D 5.9-6.0x, F 5.6-27x, H 128-629x.
    - If the histories have branches or merges: **B**. Gain over A 383-657x, C 0.96-2.6x, F 0.92-2.6x, H 21-61x.
- Anything else: **B**, the best over all measured cases without special needs. Gain over A 0.89-657x. Slower than A in "0 own versions, 5 ms a trip" (compiled for plain x86-64).

## Notes

- The times come from a counted model of histories in one line, with assumed costs for a trip, a named version and an object sent without need; nothing was sent over a real network.
- With branches, the other versions must go on along every line until a known version is found there; if they stop at the first known one, A and B too send versions that the receiver has.
- G: the kept version may be gone on the other side (a history that was rewritten). Then fall back to asking.
- In a history with branches, choosing versions with growing gaps costs far more processor time than taking all by date; it pays only if trips are slow.
- Not exactly the same result: within what is sent without need: the receiver always gets all it lacks, but C, F, G and H may also send versions that it has.
