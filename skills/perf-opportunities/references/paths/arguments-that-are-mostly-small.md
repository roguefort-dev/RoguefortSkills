# Arguments that are mostly small

Problem: Store a stream of operations, some with an argument that is nearly always below 256 and never above 65,535, and run through it.

Search words: opcode, bytecode, varint, interpreter

## Versions

- **A**: one byte for the operation, two more for an argument if it has one
- **B**: a unit of 32 bits for each operation with its argument
- **C** `kafka-085`: one byte for the operation, the argument with 7 bits in each byte
- **D** `cpython-167`: units of 16 bits with operation and argument, a prefix unit in front of a large one (all ways to read the prefix)
- **E** `cpython-167`: the same units, the prefix is tested for each operation
- **F** `cpython-167`: the same units, the prefix is an operation of its own
- **G** `cpython-167` + `snes9x-145`: the same units, the prefix is one more bit of the index into the jump table

## Go straight to

- use: speed counts: **A**. Gain over B 0.92-1.17x, C 0.96-1.32x, E 0.99-1.23x, F 0.96-1.37x, G 0.93-1.33x.
- use: the size of the stream counts (fewest bytes): **C** (`kafka-085`). Gain over A 1.18-1.30x, B 1.86-2.1x, D 1.04-1.11x.
