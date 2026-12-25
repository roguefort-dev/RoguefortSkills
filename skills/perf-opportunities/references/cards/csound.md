# Csound — technique cards (11)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### csound-NNN " csound.md

### csound-008 — Use an adaptive sort for data that arrives almost in order
Lens: algorithms · Source: Csound
Principle: Event lists are usually written nearly in time order. A sort whose work shrinks towards one pass on ordered input suits them better than one that always does the full amount.
Why it is faster: Smoothsort, a heap sort variant, needs about n steps on sorted input and never more than the order of n log n. It works in place on an array of pointers, so a linked list must be converted and relinked. Its inner loop is more complicated than that of a merge sort.
Applies elsewhere: Web / backend: Merging mostly ordered log lines or timestamps from several sources. • Native / systems: Re-sorting a list after a few keys changed, such as draw order by depth. • Audio / DSP / graphics: Scores and sequencer events are nearly sorted by start time. • Embedded: In-place sorting with a bounded worst case and no extra buffer beyond the pointers.
Watch out: Sorting pointers from scattered nodes gives no better memory order. Because equal items may swap places, include the original position in the comparison if ties matter.
Seen in Csound: a38972ff45 2010-03-12 Added a first version of smoothsort for the score, not yet correct and not yet built; a build option for it, off by default, followed on the same day (5c15b5dcc). • 7ab942fe3d 2010-03-16 Moved the smoothsort into the score sorting file, together with one function that defines the order of two events.
Where it doesn't help: for linked lists of up to 3,000 records in any order: see the path `linked-list-in-order`; finding the sorted runs and merging them was 0.99-27.7x as fast • for lists in random order: key and place packed in one integer and sorted was 1.85-12.4x as fast • it was clearly the fastest only for 300,000 scattered records of which 1% stood a few places late, there 1.44-3.11x as fast as merging sorted runs

### csound-011 — Unwrap phases with one correction per step
Lens: algorithms · Source: Csound
Principle: Neighbouring phase values are known only up to full turns. Add up the differences between neighbours, each brought into the range of half a turn by at most one correction. The inputs must lie within one turn.
Why it is faster: If each value is compared with the already unwrapped neighbour, the number of corrections grows along the row, and the whole row becomes quadratic. With wrapped differences every element takes constant time.
Applies elsewhere: Web / backend: Turn wrapped counters of a metrics source into a continuous series. • Native / systems: Encoder positions, sequence numbers, time stamps with roll-over. • Audio / DSP / graphics: Phase vocoders and pitch shifters. • Embedded: Read a hardware timer that wraps around.
Watch out: A difference of exactly half a turn is ambiguous, and rounding can make the two forms choose different directions. A real jump of more than half a turn cannot be recognised by either.
Seen in Csound: 21f730f924 2026-11-11 Replaced correction loops against the unwrapped neighbour with a running sum of wrapped differences in the time and pitch scaling opcodes. • 8a6c1138e0 2026-11-23 In builds that use single precision throughout (off by default), scaled each spectral bin once and reused it for the comparison with the next one, instead of scaling both partners of each pair.
Where it doesn't help: when the phase goes back and forth without rising: it tied with moving until it fits, 0.96-1.10x; counting whole turns and correcting in lanes was 1.10-6.34x as fast as this

