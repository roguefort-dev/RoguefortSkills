# Reply to a batch of requests

Problem: Tell a client which requests of a batch have failed: write the reply and read it.

Search words: error, sparse, protocol, status

## Versions

- **A**: a number of 4 bytes for each request, in order. Not if the reply has to be text.
- **B** `tigerbeetle-148`: a list of number and status, for failed requests only; an empty reply says that all went well. Not if the reply has to be text.
- **C**: a line of text for each request
- **D** `memcached-125`: a line of text for failed requests only, with the number of the request, and a line that ends the batch

## Go straight to

- rate: at most 1 request in 20 fails: **B** (`tigerbeetle-148`). Gain over A 0.95-2.3x, C 1.76-5.0x, D 1.00-2.4x.
  - If the reply has to be text: **D** (`memcached-125`). Gain over C 1.15-4.9x.
- rate: half of the requests or more fail: **A**. Gain over B 0.95-1.68x, C 2.6-15x, D 2.5-29x.
  - If the reply has to be text: **C**. Gain over D 0.98-1.91x.
- use: the bytes sent count; rate: about 1 request in 20 fails, or fewer in large batches (fewest bytes per request): **B** (`tigerbeetle-148`). Gain over A 6.7-538x, C 14-1077x, D 2.5-2.9x.
  - If the reply has to be text: **D** (`memcached-125`). Gain over C 4.9-424x.
- use: the bytes sent count; rate: half of the requests or more fail (fewest bytes per request): **A**. Gain over B 0.97-2.0x, C 2.8-3.7x, D 2.2-4.9x.
  - If the reply has to be text: **C**. Gain over D 0.76-1.33x. Slower than D in "batches of 10, half fail" (compiled for plain x86-64).
- Anything else: **D** (`memcached-125`), the best over all measured cases without special needs. Gain over A 0.03-2.2x. Slower than A in "batches of 8000, all fail (ns)" (compiled for plain x86-64).

## Notes

- In B an empty reply must not be taken for a lost one; the frame around the reply has to say that it is complete.
- D needs the last line. Without it a client cannot tell "nothing failed" from "not finished yet".
- The time of the network was not measured, only writing and reading in memory.
- Not exactly the same result: within the form of the reply; the client learns the same from each.
