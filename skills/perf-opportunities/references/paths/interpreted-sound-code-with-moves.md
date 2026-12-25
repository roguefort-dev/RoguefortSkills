# Interpreted sound code with moves

Problem: Run a small sound program with an interpreter once for each sample, when much of its code shifts short delay lines by one cell.

Search words: circular buffer, optimizer, memmove, bytecode

## Versions

- **A**: one central switch; each move of a cell is an instruction
- **B** `sqlite-129` + `dolphin-263`: neighbouring moves joined into one instruction that moves a block
- **C** `ppsspp-221` + `sqlite-129`: a multiplication whose result only the next addition reads becomes one instruction
- **D** `sqlite-129` + `dolphin-263` + `ppsspp-221`: both joined
- **E** `flycast-017` + `ares-037`: a list of steps, each with the function to call and its operands, in place of the switch
- **F** `flycast-017` + `sqlite-129` + `dolphin-263` + `ppsspp-221`: such steps, both joined

## Go straight to

- shape: delay lines of one cell: **C** (`ppsspp-221` + `sqlite-129`). Gain over A 1.12-1.23x, B 1.18-1.25x, D 1.03-1.06x, E 1.58-5.9x, F 1.39-1.48x.
- shape: delay lines of two cells or more: **D** (`sqlite-129` + `dolphin-263` + `ppsspp-221`). Gain over A 1.17-8.6x, B 1.08-1.16x, C 1.05-8.6x, E 1.63-13x, F 1.17-1.35x.
- Anything else: **D** (`sqlite-129` + `dolphin-263` + `ppsspp-221`), the best over all measured cases without special needs. Gain over A 1.06-8.6x.

## Notes

- See the path `formulas-on-a-stack-machine` if the code is made of formulas on a stack and holds no runs of moves.
- See the path `small-machine-with-calls-and-fields` for general code with loops, calls and objects with fields.
- Multiply and add must round twice, as the two instructions did. A fused instruction of the processor changes the last bit.
- Join two instructions only if nothing jumps to the second one and nobody else reads the value between them.
- Source and target of a joined move overlap: it must give the same as moves that begin at the last cell.