### csound-016 — Count the nonzero values in a moving window and skip the work when there are none
Lens: laziness · Source: Csound · Also: TrueAudio Next
Principle: Keep a counter that rises when a nonzero value enters the window and falls when one leaves. At zero the result is known to be zero: clear the state once and do nothing until a sound arrives. Also skip updates in which the entering and leaving value are equal.
Why it is faster: Silence, which is common, costs two comparisons per sample instead of an update of all bins. Clearing also removes the rounding residue that a running sum would otherwise keep forever.
Applies elsewhere: Web / backend: Rolling statistics can return at once for idle periods. • Native / systems: Occupancy counters in front of bitmap scans. • Audio / DSP / graphics: Analysis and reverb stages during silence. • Embedded: Lets a sensor node skip its processing while the input rests.
Watch out: Real recordings rarely contain exact zeros; a threshold would be needed there and changes the result. The counter must start in agreement with the contents of the window. If the caller says which blocks have input, a counter does without looking at samples: set it to the length of the response at each block with input, count down without, skip at zero; 6.81-7.64x with sound for 10% of the time, but nothing (0.96-1.06x) if a connected channel sends zeros.
Seen in Csound: 2d838e9d23 2026-11-18 Skipped the update of the sliding transform when the entering and leaving sample are equal, in order to preserve the sums, according to the subject line. • 6062376280 2026-11-19 Counted the nonzero samples in the window, cleared the sums when the count reached zero and skipped updates while it stayed there. • Also seen in TrueAudio Next (tan-003): dd656c58c6 2019-12-16 `ProcessInternal` in `ConvolutionImpl.cpp` keeps `m_tailLeftOver` per channel. It is reset to the response length while input runs and reduced by the block size after the stop flag was given. Only channels that still run are put in the list for the convolution.
Where it doesn't help: when the window is never silent, or moves in long steps: it gained nothing, 0.92-1.00x and 0.59-1.61x of updating always • for signals with notes and pauses: see the path `weighted-sums-over-a-window-that-is-often-silent`; a flag for each block gained 2.3-6.9x, counting values 1.00-4.17x • when a unit has a long memory and pauses are shorter than it, such as a filter response of 48,000 samples: the whole window is seldom silent; a flag for each past block ran 4.58-6.71x faster

### csound-044 — Bind call parameters to the caller's storage once instead of copying them every call
Lens: compiler-build · Source: Csound
Principle: When a call site is fixed and runs again and again, the inner code can be pointed at the caller's variables during set-up. Each run then reads and writes those variables directly.
Why it is faster: The copy in and copy out around every run disappear, which matters most for whole signal blocks and arrays. The set-up has to patch every use of the parameter, and caller and callee now see each other's writes immediately.
Applies elsewhere: Web / backend: Resolve template variables to slots once per compiled template. • Native / systems: Works for interpreters and dataflow graphs with fixed connections. • Audio / DSP / graphics: Sub-patches can read the parent's signal blocks directly. • Embedded: Saves the RAM for local copies of every block.
Watch out: If the body writes to an input, the caller's value changes. Keep the copying form where the language promises value semantics or where the inner block length differs.
Seen in Csound: 1e8f98fee0 2024-02-19 Added pass-by-reference for new-style user-defined opcodes: during set-up a map from parameter names to the caller's pointers is built, and the argument pointers of the inner opcodes are set once. • ea51b965a4 2024-10-08 Merged this into the common set-up function; it is used only when the block size and sample rate equal those of the caller. • 862734077e 2025-11-15 Removed aliasing steps of that mechanism that had turned out to be unnecessary.
Where it doesn't help: when the called code does much work itself, such as 20 operations: the gain shrank to 1.18-1.27x, from 2.27-3.50x with 2 operations

### csound-053 — Turn a one-pole recursion into a weighted sum when only its last value is needed
Lens: simd · Source: Csound
Principle: A smoothing filter of the form y = a*y + b*x can be unrolled over a block. The final value is the old state times a power of a, plus the inputs weighted by falling powers of a. No intermediate output may be needed.
Why it is faster: Each step of the recursion waits for the previous one, while the terms of a sum can be computed in parallel lanes. The weights advance by a fixed factor per group. Numerical behaviour at extreme ranges differs, so a guarded fallback is needed.
Applies elsewhere: Web / backend: Exponential moving averages over a batch of measurements. • Native / systems: Polynomial hashes and checksums unroll in the same way. • Audio / DSP / graphics: Level meters and envelope followers report once per block. • Embedded: Useful with a multiply-accumulate unit; a table of weights is enough.
Watch out: The result differs from the recursion in the last bits. If a is very close to one or the inputs are extremely small, test the range first and use the plain recursion there.
Seen in Csound: f763863cab 2026-12-17 Added a level meter that fuses averaging, conversion to decibels and smoothing. The averaging is a weighted sum, with an AVX2 version and a scalar one, and falls back to the full routine for extreme values. The commit message reports about 16 times the speed of the equivalent chain of opcodes for blocks of 64 samples with AVX2.
Where it doesn't help: for 32 channels in blocks of 16, if sixteen sums are used: the plain recursion ran 1.09-1.19x faster; four sums gained 1.94-2.31x

