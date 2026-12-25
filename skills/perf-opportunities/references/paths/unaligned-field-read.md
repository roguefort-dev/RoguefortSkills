# Unaligned field read

Problem: Read a 32-bit field from a stream of bytes in which the records may start at any address.

Search words: memcpy, bswap, endian, little endian

## Versions

- **A**: four bytes are loaded one by one and put together with shifts
- **B**: the record is copied to an aligned place first if its address is not a multiple of 4
- **C**: four bytes and shifts in the source, which the compiler may turn into one load. Not if the compiler does not turn the four loads into one (look at the machine code).
- **D** `opus-073` + `memcached-074` + `mgba-224`: four bytes are copied into a variable with a copy of fixed size, which becomes one plain load; for the other byte order the bytes are swapped after it

## Go straight to

- order: the field has the byte order of the processor: **D** (`opus-073` + `memcached-074` + `mgba-224`). Gain over A 1.74-2.1x, B 1.09-1.47x, C 1.00-1.05x.
- order: the field has its high byte first and the processor its low byte (or the other way round): **D** (`opus-073` + `memcached-074` + `mgba-224`). Gain over A 1.63-2.0x, C 1.01-1.20x.
- Anything else: **D** (`opus-073` + `memcached-074` + `mgba-224`), the best over all measured cases without special needs. Gain over A 1.63-2.1x.

## Notes

- Holds for processors that load from any address, such as x86-64 and ARM64. The copy of fixed size is correct everywhere; a pointer cast is not, even where the processor allows the load.
- In A the measured program keeps the compiler from joining the loads.
- Compiled with Rust, C took about as long as D; only with the high byte first and AVX-512 allowed it took 1.1 to 1.2 times as long.
