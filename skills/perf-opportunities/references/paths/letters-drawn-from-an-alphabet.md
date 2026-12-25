# Letters drawn from an alphabet

Problem: Make a random text, such as a password, from an alphabet; every letter has the same chance, and each call of the strong generator is expensive.

Search words: rejection sampling, modulo bias, csprng, random number, bias

## Versions

- **A**: one call for each letter; the bits are masked, and values outside of the alphabet are thrown away
- **B** `abseil-066`: one call for each letter; a product brings the value into range without bias
- **C** `dotnet-060`: a block of 512 random bytes for each call, one masked byte for each letter
- **D** `dotnet-060`: a block with as many bytes as letters are missing, one masked byte for each letter
- **E** `abseil-066` + `dotnet-060`: a block of 32-bit words, a product for each letter

## Go straight to

- size: texts of up to about 32 letters: **E** (`abseil-066` + `dotnet-060`). Gain over A 7.0-40x, B 7.0-21x, C 2.6-4.3x, D 0.71-4.7x. Slower than D in "64 letters to choose from, text of 32" (compiled for plain x86-64).
- size: texts of about 1,000 letters: **C** (`dotnet-060`). Gain over A 38-94x, B 18-95x, D 0.85-1.18x, E 0.74-3.3x. Slower than D in "62 letters to choose from, text of 1000" (compiled for plain x86-64), E in "65 letters to choose from, text of 1000" (compiled for plain x86-64).
- Anything else: **E** (`abseil-066` + `dotnet-060`), the best over all measured cases without special needs. Gain over A 7.0-55x.

## Notes

- See the path `random-number-below-a-bound` if numbers, not letters, are drawn from a cheap generator.
- Wipe random bytes that are left over in a block.
- C and D take one byte for a letter: the alphabet can have at most 256 letters.
- Every version looks the letter up at a secret place, which leaves a trace in the cache.
- Not exactly the same result: within chance: each version draws other letters, all with even chances.
