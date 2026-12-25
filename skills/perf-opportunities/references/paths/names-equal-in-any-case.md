# Names equal in any case

Problem: Tell whether two names are equal if large and small ASCII letters count as the same.

Search words: case-insensitive, strcasecmp, swar

## Versions

- **A**: both bytes are made lower case and compared, one after the other; the lengths come last
- **B** `haproxy-098`: the lengths are compared first
- **C**: the lengths first, and a table of 256 bytes gives the lower-case letter
- **D** `curl-095`: the lengths first; equal bytes are accepted at once, only different ones are made lower case
- **E**: the lengths first, then the whole names as they are; only if they differ, one byte at a time
- **F** `netty-088` + `haproxy-086`: eight bytes at a time are made lower case in one word; the rest byte by byte
- **G** `netty-088`: eight bytes at a time, and the last word overlaps the one before
- **H**: the function of the library
- **I** `haproxy-098`: both names were made lower case before; length and bytes are compared as they are. Not if the names cannot be made lower case once, when they arrive.

## Go straight to

- size: any: **G** (`netty-088`). Gain over A 1.70-1.95x, B 1.17-1.78x, C 1.06-1.43x, D 1.01-3.0x, E 1.12-3.2x, F 1.08-2.0x, H 1.17-1.75x, I 1.05-1.35x.

## Notes

- See the path `ascii-lowercase` if a lower-case copy of a text is wanted.
- Only ASCII letters are the same here. Names in other alphabets need the rules of the Unicode standard.
- These comparisons stop at the first difference, so do not use them for secrets.
- The time to make the lower-case copies is not in the numbers.
