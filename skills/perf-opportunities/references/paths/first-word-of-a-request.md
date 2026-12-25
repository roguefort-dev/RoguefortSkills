# First word of a request

Problem: Find the length of the method at the start of a request line, or say that it is not valid.

Search words: http, perfect hash, swar, parser

## Versions

- **A**: a search for the first space, then a second loop tests each byte in a table
- **B** `netty-098`: the first bytes are compared with "GET " and "POST ", then as A
- **C**: one loop with one table, in which the space ends the loop
- **D** `netty-098`: "GET " and "POST " first, then the one loop
- **E** `nginx-090`: the first 4 bytes as a number are compared with the usual methods, then the one loop
- **F** `haproxy-086`: in 8 bytes at once the space is found and all bytes before it are tested to be capital letters; else the one loop
- **G** `haproxy-009`: the first 8 bytes, cut behind the space, are looked up in a table without collisions; else the one loop

## Go straight to

- hits: most lines have one of the usual methods: **G** (`haproxy-009`). Gain over A 1.61-4.6x, B 1.55-5.1x, C 1.33-4.5x, D 1.30-4.7x, E 1.33-5.6x, F 0.93-1.28x.
- hits: most methods are words of their own: **C**. Gain over A 1.11-1.13x, B 1.22-1.23x, D 1.01-1.09x, E 1.37-1.48x, F 1.31-1.43x, G 1.39x.
- Anything else: **G** (`haproxy-009`), the best over all measured cases without special needs. Gain over A 0.80-4.6x. Slower than A in "words of their own" (compiled for plain x86-64).

## Notes

- Copy lines shorter than 8 bytes into a word first, so that no load reaches past the end.
- G needs a multiplier that was searched for exactly the known methods. Search it again when the list changes.
