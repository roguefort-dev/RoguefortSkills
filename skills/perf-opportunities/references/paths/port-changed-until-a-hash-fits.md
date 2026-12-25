# Port changed until a hash fits

Problem: Change the port in an address so that the last 7 bits of its hash become a wanted number; the hash is made of exclusive ors only.

Search words: toeplitz, rss, linear hash, collision, nat

## Versions

- **A**: the ports are tried one after the other, with a whole hash (tables for bytes) for each
- **B**: the hash is made once; for each try only the hash of the change is joined to it by exclusive or
- **C** `dpdk-039`: a table made once for the key gives, for each of the 128 possible differences, the change of the port that causes it

## Go straight to

- size: any: **C** (`dpdk-039`). Gain over A 8.6-17x, B 8.3-13x.

## Notes

- See the path `hash-made-of-shifts-of-a-key` if the hash itself is too slow.
- Only for hashes in which the hash of an exclusive or of two inputs is the exclusive or of their hashes, such as Toeplitz or a CRC without its constant part.
- Making the table is a search of its own: test there that every difference can be reached with the bits that may change. If one cannot, A and B never end.
- If the port that comes out is in use already, take the next one: add a change whose hash ends in 7 zeros.
