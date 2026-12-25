# Key to server mapping

Problem: Send each key to one of n servers so that few keys move when a server is added.

Search words: consistent hashing, jump hash, rendezvous, sharding

## Versions

- **A**: a ring: many sorted points for each server, a search by halves for the next point
- **B** `envoy-147`: a table of 65,537 slots, a prime number, that the servers fill in turns, each in an order of its own
- **C** `envoy-147`: a table of ten times as many slots. Takes more memory.
- **D** `memcached-142`: a short loop with a product and a division jumps from server to server; nothing is stored. Not if a server can leave from the middle of the list.
- **E**: a score from key and server is computed for all servers, the highest one wins
- **F**: the high bits of the product of hash and number of servers; nothing is stored. Not if keys must stay where they are when the number of servers changes.

## Go straight to

- use: many lookups for each change of the servers: **F**. Gain over A 9.0-322x, B 1.27-7.0x, C 1.55-9.3x, D 16-218x, E 4.2-1240x.
  - If keys must stay where they are when the number of servers changes: **B** (`envoy-147`). Gain over A 7.1-46x, C 1.20-1.34x, D 12-31x, E 3.3-853x.
- use: a change of the servers for each 1,000 lookups: **F**. Gain over A 30-63366x, B 569-5140x, C 6816-62686x, D 16-226x, E 4.2-1244x.
  - If keys must stay where they are when the number of servers changes: **D** (`memcached-142`). Gain over A 1.83-280x, B 23-37x, C 277-428x, E 0.26-27x. Slower than E in "5 servers, 1,000 lookups for each change" (compiled for plain x86-64).
    - If a server can leave from the middle of the list: **E**. Gain over A 6.8-51x, B 0.87-135x, C 11-1612x. Slower than B in "2,000 servers, 1,000 lookups for each change" (compiled for plain x86-64).
- use: the share of keys that move counts (lowest share): **D** (`memcached-142`). Gain over A 1.04-1.13x, B 0.99-7.2x, C 0.99-7.3x, E 1.00-1.08x, F 3.0-1040x.
  - If a server can leave from the middle of the list: **E**. Gain over A 1.01-1.05x, B 0.99-6.7x, C 0.99-6.8x, F 3.0-971x.
- use: the load of the fullest server counts (fewest times): **B** (`envoy-147`). Gain over A 1.07-1.11x, C 0.99-1.01x, D 0.99-1.01x, E 0.99-1.03x, F 0.99-1.03x.
- use: a change of the servers for each 100,000 lookups: **F**. Gain over A 9.4-925x, B 7.1-60x, C 70-655x, D 16-232x, E 4.2-1287x.
  - If keys must stay where they are when the number of servers changes: **B** (`envoy-147`). Gain over A 1.33-15x, C 9.9-11x, D 2.2-3.9x, E 0.60-102x. Slower than E in "5 servers, 100,000 lookups for each change" (compiled for plain x86-64).
- Anything else: **B** (`envoy-147`), the best over all measured cases without special needs. Gain over A 0.05-46x. Slower than A in "5 servers, 1,000 lookups for each change" (compiled for plain x86-64).

## Notes

- F moves about half of the keys when one server is added.
- With thousands of servers the tables of B and C still have too few slots, so many more keys move than with A, D or E.
- The time for a change is that of building the whole ring or table anew.
- Not exactly the same result: within the choice of the server; each form sends a key somewhere else.
