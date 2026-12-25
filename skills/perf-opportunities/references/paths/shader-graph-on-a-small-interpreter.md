# Shader graph on a small interpreter

Problem: A graph of small operations (add, multiply, mix by a weight, noise) from an editor is turned into instructions, which an interpreter runs for every point.

Search words: node graph, constant folding, register allocation, vm

## Versions

- **A**: every node becomes an instruction, and each number is loaded by an instruction of its own
- **B** `sqlite-143` + `dolphin-294`: numbers stand inside the operands of the instructions
- **C** `sqlite-139`: a jump over the side of a mix whose weight is 0 at this point. Not if a side with weight 0 can be infinite or NaN and that must show in the result.
- **D** `ripgrep-034`: a noise node makes its second output (a colour) only if some node reads it
- **E** `sqlite-129`: a multiplication and the addition that alone reads it are one instruction
- **F** `flycast-099`: before the code is written, parts with only numbers are computed, mixes with a fixed weight of 0 or 1 become one of their sides, and nodes that nobody reads go away. Not if a side with weight 0 can be infinite or NaN and that must show in the result.
- **G** `flycast-099` + `sqlite-139`: the graph is folded in this way first, then the jumps are written. Not if a side with weight 0 can be infinite or NaN and that must show in the result.
- **H** `flycast-099` + `sqlite-139` + `sqlite-143` + `ripgrep-034` + `sqlite-129`: all of these together. Not if a side with weight 0 can be infinite or NaN and that must show in the result.

## Go straight to

- size: any: **H** (`flycast-099` + `sqlite-139` + `sqlite-143` + `ripgrep-034` + `sqlite-129`). Gain over A 4.6-6.0x, B 4.1-5.4x, C 5.0-6.9x, D 3.5-4.8x, E 4.6-6.0x, F 1.35-1.72x, G 1.42-1.63x.
  - If a side with weight 0 can be infinite or NaN and that must show in the result: **D** (`ripgrep-034`). Gain over A 1.25-1.34x, B 1.12-1.20x, E 1.24-1.33x.

## Notes

- See the path `constant-graphs-in-an-interpreter` if whole graphs give the same number for every point.
- The numbers inside the operands gained about a tenth alone. The jumps alone lost a little; they helped when almost all weights were 0 or 1 and the graph was folded before.
- In C, G and H instructions that both sides of a mix need must stand before the jumps.
- Measured with graphs of 40 nodes in which half of the operands are numbers. Folding was not timed; it is done once for each graph.
- The joined instruction of E multiplies, rounds and then adds, as the two did. An instruction that rounds only once would give other last bits.
