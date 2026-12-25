# Equality of secret bytes

Problem: Test whether two byte strings are equal, such as a token and the expected one.

Search words: constant time, timing attack, memcmp, mac

## Versions

- **A**: the differences are collected byte by byte, with a barrier for the compiler after each byte
- **B** `boringssl-065`: the same loop with one barrier behind it
- **C** `netty-097`: words of eight bytes, a barrier after each
- **D** `netty-088`: words of eight bytes, one barrier at the end
- **E** `netty-088`: 32 bytes at a time in four words, one barrier at the end
- **F**: the byte loop without any barrier. Its time depends on the input: not for secrets.
- **G** `netty-167`: the plain comparison of the language, which stops at the first difference. Its time depends on the input: not for secrets.

## Go straight to

- size: 16 to 64 bytes: **G** (`netty-167`). Gain over A 4.2-17x, B 1.63-2.2x, C 1.18-1.73x, D 1.16-1.89x, E 1.39-2.0x, F 1.42-1.96x.
  - If the input is secret: **C** (`netty-097`). Gain over A 3.6-9.7x, B 1.14-1.39x, D 0.98-1.20x, E 1.05-1.19x.
- size: 1,000 bytes or more: **G** (`netty-167`). Gain over A 54-97x, B 1.02-1.67x, C 2.4-3.2x, D 1.02-1.51x, E 1.04-1.39x, F 1.02-1.62x.
  - If the input is secret: **E** (`netty-088`). Gain over A 39-94x, B 0.99-1.20x, C 1.77-3.1x, D 0.98-1.08x.
- Anything else: **D** (`netty-088`), the best over all measured cases without special needs. Gain over A 3.6-95x.

## Notes

- See the path `equal-texts-in-an-arena` if neither text is a secret.
- See the path `row-of-a-table-read-in-secret` if a row of a table is picked by a secret number.
- See the path `value-in-a-short-list-of-long-strings` if the value is compared with several.
- See the path `two-buffers-swapped-by-a-secret-bit` if two buffers are swapped or left as a secret bit says.
- G is for public data only: its time tells how many bytes are right.
- The time of F depends on the input only if the compiler adds an early exit, which it may do. Look at the machine code of A to E too, for each compiler.
- Compare the lengths first: A to F look only at as many bytes as the first string has.
- The length must not be a secret in any version.
- C is ahead of D at 32 and 64 bytes only if the next step waits for the answer; for independent comparisons D is 1.2-1.5x ahead.
