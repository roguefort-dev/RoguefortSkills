# Slot in a table whose size is a prime

Problem: Look up whole numbers in a hash table that uses the number itself as its hash and has a prime number of buckets.

Search words: modulo, multiply-high, fastmod

## Versions

- **A**: the bucket is the remainder of a 32-bit division
- **B**: the bucket is the remainder of a 64-bit division
- **C** `mimalloc-028`: a multiplier for the size is stored beside it, and two multiplications give the remainder
- **D** `wgn-007`: the number is multiplied with 1 / size in 64-bit floats, cut to a whole number and multiplied back
- **E** `netty-095`: the size is a power of two, and the low bits of the number are the bucket. Not if the number of buckets must stay a prime. Not if keys can come in regular steps, such as addresses.
- **F** `netty-095` + `varnish-004`: the size is a power of two; the number is multiplied with a constant, and the high bits are the bucket. Not if the number of buckets must stay a prime.
- **G** `netty-095` + `varnish-004`: the same, but both halves of the 128-bit product are joined by XOR, and the low bits are the bucket. Not if the number of buckets must stay a prime.

## Go straight to

- order: random keys: **F** (`netty-095` + `varnish-004`). Gain over A 1.12-1.50x, B 1.11-1.50x, C 1.18-1.46x, D 1.34-2.0x, E 0.98-1.11x, G 0.96-1.05x.
  - If the number of buckets must stay a prime: **A**. Gain over B 0.99-1.04x, C 0.95-1.09x, D 1.20-1.38x.
- order: addresses in steps of 64; size: about 50 keys, or about 1 million keys: **F** (`netty-095` + `varnish-004`). Gain over A 1.17-1.91x, B 1.24-1.91x, C 1.33-1.79x, D 1.43-2.6x, E 13-109x, G 1.23-1.55x.
  - If the number of buckets must stay a prime: **A**. Gain over B 1.00-1.06x, C 0.94-1.14x, D 1.22-1.45x.
- order: addresses in steps of 64; size: about 5,000 keys: **G** (`netty-095` + `varnish-004`). Gain over A 1.25-1.31x, B 1.30x, C 1.24-1.28x, D 1.74-1.81x, E 12-13x, F 1.25-1.31x.
  - If the number of buckets must stay a prime: **A**. Gain over B 0.99-1.04x, C 0.98-0.99x, D 1.33-1.44x.
- order: numbers in order, or multiples of 1,024: **A**. Gain over B 1.00-1.53x, C 0.91-1.22x, D 1.24-1.60x, E 0.94-14x, F 0.72-2.1x, G 0.89-1.65x. Slower than F in "5000 keys, numbers in order" (compiled for plain x86-64), G in "5000 keys, multiples of 1,024" (compiled with AVX-512).
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `slot-of-a-size-known-late` if only the remainder is wanted, not a look-up.
- See the path `code-parameter-from-a-known-sum` if a quotient is wanted and only the place of its highest bit counts.
- See the path `bucket-from-hash-few-sizes` if the table has open slots without chains, or only the bucket numbers are computed.
- In a loop that does nothing but take remainders, C was at least twice as fast as the division. In a look-up the other work hides most of that.
- With keys in regular steps nearly all of them fell into few buckets in E: chains of dozens to hundreds of entries.
- If strangers choose the keys, all these versions can be driven into one long chain; take a hash with a secret key.
- A to E fold a 64-bit key to 32 bits first.
- How evenly F and G spread keys in steps changes with the step and the number of buckets. Count the entries looked at for your own keys.
