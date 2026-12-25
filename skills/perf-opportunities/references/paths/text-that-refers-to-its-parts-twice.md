# Text that refers to its parts twice

Problem: Write out a text that is stored as a tree of joined parts, in which the same part can be used several times.

Search words: rope, flatten, dag, concatenation

## Versions

- **A**: every use of a part is visited, by a function that calls itself
- **B**: every use of a part is visited, with a stack of its own
- **C** `v8-017`: if both halves of a node are the same object, the second one is copied from the output
- **D**: the place in the output is noted for each node at its first use; each later use is copied from there. Takes more memory.
- **E** `lz4-001`: a text known as a repetition is written once, then what is there is copied again and again, up to 16 KB at a time. Not if the text is not one short part that is repeated from its beginning to its end.

## Go straight to

- shape: the whole text is one part, repeated about 16 to 50,000 times: **E** (`lz4-001`). Gain over A 2.9-92x, B 4.2-131x, C 1.14-4.3x, D 1.18-2.8x.
  - If the text is not one short part that is repeated from its beginning to its end: **C** (`v8-017`). Gain over A 1.87-38x, B 2.7-49x, D 0.60-1.29x. Slower than D in "1 character about 1,000 times, about 1036 bytes" (compiled for plain x86-64).
- shape: some nodes have two equal halves (a third of them here): **C** (`v8-017`). Gain over A 3.5-3.6x, B 5.1x, D 1.45-1.48x.
- shape: parts are used again, but never side by side: **D**. Gain over A 28-31x, B 38-41x, C 31-33x.
  - If memory is tight: **A**. Gain over B 1.33-1.37x, C 1.06-1.12x.
- shape: no part is used twice: **A**. Gain over B 1.30-1.40x, C 1.00-1.01x, D 1.26-1.36x.
- Anything else: **C** (`v8-017`), the best over all measured cases without special needs. Gain over A 0.89-38x. Slower than A in "parts used again, but never as neighbours (Fibonacci), about 71831 bytes" (compiled with AVX-512).

## Notes

- See the path `repeat-short-pattern` if a few bytes are repeated behind themselves.
- The test is for the same object, not for equal content.
- D needs a table with an entry for each node, which is cleared for each text.
- A small tree can stand for a text of enormous length. Work out the length first if the tree comes from outside.
- A tree made by adding one part after another can be as deep as it has parts. A function that calls itself can then run out of stack; B cannot.