### csound-072 — Hand over the latest value through three slots and one atomic index
Lens: concurrency · Source: Csound
Principle: If the receiver only needs the newest state, use three slots: one owned by the writer, one by the reader and one in exchange. Both sides swap their own slot index with the shared one. Carry a running count for events that must not be missed.
Why it is faster: Neither side ever waits or retries, and a record of any size passes through one atomic integer. Intermediate values are lost by design. It works for exactly one writer and one reader.
Applies elsewhere: Web / backend: Share the latest metrics or settings with a polling thread. • Native / systems: Renderers receive the newest game state this way. • Audio / DSP / graphics: Control values go to a file or audio thread that must not block. • Embedded: Pass sensor records from an interrupt handler to the main loop.
Watch out: Do not use it for messages that must all arrive; use a queue. The reader must not keep a reference to its slot beyond its next call.
Seen in Csound: 0cd4a38b76 2026-09-24 Replaced a spin lock around the pitch control of asynchronous sound-file playback with three control slots and an exchanged index. The record carries a cumulative count of steps, so a step is seen even if some updates are skipped.
Where it doesn't help: when only speed counts and a short wait at a lock is harmless: reads mostly tied with a lock, 0.85-2.60x, and with 4 KB writes did too, 0.92-1.37x

### csound-079 — Let a blocked task watch one unfinished predecessor at a time
Lens: scheduling · Source: Csound
Principle: A task that waits for several others sits in the watch list of just one that is unfinished. When that one ends, the task moves to another unfinished predecessor or becomes ready. One list node per task, allocated in advance, is enough.
Why it is faster: Workers do not have to test all blocked tasks again and again, and no memory is allocated while the graph runs. A finishing task must close its list atomically, so that nobody joins a list that will never be read again.
Applies elsewhere: Web / backend: Park a waiting request on one missing resource instead of polling all of them. • Native / systems: Job systems, build tools and futures with several inputs. • Audio / DSP / graphics: Audio graphs run thousands of times per second and must not allocate while they do. • Embedded: One node per task gives a fixed memory bound.
Watch out: A counter of open predecessors per task is simpler and also avoids polling, but every finished predecessor then has to visit all its successors. The marker must differ from an empty list.
Seen in Csound: 0ea5ec7545 2013-02-18 Gave every task one preallocated watch node and stored the dependencies as rows of bytes. • 78e671b42c 2013-02-26 Took the list of a finished task and installed the existing end marker in one compare-and-swap; before, the list was read and marked in two plain steps.
Where it doesn't help: with 8 threads and tasks that wait for dozens of others: see the path `tasks-that-wait-for-others`; a counter of open inputs for each task was as fast or up to 1.41x faster; waiting for whole layers was faster than both • with about two inputs for each task: it tied with counters of open inputs, 0.92-1.01x

### csound-092 — Let GPU threads add straight into the output instead of storing every part
Lens: gpu-rendering · Source: Csound
Principle: When thousands of threads each compute one contribution to a shared output, they can add it with an atomic operation. No table of all contributions and no second pass that sums them is needed.
Why it is faster: The second kernel and its reads of parts times samples values disappear. Atomic additions to the same address are serialised, so this works best when neighbouring threads write to different samples.
Applies elsewhere: Web / backend: Rarely relevant outside of GPU analytics. • Native / systems: Histograms, scatter-add and splatting on graphics hardware. • Audio / DSP / graphics: Additive synthesis with thousands of partials, particle density maps. • Embedded: Applies only to parts with a programmable accelerator.
Watch out: The order of atomic additions varies, so floating-point sums are not reproducible bit by bit. With few output cells and many parts, contention can outweigh the gain; reduce within groups first.
Seen in Csound: 7aa4d4241b 2014-04-16 Changed the CUDA additive synthesis to add each partial into the output with atomic additions and removed the mixing from the second kernel; the same commit moved its data from the engine's number type to single precision. The CUDA opcodes were later moved out of the main repository.
Where it doesn't help: if the device has no atomic addition of floats, so that each lane loops over compare and swap: use `tan-010` (Accumulate scattered values as fixed-point integers, and clear while converting); integers scaled by a power of two ran 2.44-2.46x faster with 65,536 cells and 391-522x with 64 • when the output has only a few cells, such as 1 or 16: counted: adding inside each group of threads first moved 4-61 times fewer words • when the memory for a table of all parts is no concern: counted: it moves as many words as the table and saves only memory

