# Problems: jit-interpreters (50)

Format: `page | problem`. The page is ../<page>.md.

- add-with-limits-in-generated-code | Generated code adds four signed 32-bit numbers and stops at the largest and the smallest one instead of going round.
- additions-into-new-registers-in-generated-code | Machine code that a program writes adds two registers, or a register and a constant, into a third one.
- arguments-for-a-helper | Generated code hands a few arguments to a helper function.
- bit-reversal-in-generated-code | Machine code that a program writes reverses the order of the 32 bits of a register.
- bit-test-and-branch-in-generated-code | Machine code that a program writes tests one bit of a register and branches by it.
- call-from-translated-code | Carry out an instruction in translated code that needs a helper function, while registers of the program are kept in registers of the processor.
- calls-counted-until-hot | Every call of a function adds to a counter until the function is found hot.
- choice-by-data-in-translated-code | Carry out an instruction in translated code that takes one of two values, depending on data.
- code-changes-told-to-the-system | Generated code was changed in several places; the system must be told so that no processor runs old instructions.
- comparison-result-in-translated-code | Put the result of a comparison into a register as 0 or 1 in translated x86-64 code.
- constants-in-generated-code | Generated code adds, masks and combines a register with constants.
- copies-in-straight-code | Remove needless copies from a piece of code without branches that was translated one for one from a stack machine.
- distance-of-a-helper-from-generated-code | Generated code calls a helper function.
- dot-product-in-generated-code | Generated code multiplies four pairs of floats and adds the products.
- effort-for-functions-that-get-hot | Decide when a function gets good machine code, which is dear to make, instead of simple code.
- ends-of-nested-blocks | An interpreter meets the start of a block that is not to be run and has to go to its matching end.
- formulas-on-a-stack-machine | Run formulas that were translated into code for a small virtual machine.
- four-lanes-at-once-in-generated-code | Generated code does the same arithmetic on the four numbers of a vector.
- fragments-that-are-soon-left | Decide which hot places of a program run as a compiled fragment, when execution can leave a fragment early.
- generated-function-for-one-convention | Generate a function that is called by compiled code with the calling convention of the system.
- integer-to-all-lanes-in-generated-code | Generated code brings a number from an integer register into all lanes of a vector register.
- integer-to-float-in-generated-code | Generated code converts integers to floats, which writes only the lowest lane of the target register.
- interpreted-sound-code-with-moves | Run a small sound program with an interpreter once for each sample, when much of its code shifts short delay lines by one cell.
- leave-a-generated-block | A block of generated code ends and goes on in the dispatcher or in the next block, and never comes back.
- links-between-blocks-of-generated-code | Generated code consists of small blocks, and a block often leads to the one that stands right behind it.
- long-jump-out-of-generated-code | Enter generated code, and leave it from any depth straight back to the place of entry.
- memory-access-in-translated-code | Carry out the loads and stores of a program for another processor in translated code; most addresses are plain memory, a few belong to a device.
- more-values-than-kept-registers | Generated code works on more values than there are registers that a call leaves alone; calls are rare.
- neighbouring-constants-stored-by-generated-code | Generated code stores several small constants side by side in memory.
- one-lane-changed-in-generated-code | Generated code writes one lane of a vector that lies in memory, and the next operation needs the whole vector.
- patch-in-protected-code | Change a few bytes in a large area of generated code that is kept without the right to write.
- place-of-a-short-side-path | Generated code has a few instructions that run only if a condition holds.
- programs-that-take-turns-in-one-place | Small programs are loaded into the same memory one after the other; keep their translated code.
- rare-checks-in-generated-code | Generated code: each block begins with three checks that nearly never fail.
- register-machine-that-checks-memory | An interpreter runs a program in which each access to memory adds an offset to an address and tests it against the size of the memory.
- round-down-in-generated-code | Generated code rounds four floats down to whole numbers.
- run-small-instruction-set | Run programs of a small processor with 32-bit instructions and 16 registers, without making machine code.
- shift-of-32-or-more-in-generated-code | Generated code for another processor shifts a 32-bit value left by 0 to 63, and shifts of 32 or more must give zero.
- short-forms-for-32-bit-values-in-generated-code | Generated code masks, shifts and adds values of 32 bits.
- size-of-generated-blocks | Generated code: each block sets 160 bytes of state to values that are known when the block is made.
- small-machine-with-calls-and-fields | Run small programs with loops, calls and reads of object fields on a machine written in software.
- spectrum-steps-that-need-two-forms | Apply a chain of steps to a spectrum. Some change only the size of each value and leave its angle, others multiply by a complex number.
- sums-of-several-buffers | Work out sums of 2 to 8 buffers, some with a gain, that come from a description at run time.
- target-that-is-seldom-replaced | Many places in a program use the same routine, whose code is now and then replaced by another one.
- trace-hook-in-translated-code | Keep a hook for tracing in translated code, although tracing is switched off nearly all the time.
- translated-code-for-an-address | Find the translated code for an address of a simulated machine, or that there is none.
- translated-loop-in-machine-code | Run a program that was made for another processor by translating its blocks into machine code of this one, with loops that run often.
- values-in-few-registers | Turn straight code into code for few registers: when none is free, choose the value that leaves its register.
- values-in-registers-during-calls | Generated code keeps values in registers that a called helper may overwrite, and has to bring them through several calls.
- write-to-translated-code | When a program writes into memory that also holds its code, throw away the translated blocks that are wrong now.

Pages in other lists that use a technique of this lens: calls-with-details-until-hot, condition-asked-again-inside-its-branch, counts-for-small-batches-of-blocks, expressions-simplified-while-built, failures-in-a-column-of-texts, field-read-where-shapes-vary, global-names-of-a-running-program, inner-loop-with-modes, jumps-to-the-next-block, neighbours-of-listed-cells, operations-on-values-of-mixed-types, order-of-steps-with-few-registers, records-written-by-their-type, repeated-operations-in-straight-code, rules-with-optional-parts, running-state-behind-a-pointer, shader-graph-on-a-small-interpreter, sparse-table-of-states, status-bits-that-are-soon-overwritten
