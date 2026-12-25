# Problems: jit-interpreters (21)

Format: `page | problem`. The page is ../<page>.md.

- arguments-for-a-helper | Generated code hands a few arguments to a helper function.
- calls-counted-until-hot | Every call of a function adds to a counter until the function is found hot.
- code-changes-told-to-the-system | Generated code was changed in several places; the system must be told so that no processor runs old instructions.
- copies-in-straight-code | Remove needless copies from a piece of code without branches that was translated one for one from a stack machine.
- distance-of-a-helper-from-generated-code | Generated code calls a helper function.
- effort-for-functions-that-get-hot | Decide when a function gets good machine code, which is dear to make, instead of simple code.
- ends-of-nested-blocks | An interpreter meets the start of a block that is not to be run and has to go to its matching end.
- formulas-on-a-stack-machine | Run formulas that were translated into code for a small virtual machine.
- fragments-that-are-soon-left | Decide which hot places of a program run as a compiled fragment, when execution can leave a fragment early.
- generated-function-for-one-convention | Generate a function that is called by compiled code with the calling convention of the system.
- interpreted-sound-code-with-moves | Run a small sound program with an interpreter once for each sample, when much of its code shifts short delay lines by one cell.
- leave-a-generated-block | A block of generated code ends and goes on in the dispatcher or in the next block, and never comes back.
- long-jump-out-of-generated-code | Enter generated code, and leave it from any depth straight back to the place of entry.
- more-values-than-kept-registers | Generated code works on more values than there are registers that a call leaves alone; calls are rare.
- patch-in-protected-code | Change a few bytes in a large area of generated code that is kept without the right to write.
- place-of-a-short-side-path | Generated code has a few instructions that run only if a condition holds.
- rare-checks-in-generated-code | Generated code: each block begins with three checks that nearly never fail.
- register-machine-that-checks-memory | An interpreter runs a program in which each access to memory adds an offset to an address and tests it against the size of the memory.
- run-small-instruction-set | Run programs of a small processor with 32-bit instructions and 16 registers, without making machine code.
- size-of-generated-blocks | Generated code: each block sets 160 bytes of state to values that are known when the block is made.
- values-in-registers-during-calls | Generated code keeps values in registers that a called helper may overwrite, and has to bring them through several calls.

Pages in other lists that use a technique of this lens: calls-with-details-until-hot, condition-asked-again-inside-its-branch, counts-for-small-batches-of-blocks, expressions-simplified-while-built, failures-in-a-column-of-texts, field-read-where-shapes-vary, global-names-of-a-running-program, inner-loop-with-modes, jumps-to-the-next-block, neighbours-of-listed-cells, operations-on-values-of-mixed-types, order-of-steps-with-few-registers, records-written-by-their-type, repeated-operations-in-straight-code, rules-with-optional-parts, running-state-behind-a-pointer, shader-graph-on-a-small-interpreter
