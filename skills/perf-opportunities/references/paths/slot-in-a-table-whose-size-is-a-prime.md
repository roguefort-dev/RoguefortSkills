# Slot in a table whose size is a prime

Problem: Look up whole numbers in a hash table that uses the number itself as its hash and has a prime number of buckets.

Search words: modulo, multiply-high, fastmod, open addressing

## Versions

- **A**: the bucket is the remainder of a 32-bit division
- **B**: the same with a test before: a number below the size is its own remainder, without a division (the compiler may put the test there for a 64-bit division)
- **C**: a switch over the sizes with a constant in each branch, the branches kept apart
- **D** `wgn-007`: the number is multiplied with 1 / size in 64-bit floats, cut to a whole number and multiplied back
- **E** `mimalloc-028`: a multiplier for the size is stored beside it, and two multiplications of 64 bits give the remainder
- **F** `mimalloc-028`: the stored reciprocal gives the quotient, and the remainder comes from a subtraction
- **G** `mimalloc-028`: the number times the stored reciprocal; the low half of the product times the size gives the remainder in its upper half
- **H** `netty-095`: the size is a power of two, and the low bits of the number are the bucket. Not if the number of buckets must stay a prime. Not if keys can come in regular steps, such as addresses.
- **I** `netty-095` + `postgresql-007`: the size is a power of two; two rounds of mixing, then the low bits are the bucket. Not if the number of buckets must stay a prime.
- **J** `netty-095` + `varnish-004`: the size is a power of two; the number is multiplied with a constant, and the high bits are the bucket. Not if the number of buckets must stay a prime.
- **K** `netty-095` + `varnish-004`: the same, but both halves of the 128-bit product are joined by XOR, and the low bits are the bucket. Not if the number of buckets must stay a prime.

## Go straight to

- order: random keys; size: up to about 5,000 keys: **K** (`netty-095` + `varnish-004`). Gain over A 1.19-2.4x, B 1.24-2.4x, C 1.22-2.4x, D 1.56-3.0x, E 1.17-2.3x, F 1.12-2.0x, G 1.14-2.0x, H 0.88-1.33x, I 1.16-1.90x, J 0.94-1.36x. Slower than H in "open slots, all found, 50 keys, random keys" (compiled for plain x86-64).
  - If the number of buckets must stay a prime: **G** (`mimalloc-028`). Gain over A 1.04-1.20x, B 1.07-1.19x, C 1.07-1.24x, D 1.37-1.48x, E 1.02-1.15x, F 0.98-1.03x.
- order: random keys; size: about 1 million keys: **A**. Gain over B 0.98-1.07x, C 1.04-1.21x, D 1.21-1.33x, E 1.07-1.19x, F 1.00-1.11x, G 0.98-1.08x, H 0.88-1.09x, I 1.16-1.35x, J 0.89-1.03x, K 0.94-1.02x. Slower than H in "open slots, all found, 1000000 keys, random keys" (compiled with AVX-512), J in "open slots, all found, 1000000 keys, random keys" (compiled for plain x86-64).
- order: small numbers in order, all below the number of buckets; shape: open slots: **J** (`netty-095` + `varnish-004`). Gain over A 1.14-2.4x, B 0.96-1.59x, C 1.18-2.4x, D 1.54-2.8x, E 1.16-1.83x, F 1.06-1.53x, G 1.01-1.44x, H 0.83-1.09x, I 2.4-9.8x, K 1.29-2.3x. Slower than H in "open slots, three quarters found, 50 keys, numbers in order" (compiled for plain x86-64).
  - If the number of buckets must stay a prime: **B**. Gain over A 1.05-1.51x, C 1.22-1.55x, D 1.40-2.0x, E 1.14-1.54x, F 0.97-1.27x, G 0.91-1.28x.
- order: small numbers in order, about half of them above the number of buckets; shape: chains: **A**. Gain over B 0.98-2.4x, C 0.96-1.24x, D 1.19-1.59x, E 0.93-1.23x, F 0.84-1.13x, G 0.82-1.10x, H 0.90-3.3x, I 1.76-4.9x, J 0.68-1.60x, K 0.94-1.87x. Slower than F in "chains, three quarters found, 50 keys, numbers in order" (compiled with AVX-512), G in "chains, three quarters found, 50 keys, numbers in order" (compiled with AVX-512), J in "chains, three quarters found, 5000 keys, numbers in order" (compiled with AVX-512).
- order: addresses in steps of 64, or multiples of 1,024; size: up to about 5,000 keys: **G** (`mimalloc-028`). Gain over A 1.05-1.66x, B 1.02-1.72x, C 1.06-1.95x, D 1.42-1.91x, E 1.03-1.51x, F 0.99-1.10x, H 4.0-34x, I 0.86-4.0x, J 0.44-5.3x, K 0.49-2.2x. Slower than I in "chains, all found, 5000 keys, addresses in steps of 64" (compiled with AVX-512), J in "chains, all found, 50 keys, addresses in steps of 64" (compiled with AVX-512), K in "chains, all found, 5000 keys, addresses in steps of 64" (compiled with AVX-512).
- order: addresses in steps of 64, or multiples of 1,024; size: about 1 million keys: **A**. Gain over B 1.00-1.10x, C 1.10-1.43x, D 1.19-1.39x, E 1.12-1.42x, F 1.02-1.19x, G 0.99-1.20x, H 92-163x, I 1.14-2.7x, J 0.75-3.2x, K 0.93-1.77x. Slower than J in "chains, three quarters found, 1000000 keys, addresses in steps of 64" (compiled with AVX-512).
- Anything else: **G** (`mimalloc-028`), the best over all measured cases without special needs. Gain over A 0.82-1.66x. Slower than A in "open slots, all found, 1000000 keys, numbers in order" (compiled for plain x86-64).

## Notes

- See the path `slot-of-a-size-known-late` if only the remainder is wanted, not a look-up.
- See the path `code-parameter-from-a-known-sum` if a quotient is wanted and only the place of its highest bit counts.
- See the path `bucket-from-hash-few-sizes` if only the numbers of the buckets are computed, without a look-up.
- With a prime size, F and G gained most over the division in small tables, both about the same.
- In a loop that does nothing but take remainders, E, F and G were far ahead of the division. In a look-up the other work hides most of that.
- With keys in regular steps nearly all of them fell into few buckets in H: chains of dozens to hundreds of entries.
- How evenly J and K spread keys in steps changes with the step and the number of buckets: J was far ahead with 50 addresses in steps of 64 and mostly behind with 5,000. Count the entries looked at for your own keys.
- If strangers choose the keys, all these versions can be driven into one long chain; take a hash with a secret key.
- All versions but J and K fold a 64-bit key to 32 bits first. E, F and G are exact for these 32 bits.
- The test in B pays only if nearly all numbers are below the size. If half of them are, the processor cannot guess it, and B is slower than A.
- With a million keys each measurement began with the table out of the cache. Loading the entries then takes most of the time: with a prime size no other way to the bucket was clearly faster than A.
- C needs a new branch for each new size, and the sizes must be fixed when the program is built.
