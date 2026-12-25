# Problems: compiler-build (53)

Format: `page | problem`. The page is ../<page>.md.

- arrays-of-any-step-added | Add two arrays into a third one, where each array has its own step between items (1, 2, -1, 0 for one repeated value, or any other).
- asynchronous-result-that-may-be-ready | Hand a result to a caller that may have to wait for it, though it is often there at once.
- await-ready-result | Tasks on a single-threaded event loop await operations that have already finished.
- bytes-gathered-into-blocks | A hash takes data in pieces of any length and works on blocks of 64 bytes.
- clamps-from-many-helpers | Remove clamps and absolute values that change nothing from an expression that was put together from small helpers.
- clean-up-steps-that-are-registered | A function registers a few clean-up steps on its way and runs them in reverse order at each exit.
- condition-asked-again-inside-its-branch | Simplify an expression tree in which a condition is tested again inside a branch or select that already depends on it.
- conditions-written-as-function-arguments | Run a language that writes "if" and "while" as calls with blocks (functions without variables of their own) as arguments.
- copies-worth-their-size | Decide which loops of a program get a second copy without checks.
- curves-for-named-nodes | In every frame, each animation curve finds its node by a path of names and sets a number in it.
- decimal-text-to-a-long-number | Turn a long decimal text into a binary number of any length.
- empty-and-single-layers-in-a-list | Play back a recorded list of drawing commands with many layers that are empty or hold a single draw.
- errors-through-asynchronous-layers | Pass an error of an asynchronous call through four levels to the one that handles it.
- every-item-of-many-blocks | Go over all items that lie in many blocks that each have their own length, and combine them into one result.
- factors-of-every-pass | Go through all passes of a fast Fourier transform; every item is multiplied by its factor.
- functions-placed-for-the-start | Choose the order in which the functions of a program lie in the file.
- handle-passed-to-a-call | Pass a shared object with a count of its users to a function that only uses it during the call.
- handlers-of-a-block-in-a-row | Call the handlers of a block of instructions, one after the other.
- inner-loop-with-modes | Draw spans of pixels when half a dozen mode flags decide what is done for each pixel, and the flags are the same for a whole span.
- kernels-for-two-directions | Predict a block along a slant from the column at its left, when a kernel for the row above exists already.
- large-result-of-a-function | Return a large record from a function that chooses between two ways to fill it.
- limit-for-inlined-functions | Compile code that is made of many small functions in layers, so that few calls are left in the hot loops.
- long-number-over-one-word | Divide a long number by one word.
- loop-with-asynchronous-steps | Run a loop of a few hundred turns, some of which must wait for a result.
- mode-known-by-the-caller | A function gets a mode as an argument and tests it at each call, though every caller passes a constant.
- nested-asynchronous-calls | Await a function that awaits another one, five levels deep, when every result is ready at once.
- numbers-from-a-coroutine | One part makes numbers in a loop of its own, and another one takes them.
- numbers-of-ten-or-twelve-bits | Unpack numbers of 4 to 12 bits that lie in memory without gaps.
- numbers-packed-into-ten-or-twelve-bits | Pack numbers of 4 to 12 bits into memory without gaps.
- object-shared-by-all-calls | Let every call use an object that lives longer than all calls and that all threads share.
- order-of-blocks-by-their-jumps | Put the blocks of a function into an order in which few jumps are taken.
- order-of-steps-with-few-registers | Choose the order of the steps of a block of code, when results that find no register must be stored and loaded again.
- parts-that-are-stepped-until-they-catch-up | A main loop brings several parts up to the present time; each has to do some steps, and is called through a pointer.
- permutation-driven-by-tables | Run the rounds of a permutation of 25 words, where each word goes to another place and is turned by its own number of bits.
- pixel-format-chosen-at-run-time | Convert many pixels to a format that is chosen while the program runs.
- pointers-that-may-overlap | A loop multiplies a list by a number behind a pointer and writes to another list; the compiler must assume that the output can overlap the number.
- product-of-complex-numbers | Multiply arrays of complex numbers.
- ranks-from-a-sorted-order | Give each row its rank when the sorted order of the rows is known; equal values share a rank.
- read-fields-of-a-stream | Read commands with fields of 1 to 4 bytes from a stream and hand each one to a handler.
- references-copied-with-a-record-of-changes | Copy references into an object or into local memory; for an object, a fence must come first and changed parts are marked for the collector.
- scores-from-several-tables | Give each candidate of a list a score that is the sum of entries from several tables.
- several-running-values-behind-a-pointer | For each sample a short inner loop updates four running values in an array behind a pointer.
- shader-graph-on-a-small-interpreter | A graph of small operations (add, multiply, mix by a weight, noise) from an editor is turned into instructions, which an interpreter runs for every point.
- short-compare-behind-a-pointer | Compare keys of 16 bytes with one wanted key inside a loop.
- steps-over-parts-nobody-needs | Send the functions of a program through several costly steps; only those that can be reached from the start are wanted in the end.
- steps-without-a-wait-between-them | Do four short steps after an asynchronous result, none of which waits for anything.
- sums-of-lists-with-different-widths | Add a list of bytes and a list of 16-bit numbers place by place into a list of 32 bits, and sum up both lists.
- timer-ticks-one-at-a-time | Advance a timer by several ticks, where switches tell what each tick has to do.
- totals-in-a-struct | A loop writes a list and adds to totals that live in a struct behind a pointer.
- two-buffers-swapped-by-a-secret-bit | Swap two buffers or leave them as a secret bit says, without showing by time or addresses which of both was done.
- unmask-payload | Take the repeated mask of 4 bytes off the payload of a frame (WebSocket).
- value-through-asynchronous-layers | Pass a value of 32 to 512 bytes through four layers of a library to the function that uses it.
- waker-that-fires-once | Wake a task when its event fires; the event keeps the handle by which the task is woken.

Pages in other lists that use a technique of this lens: bytes-passed-between-two-ends, call-as-the-last-step-of-a-function, code-for-nested-types, completion-to-object-and-kind, counter-with-one-writer, dates-in-a-given-pattern, dead-objects-swept-into-free-lists, equality-of-secret-bytes, errors-through-several-layers, filled-slots-in-table-order, floor-of-each-float, inner-program-that-gets-parameters, items-of-a-source-into-one-array, lexer-for-a-small-language, literals-and-copies-decoded, machine-with-events, method-called-on-an-object, move-a-few-overlapping-bytes, nearest-whole-number-of-doubles, packed-samples-to-channels, pointers-loaded-from-a-file, polynomial-of-many-terms, product-of-many-numbers, products-that-may-not-fit, quicksort-with-the-first-item-as-pivot, records-written-by-their-type, references-held-in-variables, registers-needed-by-straight-code, results-in-the-order-they-finish, rewrite-a-sequence-with-few-changes, row-of-a-table-read-in-secret, rows-added-to-and-taken-from-a-sum, running-state-behind-a-pointer, second-order-recursion-on-a-signal, signs-of-markup-written-as-names, size-times-count-below-a-limit, small-groups-of-costly-terms, smaller-number-of-pairs-with-bad-ones, sum-of-4-to-200-terms, sum-that-may-overflow, symbols-through-an-arithmetic-coder, texts-for-known-numbers, transform-modulo-a-small-prime, translated-loop-in-machine-code, units-called-for-small-blocks, unpack-short-blocks-of-values, unused-items-in-chains, values-in-few-registers, values-of-letters-in-a-secret-text