### csound-095 — Update a sliding Fourier transform from the entering and leaving sample
Lens: signal-processing · Source: Csound
Principle: If the analysis window moves by one sample, each frequency bin changes only by the difference of the new and the oldest sample, followed by a fixed rotation. There is no need to transform the whole window again.
Why it is faster: The work per sample is proportional to the number of bins, while a fast transform needs that times the logarithm of the size. This wins only when a result is wanted every few samples. Rounding errors build up in the recursion.
Applies elsewhere: Web / backend: Rolling averages and variances update from the entering and leaving value. • Native / systems: Any aggregate over a moving window that has an inverse. • Audio / DSP / graphics: Spectral effects with very short hops, tone detection. • Embedded: Track a few frequencies in a sensor signal without a full transform.
Watch out: The rotation in the snippet has magnitude one only up to rounding, so errors never fade. Recompute from the window now and then, use a factor slightly smaller than one, or sum with fixed periodic coefficients.
Seen in Csound: c585f477a7 2007-07-06 Added the set-up of a sliding analysis for the phase vocoder, compiled only with a beta switch, and chosen when the hop is shorter than a block or below ten samples. • 297fd93f82 2007-07-06 Added the per-sample update of all bins, with window functions applied as short sums of neighbouring bins. • e7b597a0f0 2007-09-09 Put the code under its own build switch. • f12dca19f2 2026-11-18 Rewrote the update with compensated sums and periodic coefficients, because the recursion drifted.
Where it doesn't help: when a spectrum is wanted only every quarter of a window: from 256 samples on, transforming the whole window was faster; updating ran at 0.16-0.92x of it, and at 1.30-1.73x with 64 samples • when the slow drift of 32-bit sums is not acceptable: 64-bit floats cut the error from 4e-6 to 3e-14 and took 1.24-1.96x as long

### csound-098 — Solve a least-squares fit once and apply it as fixed weights
Lens: signal-processing · Source: Csound
Principle: Fitting a polynomial to equally spaced samples is linear in the samples. The value of the fit at a fixed position is therefore a weighted sum with weights that never change. Compute the weights once by fitting unit impulses.
Why it is faster: Each output costs one multiplication per window sample instead of the solution of a system of equations. The weights hold only for one combination of window length, order and position.
Applies elsewhere: Web / backend: Smooth monitoring curves with fixed weights. • Native / systems: Any fixed linear estimator: interpolation, prediction, resampling. • Audio / DSP / graphics: Noise reduction and derivatives of control signals. • Embedded: Compute the weights on the host and store them as constants.
Watch out: High orders with long windows are badly conditioned; solving through the plain normal equations gives wrong weights there. Weighted sums and direct fits differ in the last bits.
Seen in Csound: 346cc74f87 2026-07-30 Added a Savitzky-Golay smoothing filter, which replaces each sample by the centre of a fitted polynomial. The coefficients are computed at initialisation; each output is one weighted sum. • 9b80e44067 2026-12-06 Built the coefficients without double precision in single-precision builds, using recurrences for polynomials that are orthogonal on the grid.
Where it doesn't help: for long windows, such as 101 samples: see the path `polynomial-fitted-to-each-window`; moving sums gained 10.4-11.4x over a fit for each window, fixed weights 2.5-3.1x • when many neighbouring outputs are wanted: see the path `polynomial-fitted-to-each-window`; computing them side by side with the same weights gained 12.7-25.6x, one after the other 2.39-5.30x

### csound-101 — Reuse the enclosing error handler instead of setting one up per block
Lens: platform · Source: Csound
Principle: If the caller already has a place where fatal errors land, an inner routine that runs very often does not need its own. Register the clean-up to do and let the error travel to the outer handler.
Why it is faster: Saving a jump context stores the processor registers each time, although errors are rare. The inner routine must not leave anything half done that the outer handler does not know about.
Applies elsewhere: Web / backend: Catch errors once per request, not once per row. • Native / systems: Interpreters, parsers and plugin hosts written with non-local jumps. • Audio / DSP / graphics: Performance calls for small blocks run thousands of times per second. • Embedded: Saving a full register context is costly on small cores with many registers.
Watch out: Never jump out of a routine that other threads are waiting for. In languages with table-based exceptions, entering a try block is usually free already, and this change gains nothing.
Seen in Csound: 5ad6223541 2026-12-04 Let blocks with a single active note use the error landing of the enclosing performance call instead of saving a jump context for each block. Blocks distributed over several threads keep their own, because every worker has to finish the barrier.
Where it doesn't help: for blocks of about 10 steps of work and more: it gained nothing, 0.97-1.04x • in languages with table-based error handling: a handler of its own for each block costs just as little
