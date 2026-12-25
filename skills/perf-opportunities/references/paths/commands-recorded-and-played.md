# Commands recorded and played

Problem: Record commands of different sizes in a list and carry them out later in the same order.

Search words: command buffer, arena, type erasure

## Versions

- **A**: a list of entries; each has the kind and an allocated list with its arguments
- **B**: a list of boxed objects; each command is carried out through its virtual method
- **C**: a list of an enum with the arguments inside, so every entry has the size of the largest; the list is kept and used again
- **D** `duckdb-079`: a list of entries with kind, start and length; all arguments lie in one array; both are kept and used again
- **E** `duckstation-269`: one buffer: a word with kind and length, then the arguments, then the next command; a table leads from the kind to the function
- **F** `duckstation-269`: one buffer: the address of the function and the length, then the arguments

## Go straight to

- use: recorded and carried out once: **C**. Gain over A 2.7-9.6x, B 2.8-11x, D 0.97-1.70x, E 0.98-1.68x, F 0.97-1.80x.
- use: recorded once, carried out many times: **A**. Gain over B 0.89-1.50x, C 0.96-1.11x, D 1.04-1.34x, E 1.06-1.33x, F 1.01-1.60x. Slower than B in "100000 commands, played again, ns per command" (compiled with AVX-512).
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.90-9.6x.

## Notes

- See the path `commands-with-something-to-release` for the walk that releases what the commands own.
- C needs the most memory for each command if one kind is much larger than the others: put rare large arguments behind a pointer.
- D, E and F hold plain values only: a command that owns something must be released by a walk of its own before the buffer is used again.
- F has raw addresses in the buffer: it must not come from a file or another process, and the arguments must be aligned.
