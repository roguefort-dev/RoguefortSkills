# Write that reaches a read

Problem: In a program whose blocks form a tree, find for a read the last write of its variable before it.

Search words: reaching definitions, ssa, dominator, dominator tree

## Versions

- **A**: each block gets a map with the last write of every variable
- **B**: the same as one array of blocks times variables. Takes more memory.
- **C**: each block keeps a map of its own writes; a question walks back and leaves the answer in every block on its way
- **D**: as C, with a short list for each block instead of a map
- **E**: a question walks back and leaves the answers in one common map
- **F** `spirv-021`: a question walks back through the short lists of writes and leaves nothing
- **G** `zstd-056`: one table for all variables in a walk through the tree; at the end of a subtree its changes are undone. Not if the questions are not all known before one walk through the program.
- **H** `mesa-005`: one table with the last write of each variable and the range of blocks in which it is valid, tested after the hit. Not if the questions are not all known before one walk through the program.

## Go straight to

- size: about 60 blocks; use: every read of the program: **B**. Gain over A 22-69x, C 21-71x, D 7.2-33x, F 4.6-13x, G 1.23-1.55x, H 1.05-2.6x.
  - If memory is tight: **G** (`zstd-056`). Gain over A 16-48x, C 15-46x, D 5.2-21x, F 3.5-8.9x, H 0.82-1.93x. Slower than H in "60 blocks, 30 variables, deep, 1 reads in each" (compiled for plain x86-64).
    - If the questions are not all known before one walk through the program: **F** (`spirv-021`). Gain over A 4.2-13x, C 4.2-7.7x, D 1.42-3.1x.
- size: about 3,000 blocks; use: every read of the program; shape: few blocks above each block: **G** (`zstd-056`). Gain over B 37-67x, C 23-29x, D 18-38x, F 4.6-6.6x, H 1.51-3.2x.
  - If the questions are not all known before one walk through the program: **F** (`spirv-021`). Gain over B 8.1-11x, C 3.9-6.1x, D 2.9-8.2x.
- size: about 3,000 blocks; use: every read of the program; shape: long chains of blocks: **G** (`zstd-056`). Gain over B 43-75x, C 1182-1580x, D 1525-3577x, F 55-171x, H 1.43-2.3x.
  - If the questions are not all known before one walk through the program: **B**. Gain over C 16-35x, D 21-81x, F 0.74-3.9x. Slower than F in "3000 blocks, 1000 variables, deep, 1 reads in each" (compiled for plain x86-64).
    - If memory is tight: **F** (`spirv-021`). Gain over C 9.1-22x, D 21-29x.
- size: about 30,000 blocks; use: every read of the program: **G** (`zstd-056`). Gain over C 17-26x, D 106-410x, F 3.9-4.9x, H 2.6-3.3x.
- size: 3,000 blocks or more; use: up to 16 questions in all: **F** (`spirv-021`). Gain over B 181-1257x, E 1.91-30x, G 2.1-21x, H 1.77-39x.
- size: 3,000 blocks or more; use: some hundred questions in all; shape: few blocks above each block: **F** (`spirv-021`). Gain over B 759-760x, E 3.0-14x, G 10-15x, H 8.3-27x.
- size: 3,000 blocks or more; use: some hundred questions in all; shape: long chains of blocks: **G** (`zstd-056`). Gain over B 84-85x, E 228-374x, F 5.6-7.2x, H 0.99-2.0x.
  - If the questions are not all known before one walk through the program: **F** (`spirv-021`). Gain over B 15x, E 41-52x.

## Notes

- See the path `equal-values-in-nested-scopes` if an equal item in the same or an outer scope is wanted.
- Every block has one block before it here. Where paths join, a walk back has to follow all of them and may find several writes.
- For a few questions the short list of writes of each block (E, F) is taken as given; making it is not in the time.
- The walks back are recorded for flat and for deep programs; for 30,000 blocks in a deep program they were left out for every read, because each walk has thousands of steps.
- The reads of a block stand before its writes here. A read behind a write of its own block must look there first.
