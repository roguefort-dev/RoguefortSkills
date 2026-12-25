# Problems: compiler-build (53)

Format: `page | problem | search words`. The page is ../<page>.md.

- arrays-of-any-step-added | Add two arrays into a third one, where each array has its own step between items (1, 2, -1, 0 for one repeated value, or any other). | axpy, broadcast, contiguous
- asynchronous-result-that-may-be-ready | Hand a result to a caller that may have to wait for it, though it is often there at once. | future, promise, await, continuation
- await-ready-result | Tasks on a single-threaded event loop await operations that have already finished. | async, coroutine, task queue, continuation
- bytes-gathered-into-blocks | A hash takes data in pieces of any length and works on blocks of 64 bytes. | sha, streaming, block buffer, digest
- clamps-from-many-helpers | Remove clamps and absolute values that change nothing from an expression that was put together from small helpers. | range analysis, peephole
- clean-up-steps-that-are-registered | A function registers a few clean-up steps on its way and runs them in reverse order at each exit. | defer, destructor, unwind, exception
- condition-asked-again-inside-its-branch | Simplify an expression tree in which a condition is tested again inside a branch or select that already depends on it. | constant folding, dead branch, optimizer
- conditions-written-as-function-arguments | Run a language that writes "if" and "while" as calls with blocks (functions without variables of their own) as arguments. | smalltalk, inlining, closure, bytecode, interpreter
- copies-worth-their-size | Decide which loops of a program get a second copy without checks. | loop versioning, multiversioning, bounds check, code size
- curves-for-named-nodes | In every frame, each animation curve finds its node by a path of names and sets a number in it. | string path, binding, cache pointer, resolve, scene
- decimal-text-to-a-long-number | Turn a long decimal text into a binary number of any length. | bignum, big integer, radix conversion, divide and conquer
- empty-and-single-layers-in-a-list | Play back a recorded list of drawing commands with many layers that are empty or hold a single draw. | display list, opacity, save layer, overdraw, alpha
- errors-through-asynchronous-layers | Pass an error of an asynchronous call through four levels to the one that handles it. | result type, propagation, await, exception, promise
- every-item-of-many-blocks | Go over all items that lie in many blocks that each have their own length, and combine them into one result. | segmented iterator, fold, deque
- factors-of-every-pass | Go through all passes of a fast Fourier transform; every item is multiplied by its factor. | twiddle, stockham, radix, butterfly, cooley-tukey
- functions-placed-for-the-start | Choose the order in which the functions of a program lie in the file. | startup, page fault, hot cold, profile guided, link order
- handle-passed-to-a-call | Pass a shared object with a count of its users to a function that only uses it during the call. | reference count, shared_ptr, borrow, refcount
- handlers-of-a-block-in-a-row | Call the handlers of a block of instructions, one after the other. | unroll, template, dispatch, threaded code
- inner-loop-with-modes | Draw spans of pixels when half a dozen mode flags decide what is done for each pixel, and the flags are the same for a whole span. | scanline, specialization, rasterizer
- kernels-for-two-directions | Predict a block along a slant from the column at its left, when a kernel for the row above exists already. | intra prediction, transpose, directional
- large-result-of-a-function | Return a large record from a function that chooses between two ways to fill it. | return value optimization, copy elision, out parameter
- limit-for-inlined-functions | Compile code that is made of many small functions in layers, so that few calls are left in the hot loops. | abstraction, monomorphization, code size, force inline
- long-number-over-one-word | Divide a long number by one word. | bignum, reciprocal, barrett, multiply-high, limb
- loop-with-asynchronous-steps | Run a loop of a few hundred turns, some of which must wait for a result. | await, suspend, event loop, coroutine
- mode-known-by-the-caller | A function gets a mode as an argument and tests it at each call, though every caller passes a constant. | constexpr, specialization
- nested-asynchronous-calls | Await a function that awaits another one, five levels deep, when every result is ready at once. | coroutine, tail call, state machine
- numbers-from-a-coroutine | One part makes numbers in a loop of its own, and another one takes them. | generator, ring buffer, yield, iterator
- numbers-of-ten-or-twelve-bits | Unpack numbers of 4 to 12 bits that lie in memory without gaps. | bit unpacking, bit-packed, frame of reference
- numbers-packed-into-ten-or-twelve-bits | Pack numbers of 4 to 12 bits into memory without gaps. | bit packing, frame of reference
- object-shared-by-all-calls | Let every call use an object that lives longer than all calls and that all threads share. | reference count, shared_ptr, borrow, refcount, singleton
- order-of-blocks-by-their-jumps | Put the blocks of a function into an order in which few jumps are taken. | block layout, branch probability, profile guided
- order-of-steps-with-few-registers | Choose the order of the steps of a block of code, when results that find no register must be stored and loaded again. | instruction scheduling, register pressure, spill
- parts-that-are-stepped-until-they-catch-up | A main loop brings several parts up to the present time; each has to do some steps, and is called through a pointer. | tick, function call, virtual call, scheduler
- permutation-driven-by-tables | Run the rounds of a permutation of 25 words, where each word goes to another place and is turned by its own number of bits. | keccak, sha3, in-place, lane
- pixel-format-chosen-at-run-time | Convert many pixels to a format that is chosen while the program runs. | function pointer, specialization, pixel format
- pointers-that-may-overlap | A loop multiplies a list by a number behind a pointer and writes to another list; the compiler must assume that the output can overlap the number. | aliasing, restrict, hoist, local copy
- product-of-complex-numbers | Multiply arrays of complex numbers. | complex multiply, nan, fma, isnan
- ranks-from-a-sorted-order | Give each row its rank when the sorted order of the rows is known; equal values share a rank. | dense rank, window function, ties, permutation
- read-fields-of-a-stream | Read commands with fields of 1 to 4 bytes from a stream and hand each one to a handler. | command buffer, unaligned, interpreter
- references-copied-with-a-record-of-changes | Copy references into an object or into local memory; for an object, a fence must come first and changed parts are marked for the collector. | write barrier, card mark, arraycopy
- scores-from-several-tables | Give each candidate of a list a score that is the sum of entries from several tables. | move ordering, history, chess
- several-running-values-behind-a-pointer | For each sample a short inner loop updates four running values in an array behind a pointer. | local variable, aliasing, accumulator
- shader-graph-on-a-small-interpreter | A graph of small operations (add, multiply, mix by a weight, noise) from an editor is turned into instructions, which an interpreter runs for every point. | node graph, constant folding, register allocation, vm
- short-compare-behind-a-pointer | Compare keys of 16 bytes with one wanted key inside a loop. | memcmp, uint128
- steps-over-parts-nobody-needs | Send the functions of a program through several costly steps; only those that can be reached from the start are wanted in the end. | dead code, reachability, linker, liveness
- steps-without-a-wait-between-them | Do four short steps after an asynchronous result, none of which waits for anything. | promise, future, continuation, scheduler
- sums-of-lists-with-different-widths | Add a list of bytes and a list of 16-bit numbers place by place into a list of 32 bits, and sum up both lists. | loop fusion, aliasing, widen, reduction, auto-vectorization
- timer-ticks-one-at-a-time | Advance a timer by several ticks, where switches tell what each tick has to do. | compile time, specialization, emulation, loop unswitching
- totals-in-a-struct | A loop writes a list and adds to totals that live in a struct behind a pointer. | aliasing, local copy, accumulator, hoist
- two-buffers-swapped-by-a-secret-bit | Swap two buffers or leave them as a secret bit says, without showing by time or addresses which of both was done. | conditional swap, side channel, cswap, montgomery ladder
- unmask-payload | Take the repeated mask of 4 bytes off the payload of a frame (WebSocket). | xor, unaligned, word
- value-through-asynchronous-layers | Pass a value of 32 to 512 bytes through four layers of a library to the function that uses it. | reference, memcpy, generic
- waker-that-fires-once | Wake a task when its event fires; the event keeps the handle by which the task is woken. | async, executor

Pages in other lists that use a technique of this lens: 49. The lines of ../../index/compiler-build.md name them.
