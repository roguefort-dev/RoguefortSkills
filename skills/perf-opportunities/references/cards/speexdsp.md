# speexdsp — technique cards (39)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### speexdsp-NNN " speexdsp.md

### speexdsp-001 — Run the expensive linear system once on an impulse, then superpose
Lens: algorithms · Source: speexdsp
Principle: If every candidate or update goes through the same linear, time-invariant process, run that process once on a single impulse. Each later answer is a sum of scaled, shifted copies of the stored response. The process must be linear and must stay fixed while the response is in use.
Why it is faster: A chain of recursive filters costs work proportional to its order for each sample, and each output depends on the one before. The superposed form costs only a short multiply-add loop with no feedback, so it vectorises. When an input touches only a few samples, only those few are added instead of filtering the whole block again.
Applies elsewhere: Web / backend: Pricing or attribution models that are linear: store the effect of one unit and scale it per request. • Native / systems: Linear solvers and simulations with many right-hand sides that differ in a few entries. • Audio / DSP / graphics: Analysis-by-synthesis encoders, reverb and room models, light transport. • Embedded: Control loops: store the step response and predict by adding scaled copies.
Watch out: Any saturation, rounding or parameter change inside the chain breaks linearity. Recompute the response whenever the coefficients change, and start the chain from zero state when measuring it. Floating-point results differ in the last digits.
Seen in speexdsp: ad681112c6 2002-04-12 Listed as a better algorithm for updating the target. One impulse is filtered per subframe; codeword responses and target updates then come from short convolutions with it instead of three filter passes each. • d8c025badb 2002-10-23 Computes the impulse response of the combined filter once for the whole subframe and hands it to the pitch search as well as the codebook search. • 62155ea41d 2004-01-18 With the filter chain gone from the loop, the convolution that builds all codeword responses could be moved to a separate SSE routine.

### speexdsp-002 — Derive the next shifted candidate from the previous one
Lens: algorithms · Source: speexdsp
Principle: When candidate inputs are the same signal at consecutive offsets, moving by one offset shifts the input and brings in one new sample. For a linear, time-invariant filter the output does the same: shift the previous output and add the new sample times the impulse response.
Why it is faster: The full filter runs for the first candidate only. Every other one costs one copy and one scaled add of length n, whatever the filter order. Both loops have no feedback, so they vectorise, while the recursive filter does not.
Applies elsewhere: Web / backend: Sliding aggregations: move the previous window and add only the new element's contribution. • Native / systems: Block matching or template search where neighbouring offsets share almost all their input. • Audio / DSP / graphics: Pitch, delay and echo-path searches over consecutive lags. • Embedded: Fits processors with a multiply-accumulate unit and little program memory.
Watch out: Rounding error is passed from candidate to candidate, so restart with a full filter run after a fixed number of steps, above all in fixed point. The recurrence needs lags in order, which rules out evaluating them independently in parallel.
Seen in speexdsp: d8c025badb 2002-10-23 Only the first of the three pitch taps goes through the perceptual filter. The other two are the previous result moved by one sample plus the new first sample times the shared impulse response.

### speexdsp-003 — Split a squared distance into a dot product and stored energies
Lens: algorithms · Source: speexdsp
Principle: The squared distance |x - c|^2 equals |x|^2 - 2 x.c + |c|^2. In a search over fixed candidates, |c|^2 can be stored and |x|^2 is the same for all, so ranking needs only half the stored energy minus the dot product.
Why it is faster: The inner loop drops from subtract, multiply and add to a single multiply-accumulate, which every DSP and vector unit does in one instruction. The full distance can still be recovered later by adding the shared term once. The cost is one stored number per candidate.
Applies elsewhere: Web / backend: Nearest-neighbour search over embeddings: store item norms and compute only dot products. • Native / systems: k-means, colour quantisation, vector databases. • Audio / DSP / graphics: Vector quantisers in speech and audio codecs. • Embedded: Lets a MAC unit do the whole inner loop.
Watch out: Subtracting large, nearly equal terms loses precision when x is very close to a candidate and both are far from zero. The recovered distance can then come out slightly negative, so clamp it before taking a square root. Measured for this catalogue on a Ryzen 9 7900X: only 0.77-1.07x in scalar code and 0.9-1.4x with vectors.
Seen in speexdsp: 4dd037890e 2002-07-20 Collected the search loops into one n-best routine. It starts from half the stored codeword energy and subtracts the dot product, where the old loop added the full energy and doubled each product. • 0eb0f99145 2005-06-07 Removed the step that rebuilt the residual and squared it for each candidate. The total error became previous distance + search result + half the target energy, which is computed once per target.

### speexdsp-004 — Store one half of a symmetric set and read the sign from the score
Lens: algorithms · Source: speexdsp
Principle: If the candidate set holds both c and -c, store only c. The dot product with -c is just the negated dot product, so its sign tells which of the two is better and its magnitude is the score of the winner.
Why it is faster: One evaluation settles two candidates, which halves the multiply-accumulate work, the table size and the cache traffic. The sign becomes one extra bit of the index. The set has to be designed to be symmetric, which costs little for data centred on zero.
Applies elsewhere: Web / backend: Matching against pairs of opposite features or directions: score one and take the sign. • Native / systems: Hash or projection tables where a vector and its negation share a bucket. • Audio / DSP / graphics: Shape-gain quantisers, symmetric wavetables, mirrored filter banks. • Embedded: Halves the ROM needed for a codebook.
Watch out: When several candidates score the same, the halved search may pick a different one from the full search, so fix the tie rule if encoder output must match bit for bit. Decoder and encoder must agree on how the sign bit is packed.
Seen in speexdsp: 5622ee5a1d 2002-06-07 Turned the high-band codebook into a shape-sign codebook, "reducing search by a factor two". The search flips the sign of the correlation when that helps and stores one sign bit per sub-vector.

### speexdsp-005 — Shortlist with a cheap proxy, then score the survivors exactly
Lens: algorithms · Source: speexdsp · Also: x264
Principle: When the real objective is expensive, rank all candidates by a cheap score that correlates with it, keep the best N, and run the real evaluation on those alone. Make N a setting, so one parameter trades quality for time.
Why it is faster: The cost changes from candidates times the exact cost to candidates times the cheap cost plus N times the exact cost. With N fixed, the expensive part no longer grows with the search range and has a known upper bound. The answer is approximate: a good candidate can be lost in the first pass.
Applies elsewhere: Web / backend: Two-stage retrieval: an index or small model picks candidates, a costly ranker orders them. • Native / systems: Motion estimation, collision detection, query planning with estimated costs. • Audio / DSP / graphics: Pitch or tempo detection, codec mode decision. • Embedded: Bounds the worst-case time, which helps with real-time deadlines.
Watch out: Measure how often the exact winner is on the shortlist using real data; a proxy that is biased in one region fails there every time. Keep the candidates in their original order if ties must resolve as before. The shortlist can also be everything within a margin of the best cheap score.
Seen in speexdsp: feef4b30f8 2002-04-24 Made the first pitch search open-loop: it correlates the signal with its own past instead of synthesising every lag. • a3806ef9e0 2002-06-07 Added an n-best open-loop search "to speed up the closed-loop search". Three lags survive and only those are filtered and quantised. • 8e56f00e26 2005-02-03 Ties the number of survivors to the complexity setting, at least 1 and at most 10, with a new lowest level that takes further shortcuts. • Also seen in x264 (x264-004): 8d09ebe2e8 2008-01-27 Added an exhaustive search on the transformed metric that first filters by SAD with a moving threshold and a bounded shortlist, then evaluates only the survivors with SATD. • 429e060301 2005-11-22 Skipped rate-distortion evaluation of modes whose SATD exceeded 3/2 of the best. • 8aa294381e 2006-04-24 Checked SATD before the rate-distortion cost of every mode; +1% speed at -m1, +3% at -m4, +8% at -m6 and +20% at -m7. • 48c2e935e3 2005-10-15 Used SAD instead of SATD for the half-pixel stage and kept SATD for the final stage.

### speexdsp-006 — Compute a smooth, costly function on coarse bands and interpolate
Lens: algorithms · Source: speexdsp
Principle: When the result varies slowly along an axis, evaluate it at a few representative points and interpolate to full resolution. Space the points by where detail matters, for example evenly on a perceptual scale. Only cheap linear work remains per element.
Why it is faster: Square roots, divisions and exponentials run a few dozen times instead of once for each of several hundred elements. Expanding needs two multiply-adds per element. Averaging into bands also lowers the noise in the inputs, though sharp local features are lost.
Applies elsewhere: Web / backend: Compute prices, quotas or forecasts per segment and interpolate per item. • Native / systems: Volumetric lighting and ambient occlusion at low resolution, then upsample. • Audio / DSP / graphics: Noise suppression, equaliser and compressor gains per band. • Embedded: Reduces the calls to slow maths routines without an FPU.
Watch out: Narrow tones or edges inside one band share its gain. Keep a full-resolution mode to compare against. When the function is a ratio, summed inputs work as they are; otherwise divide by the band weight first.
Seen in speexdsp: 001d670ddb 2006-10-24 Added a switch between a gain for every frequency ("best") and gains on Bark bands that are interpolated ("faster"). • af04490097 2006-11-05 Brought the fast band-based gain to fixed point.

### speexdsp-007 — Track a sliding minimum with two running values
Lens: algorithms · Source: speexdsp
Principle: To follow the minimum over roughly the last L steps, keep one minimum for the answer and one for the current block. At each block boundary the answer restarts from the block minimum, and the block minimum restarts from the new value.
Why it is faster: An exact window stores L values per track and rescans them or maintains a queue. Two values and two compares per step replace that, whatever L is, with no data-dependent branches, so many tracks run in vector lanes. The window length then varies between L and 2L steps.
Applies elsewhere: Web / backend: Baseline latency per host over the last minutes, for thousands of hosts. • Native / systems: Round-trip-time minimum in congestion control, depth pyramids over time. • Audio / DSP / graphics: Noise floor estimation, peak-hold meters (with maximum). • Embedded: Two words of state per channel instead of a ring buffer.
Watch out: A rise in the true minimum is noticed only after one to two blocks, so choose L from the slowest reaction you accept. If you need an exact window, use a monotonic queue instead. Seed both values from the first sample.
Seen in speexdsp: 248d89e7ac 2003-09-16 Added the noise tracker of the preprocessor: a smoothed power per frequency, a minimum and a temporary minimum, swapped every 80 frames.

### speexdsp-008 — Keep only the K most extreme samples of each sub-window
Lens: algorithms · Source: speexdsp
Principle: If a decision depends only on the worst few events, such as the latest arrivals, keep a short sorted list of those plus a total count. Split the time window into a few sub-windows with a list each, expire the oldest by reusing its slot, and merge the lists when you need an answer.
Why it is faster: Most samples fail one compare against the end of a full list and cost nothing more. Memory is K entries per sub-window rather than one per event. Expiry clears one counter instead of removing entries one at a time, and the merge walks sorted lists only as far as needed.
Applies elsewhere: Web / backend: Tail latency and slowest-request reports over a sliding window. • Native / systems: Top scores per time slice in monitoring or games. • Audio / DSP / graphics: Peak statistics for limiters, adaptive playout delay. • Embedded: Bounded memory regardless of packet rate.
Watch out: K must cover the largest share of outliers you will ever ask about; beyond it the data is gone. After a change of reference, such as moving the playout point, add the same offset to all stored values to keep the order.
Seen in speexdsp: 09dfc4929e 2007-11-12 Added timing buffers for the network jitter buffer: a sorted list of the latest packets, an early exit for packets that cannot enter, and a merge over three buffers. • e9d7987004 2007-11-15 Switched the jitter buffer to this method. A field named for the sub-window size carries the comment "for faster computation".

### speexdsp-009 — Compute only the early part of a decaying response
Lens: algorithms · Source: speexdsp
Principle: The response of a stable filter fades, so its late part adds little. In a low-effort mode compute the first half, or stop at a bound, and treat the rest as zero. This suits results that only steer a decision, not ones that are heard or stored.
Why it is faster: Recursive filtering cannot be parallelised easily, so cutting its length saves time directly. The bound is a single number that maps to a quality setting. The error is limited by the energy in the part left out, which depends on how fast the filter decays.
Applies elsewhere: Web / backend: Attribution or decay models: ignore events older than a few half-lives. • Native / systems: Cutting light bounces or particle influence at a distance. • Audio / DSP / graphics: Low-effort encoder modes, previews of reverb. • Embedded: Caps the work per block on slow parts.
Watch out: Filters with sharp resonances decay slowly, so a fixed bound fails on tonal input; derive it from the filter if you can. The true filter state must still be advanced over the full block, or errors carry into the next one.
Seen in speexdsp: 0f5e096c85 2005-02-08 At complexity 0 the synthesis response is computed for half a subframe and the rest is set to zero. The same commit went back to full length for the ringing, describing that as less aggressive. • 3ae3486e0c 2005-02-09 Added a build option that applies the same bound to the ringing.

### speexdsp-010 — Rank candidates on every second sample
Lens: algorithms · Source: speexdsp
Principle: When a sum is only used to compare candidates, estimate it from a regular subset of the terms. This works for smooth, low-pass data, where neighbouring terms carry nearly the same information. Use the full sum for the values you keep.
Why it is faster: Half the multiplies and loads disappear, and the candidate order rarely changes when the data is oversampled. If the data has content near the top of its band, the subset aliases and the ranking can be wrong.
Applies elsewhere: Web / backend: Approximate counts or A/B readings from sampled rows. • Native / systems: Block matching with subsampled pixels for a first pass. • Audio / DSP / graphics: Pitch, tempo and delay search on low-passed audio. • Embedded: A quick way under a cycle limit.
Watch out: If the ranking uses energy as well, subsample it in the same way or the ratio is off. The lag resolution is unchanged, unlike with decimated signals, so the number of candidates stays the same. Compare the choices with the full search on real recordings. Measured for this catalogue on a Ryzen 9 7900X: 2-2.8x faster in scalar code, but only 0.25-0.6x the speed of the full sum with vectors.
Seen in speexdsp: 4eb471c386 2005-02-09 Adds "a shortcut to skip every second sample in open-loop pitch" to the ARM correlation, behind a build option. • 1525eeb086 2006-06-06 The same attitude to precision elsewhere: root searches whose result is quantised coarsely went from 15 and 11 bisection steps to 10.

### speexdsp-011 — Let the inner loop grow with the known non-zero part
Lens: algorithms · Source: speexdsp
Principle: When small factors are multiplied together one by one, the partial product starts short and grows by a fixed amount per stage. Run each stage only over the terms that can be non-zero, and write known end values directly.
Why it is faster: Clocking an impulse through a full cascade computes every stage for every output, most of it multiplying zeros or producing known values. Limiting the range leaves a triangle, about half of the rectangle, with no tests. It relies on the structure alone, not on the data.
Applies elsewhere: Web / backend: Expanding probability distributions of sums: the support grows per item. • Native / systems: Triangular solves and banded matrices. • Audio / DSP / graphics: Building filters from pole or zero pairs, binomial windows. • Embedded: Fewer multiplies on cores with slow multipliers.
Watch out: Such products are often symmetric as well; computing one half and mirroring it saves again but changes rounding. In fixed point the middle coefficients grow quickly, so check the head-room for the largest order.
Seen in speexdsp: 407cbfd120 2006-06-05 Rewrote the conversion from spectral pairs to filter coefficients. The message says it removes "a bunch of multiplications by zero"; the first and last non-zero values of each row are filled in directly.

### speexdsp-012 — Rank by index first; build state only for the winners
Lens: laziness · Source: speexdsp
Principle: In a beam or n-best search, let the inner loop record only a score, a parent number and a choice. Copy histories and update residuals after the loop, once for each survivor.
Why it is faster: The inner loop looks at parents times choices, while only N results survive. Building the full state on every temporary improvement copies arrays that a better candidate soon overwrites. Deferring it bounds the copying to N states per stage and leaves only three small fields to shift during insertion.
Applies elsewhere: Web / backend: Query plans or search results: rank identifiers, then fetch the full rows for the page shown. • Native / systems: Beam search in decoders, path finding, move generation in games. • Audio / DSP / graphics: Trellis quantisation and codec parameter search. • Embedded: Keeps large arrays out of the hot loop when RAM is slow or scarce.
Watch out: The old generation has to stay unchanged until every survivor is built, because several may share one parent; use two buffers and swap them. The score must be computable without the full state.
Seen in speexdsp: 3fcf5f9a59 2002-10-22 First step: update only the part of the target needed for the error, and the rest "only if it's worth it". • ae371dc53a 2005-02-09 Sends a beam of width 1 to a separate routine that has no lists or parent bookkeeping at all. • 48cb532021 2005-06-08 Titled "Doing a lot less useless work for complexity > 1". The loop stores the parent and codeword index; targets and index histories are built after it. • ae9f4313b6 2005-06-08 Builds each survivor directly in its final slot instead of in a temporary that is copied.

### speexdsp-014 — Record side data only where a consumer provided a place
Lens: laziness · Source: speexdsp
Principle: If one component keeps a full buffer just in case another asks for it later, turn the relation round. The consumer registers a destination, and the producer writes there while the values are at hand. No registration means neither memory nor copying.
Why it is faster: The buffer moves out of every instance that has no such consumer. Where there is one, data is written once to its final place instead of being stored and copied out by a later query. The remaining cost is one test of a pointer per block.
Applies elsewhere: Web / backend: Tracing or audit hooks that cost nothing until someone subscribes. • Native / systems: Optional debug views or depth output from a renderer. • Audio / DSP / graphics: Send buses and analyser taps on audio nodes. • Embedded: Removes always-on buffers from each instance.
Watch out: The destination must stay valid until it is unregistered, so clear the pointer when the consumer goes away. Values are now written during processing, so the consumer must not read a half-filled frame.
Seen in speexdsp: 4fc6573ebc 2006-04-10 Replaced a frame-sized array in the encoder and decoder state with an optional pointer set by the layer that needs the data. The message reports 1.2 kB saved for the pair.

### speexdsp-015 — Clear each output byte when you reach it, not the whole buffer
Lens: laziness · Source: speexdsp
Principle: A bit writer that ORs bits into place needs zeros ahead of it, but only in the byte it is about to fill. Clear the first byte on reset and the next one whenever the position moves on. The rest of the buffer may hold old data.
Why it is faster: Reset becomes constant time instead of proportional to the capacity, and growing the buffer no longer needs a clearing pass. The one extra store per byte goes to a line that is about to be written anyway.
Applies elsewhere: Web / backend: Bitmaps and serialisers with large reusable buffers. • Native / systems: Pools: initialise a slot when it is handed out. • Audio / DSP / graphics: Audio and video bitstream writers. • Embedded: Avoids long clearing loops in time-critical code.
Watch out: The clear after the last byte needs one byte of room, so check the capacity first. Do not send bytes past the write position: they hold old data. Writing whole words from an accumulator avoids the problem altogether. Measured for this catalogue on a Ryzen 9 7900X: a word accumulator was 1.65-1.9x faster.
Seen in speexdsp: 95cdaf4540 2005-02-05 Three loops that cleared the whole packing buffer became a single store, and the pack routine clears the next byte when it moves on. • c336a88f4c 2006-11-23 Removed the clearing of the buffer after it is enlarged, noting that only the first byte needs it.

### speexdsp-017 — Apply a costly correction to one part per step, in rotation
Lens: amortization · Source: speexdsp
Principle: If each of M parts drifts slowly out of a constraint, you do not have to correct all of them on every step. Correct one part per step and move on to the next. Parts that matter more can be visited every time.
Why it is faster: The cost per step changes from M corrections to one or two, and it is the same on every step, so there is no periodic peak that could miss a deadline. Each part is at most M steps stale. That is acceptable when the drift per step is small compared with the tolerated error.
Applies elsewhere: Web / backend: Refresh one shard or cache segment per tick instead of all at once. • Native / systems: Incremental garbage collection, one BVH subtree refit per frame. • Audio / DSP / graphics: Adaptive filters, meters that recompute one band per block. • Embedded: Keeps the worst-case time per interrupt flat.
Watch out: Results differ from the full version, so confirm that the slower correction still converges when the input changes fastest. Update all parts in one step if you need a consistent snapshot. Use the counter modulo the part count carefully when M is 1.
Seen in speexdsp: 008ccf3c3b 2003-08-21 The echo canceller limits its filter weights in the time domain for one block per frame, chosen by a frame counter modulo M, instead of transforming all M blocks back and forth. • 31817a4307 2006-08-16 Later form: the first block is constrained on every frame and one other block in turn.

### speexdsp-018 — Pick a full table or an interpolated one by comparing their sizes
Lens: lookup-tables · Source: speexdsp
Principle: If a parameter takes only a few distinct values, store the exact coefficients for each one. If it takes many, store a coarse table and interpolate. Work out both sizes at set-up time and choose the full table when it is no larger or fits a budget.
Why it is faster: The full table needs one multiply per tap, while cubic interpolation needs four, so the exact table is faster and more accurate whenever memory allows. The trade is table size and set-up time: rows equal the reduced denominator of the ratio, which can be 2 or can be many thousands.
Applies elsewhere: Web / backend: Materialise a report per customer when there are few, and compute on demand when there are many. • Native / systems: Shader variants or gamma tables: exact for few inputs, interpolated for many. • Audio / DSP / graphics: Resamplers, oscillators with a fixed set of notes. • Embedded: Lets one build adapt to the available RAM.
Watch out: A full table that spills out of the L1 or L2 cache can be slower than interpolation from a small one. Rebuilding on each rate change may be too slow for a real-time thread. Check the size product for overflow. Measured for this catalogue on a Ryzen 9 7900X: the full table was 4-17x faster than interpolation, even at 25 MB.
Seen in speexdsp: 08c0547eba 2007-01-20 Introduced the interpolated table for ratios with a large denominator, next to the direct one. • 4b8496b744 2007-04-01 Halves the oversampling for each octave of downsampling, since the longer filter is then sampled finely enough with equal precision. • 0280b02484 2011-09-01 Option to use the full table far more often: the number of multiply-accumulates "drops to one quarter" for a few kB more memory and a costlier initialisation. • ac8098e51e 2013-12-06 Chooses the direct table when the denominator is no larger than the oversampling factor, so it never takes more memory.

### speexdsp-019 — Divide out the steep part so a tiny table is enough
Lens: lookup-tables · Source: speexdsp
Principle: If a costly function has a singular or steep factor that is cheap to compute, tabulate only the smooth remainder. Interpolate linearly inside the useful range and switch to the asymptotic formula beyond it.
Why it is faster: The error of linear interpolation grows with curvature, so a smooth remainder needs few entries while the raw function would need a dense table near its steep end. The asymptote keeps the table finite. The cost becomes one lookup, one square root and one divide instead of several power calls or a series.
Applies elsewhere: Web / backend: Pricing or scoring curves with a known steep term, such as 1/sqrt(t). • Native / systems: Special functions in physics and statistics code. • Audio / DSP / graphics: Noise-reduction gain rules, companding curves. • Embedded: A 21-entry table fits in any ROM.
Watch out: Check the seam where the table hands over to the asymptote: a jump there can be audible or break monotonic behaviour. Reject negative or not-a-number input before converting it to an index.
Seen in speexdsp: ab37561d86 2003-09-17 Replaced approximations built from power functions with a 21-entry table divided by a square root, for a confluent hypergeometric gain function, and an asymptotic formula beyond the table.

### speexdsp-020 — Insert into a small top-N list from the worst end
Lens: branching-fast-paths · Source: speexdsp
Principle: Keep the best N as a sorted array and test each new score against the worst entry first. If it qualifies, move entries down one at a time from the tail until its place is found, so that comparing and shifting are the same loop.
Why it is faster: Most candidates fail the single test against the tail and cost one predictable branch. For the rest, one pass replaces a search from the front followed by a second loop that shifts. New entries tend to land near the tail, so the combined loop is usually short.
Applies elsewhere: Web / backend: Top-10 queries, slowest-request lists, leaderboards per shard. • Native / systems: k-nearest-neighbour candidates, beam search. • Audio / DSP / graphics: Keeping the strongest peaks of a spectrum. • Embedded: Needs no heap and no allocation; suits N up to a few tens.
Watch out: For large N a heap wins, since each insertion here can move N entries. Use a strict comparison so equal scores keep their first-come order. Guard the unused slots while the list is filling. Measured for this catalogue on a Ryzen 9 7900X: 0.78-0.99x when scores keep improving; from N = 64 a heap was up to 5x faster.
Seen in speexdsp: 6154357aa0 2002-12-15 Contributed patch that rewrote the insertion in both n-best searches this way. The message reports up to a 10-15% speed improvement at higher complexity settings.

### speexdsp-027 — Advance a rational position with precomputed whole and fractional steps
Lens: cpu-microopt · Source: speexdsp
Principle: Walking through input at a ratio num/den needs a whole index and a remainder for each output. Reduce the ratio by its greatest common divisor, split the step once into a quotient and a remainder, then add both and carry at most once per output.
Why it is faster: An integer divide and modulo per output are replaced by two adds, one compare and one subtract. The arithmetic is exact, so the position never drifts however long the stream runs, unlike an accumulated floating-point step.
Applies elsewhere: Web / backend: Spreading n items evenly over m buckets or ticks without rounding drift. • Native / systems: Line drawing, image scaling, timer and baud-rate generation. • Audio / DSP / graphics: Sample-rate conversion, tempo clocks. • Embedded: Runs on cores without a divider.
Watch out: When the ratio changes in mid-stream, rescale the current fraction to the new denominator or the output will click. The carry test handles one wrap only, which is enough because both terms are below den. Watch the product when rescaling: it can exceed 32 bits. Measured for this catalogue on a Ryzen 9 7900X: 1.5-2.4x faster; a fixed-point phase was 4-7x faster still, but up to 1.3% of its indexes were one too low.
Seen in speexdsp: b9c5809cc8 2007-01-15 The resampler started with an exact position held as an integer sample and a numerator. • 5ee063428c 2007-01-22 Stored the whole and fractional advance in the state when the rate is set, leaving no division in the outer loop. • d08a144627 2016-02-03 Replaced trial division over a small range with Euclid's algorithm when reducing the ratio.

### speexdsp-029 — Transform away a vertical slope before fitting a polynomial
Lens: cpu-microopt · Source: speexdsp · Also: meshoptimizer
Principle: Polynomials fit badly where a function has an infinite slope. If the function behaves like a square root there, fit its square instead and take the root at the end. Use symmetry to map the other half of the range onto the same fit.
Why it is faster: The arc cosine near 1 behaves like the square root of 2(1-x), so its square is almost a straight line and needs three coefficients. A direct polynomial of the same order has large errors at that end, or needs range splitting. The price is one square root, which may itself be a cheap approximation.
Applies elsewhere: Web / backend: Fits of quantities that start with infinite slope, such as diffusion or saturation curves. • Native / systems: Angle between vectors in graphics and geometry. • Audio / DSP / graphics: Converting line spectral pairs, phase recovery. • Embedded: Three constants instead of a table.
Watch out: Rounding can push the argument slightly past 1, which makes the inner value negative, so clamp first. The mirrored halves meet at zero only as well as the fit does there: check for a small step. Suits weights in a sum, not values whose errors accumulate.
Seen in speexdsp: e5a0b5df1c 2003-11-07 Fixed-point arc cosine for converting filter roots to angles: the argument is mirrored to one half, a cubic in 1-x is evaluated and the integer square root applied. • Also seen in meshoptimizer (meshopt-057): 0517ef10fc 2026-04-20 Replaced acos for corner-angle weights by square root times a second-degree polynomial with coefficients tuned to minimise error; the library call had been a noticeable share of run time.

### speexdsp-030 — Fold the input by symmetry and use a polynomial in the square
Lens: cpu-microopt · Source: speexdsp
Principle: An even function needs only even powers, so evaluate the polynomial in x squared. If the function also mirrors about a point, fold the upper half of the range onto the lower half and flip the sign. Four coefficients then cover the full range.
Why it is faster: Halving the range shrinks the error of a given polynomial order dramatically. The fold costs one compare and one subtract, and the rest is a short multiply-add chain that can be inlined and vectorised, unlike a library call that must handle every argument.
Applies elsewhere: Web / backend: Angles that are known to be in range: headings, day-of-year seasonality. • Native / systems: Rotation set-up, procedural animation. • Audio / DSP / graphics: Oscillators, window functions, spectral pair conversion. • Embedded: Works in 16-bit fixed point with a rounding multiply.
Watch out: It is valid only on the stated range: without the fold the same coefficients are off by up to 0.11 at half a turn. The value at zero is slightly below one, which matters if code tests for exactly 1.
Seen in speexdsp: cba471c8cb 2003-11-01 Fixed-point version with the same structure. • 0d9e07bf1e 2004-01-17 Replaced the library cosine in the float build with a four-coefficient approximation folded at a quarter turn. • f7516e19fb 2004-01-18 Around the same conversion, the cosine of each root was moved out of a double loop, so it is computed once per root.

### speexdsp-031 — Use a small private float only where the range is huge
Lens: cpu-microopt · Source: speexdsp
Principle: In integer code, values such as energies, products of energies and adaptation rates may span more than 32 bits. Store just those as a 16-bit mantissa with an exponent. Keep the bulk data in plain integers and convert at the boundary.
Why it is faster: A multiply is one 16-bit product and an add of exponents; the full rules of IEEE floats, such as rounding modes, infinities and denormals, are left out. It is much cheaper than emulated floats and avoids 64-bit arithmetic. The precision is about 15 bits, enough for control values.
Applies elsewhere: Web / backend: Compact counters and rates stored as mantissa and exponent. • Native / systems: Shared-exponent colour formats, block floating point. • Audio / DSP / graphics: Energies and step sizes in adaptive filters. • Embedded: The main use: processors without floating-point hardware.
Watch out: Repeated adds of small terms to a large sum vanish entirely, so sum arrays in integers first and convert the total. Zero needs its own case. Keep mantissas normalised, or precision disappears silently after a few products.
Seen in speexdsp: cb61bdab8f 2005-12-07 Added what the message calls a really simple float emulating type, with a 16-bit mantissa and a 16-bit exponent. • 6acccab391 2005-12-08 First use, for correlations in the echo canceller; the arrays stay integer. • 2cce99aada 2006-11-10 Replaced loops that normalised one bit at a time with an integer logarithm and one shift in either direction.

### speexdsp-032 — Add a group at full precision, then shift once
Lens: cpu-microopt · Source: speexdsp
Principle: In integer dot products, do not scale each product before adding. Work out how many full-size products fit in the accumulator, add that many, shift the partial sum, and add it to the total. This needs a known bound on the inputs.
Why it is faster: It removes most of the shifts and rounds once per group instead of once per term, so it is faster and more precise. It also avoids 64-bit accumulators, which take several instructions per add on 32-bit cores. The limit is the number of spare bits above a product.
Applies elsewhere: Web / backend: Money or metric sums kept in small integers with deferred scaling. • Native / systems: Quantised neural-network kernels, blending in 8-bit graphics. • Audio / DSP / graphics: Energy and correlation in fixed-point audio. • Embedded: Avoids 64-bit arithmetic on 32-bit microcontrollers.
Watch out: The bound must hold for the worst input, including the product of two most negative values. Some DSPs have accumulators with guard bits, where only the final shift is needed. Changing the group size changes the last bits of the result. Measured for this catalogue on a Ryzen 9 7900X: 0.25-0.78x the speed of the per-term loop where that vectorises; 1.4-2.4x faster with a pairwise multiply-add instruction.
Seen in speexdsp: 176f54e665 2005-02-05 ARM inner product unrolled by eight: two accumulators take four products each and are shifted once per pass. • e1c5767ee0 2005-02-07 The four-lag correlation adds four products before each shift. • c50db2c565 2006-05-20 The 64-bit type was removed from the code base entirely, its last use having been in the adaptive codebook.

### speexdsp-033 — Merge a scale factor into the shift that already follows
Lens: cpu-microopt · Source: speexdsp
Principle: If a value is divided by a power of two and then goes through a fixed-point multiply that ends in a rounding shift, leave out the first step and shift further at the end. Two roundings become one.
Why it is faster: It removes a pass of shifts over the data. Because the low bits survive until after the multiply, the rounding error falls as well. It works only when the unscaled value still fits the input of the multiplier.
Applies elsewhere: Web / backend: Unit conversions followed by a percentage: use one combined factor. • Native / systems: Colour conversion and alpha blending with a single shift. • Audio / DSP / graphics: Gain stages, FFT scaling, resampler output. • Embedded: Saves cycles on cores without a combined shift and multiply.
Watch out: Inputs that skip the multiply still need the plain shift. Check the sum of products for overflow with unscaled inputs: a complex multiply adds two of them. The results no longer match older reference output bit for bit.
Seen in speexdsp: 20e0eb11db 2005-12-15 An earlier commit had moved the same scaling out of the butterfly loop, which this one then made unnecessary for all but one input. • 6a37dc309a 2007-03-09 The radix-4 stage of the fixed-point FFT uses a complex multiply that shifts by 17 bits instead of scaling by four first. The message names better accuracy as the aim.

### speexdsp-034 — Use the wider accumulator only in the modes that can show the difference
Lens: cpu-microopt · Source: speexdsp
Principle: Long sums of small floats gather rounding error in single precision. If only the highest quality settings have an error floor low enough for that to matter, give those a kernel with a double accumulator and keep single precision everywhere else.
Why it is faster: Double lanes are half as many per vector and need conversions, so using them throughout would slow every mode. Choosing the kernel at set-up keeps the test out of the loop. The filter's own error hides the rounding in the lower modes.
Applies elsewhere: Web / backend: Exact decimal arithmetic for invoices, floats for dashboards. • Native / systems: Double precision for world position, single for local geometry. • Audio / DSP / graphics: High-quality offline rendering against real-time playback. • Embedded: On parts with single-precision units, double means slow library code.
Watch out: Set the threshold from measurements of the noise floor per mode, not by feel. The top modes need their own tests, since they run different code. Changing quality in mid-stream swaps the kernel, so both must share one state layout.
Seen in speexdsp: 404ab40a62 2007-02-18 Added double-accumulator versions of the resampling kernels for quality levels 9 and 10 only.

### speexdsp-038 — Group sliding offsets by alignment and load each group once
Lens: simd · Source: speexdsp
Principle: A correlation over many lags reads the same data at every offset. Lags that differ by a multiple of the vector width see the same vectors, only starting later. Load the data once for each of the W alignments and serve every W-th lag from that copy.
Why it is faster: Unaligned loads were expensive on early SSE hardware and still cost extra when they cross a cache line. The direct form does one for each vector of every lag. The grouped form does W passes of (n + lags)/W loads, about n + lags in total, and all inner loops then read aligned memory.
Applies elsewhere: Web / backend: Substring or pattern scoring at every byte offset of a buffer. • Native / systems: Template matching, autocorrelation, sum of absolute differences. • Audio / DSP / graphics: Pitch detection, delay estimation, cross-correlation of audio. • Embedded: DSPs that can only load from aligned addresses need this layout anyway.
Watch out: Pad the longer signal: the groups read up to 2W - 1 elements past the last one the direct form needs. The aligned copies take n + lags elements of scratch. On CPUs with cheap unaligned loads the gain can vanish, so measure before adopting it. Measured for this catalogue on a Ryzen 9 7900X: 0.85-1.06x against unaligned vector loads per lag; computing four lags per pass was 1.5-3.7x faster.
Seen in speexdsp: 16882dafe5 2004-01-17 "faster SSE implementation (reduced unaligned loads)": the pitch correlation copies both signals into aligned vector arrays, repeats that for four offsets, and computes every fourth lag from each copy.

### speexdsp-039 — Round a free length up to the vector width
Lens: simd · Source: speexdsp
Principle: If you choose the length of a kernel, such as a filter or a feature vector, round it up to a multiple of the vector width when you create it. The inner loop then needs no leftover code, and a filter gains slightly better quality from the extra taps.
Why it is faster: Leftover loops add branches, code size and up to width-1 slow scalar steps per call, which is a large share when the kernel is short. Padding costs less than one additional vector step and is decided once, at set-up.
Applies elsewhere: Web / backend: Pad embedding or feature vectors to 8 or 16 elements. • Native / systems: Row strides in matrices and images. • Audio / DSP / graphics: Filter taps, block sizes, partition lengths. • Embedded: Matches DSP loop hardware that processes pairs or quads.
Watch out: The input must also be readable up to the padded length. Adding taps to a symmetric filter moves its centre, so recompute the delay instead of appending zeros when latency is reported to others. Measured for this catalogue on a Ryzen 9 7900X: a masked last vector tied or won, by up to 1.4x.
Seen in speexdsp: 54500cfb57 2008-05-07 The SSE inner products rely on this and have no leftover loop. • dcb1b4e7ab 2013-12-06 The filter length computed for downsampling is rounded up to a multiple of 8, where it used to be rounded down to a multiple of 4, "to make things easier in SSE and other vectorization".

### speexdsp-043 — Reorder steps so each temporary is used up before the next is made
Lens: memory-layout · Source: speexdsp
Principle: If one loop writes a large set of temporaries and a later loop reads them, look for an order in which each part is consumed right after it is produced. Then one part-sized buffer replaces the full set. This needs the consumer of part j not to change what the producer of later parts reads.
Why it is faster: The temporary shrinks by the number of parts, and the values are still in cache or registers when they are used, instead of being written out and loaded again. Changing the order may also remove the need for a saved copy of old values.
Applies elsewhere: Web / backend: Stream transformed rows into the aggregate instead of building an intermediate list. • Native / systems: Fuse map and reduce stages, tile multi-pass image filters. • Audio / DSP / graphics: Per-partition updates in block filters. • Embedded: Often the change that makes a buffer fit in on-chip RAM.
Watch out: Check for readers of the old values between the two loops: errors, energies or logs computed from W must be taken before the update. If you need both old and new output, a one-block-longer history may be cheaper than a copy of the weights.
Seen in speexdsp: b731c7769d 2006-08-16 Reordered the echo canceller so that the weight update follows the gradient of the same block. The gradient buffer shrank from M blocks to one, and the message notes that the old weights no longer need to be stored for smoothing between blocks.

### speexdsp-044 — Store overlapping triangular bands as one index and two weights
Lens: memory-layout · Source: speexdsp
Principle: In a filterbank of overlapping triangles every input element belongs to two neighbouring bands at most. Store for each element the lower band number and its two weights, and loop over the elements, instead of keeping a dense band-by-element matrix.
Why it is faster: Work and storage drop from bands times elements to two entries per element, and the input is read once in order. The same small tables serve in the opposite direction to spread band values back over the elements.
Applies elsewhere: Web / backend: Any sparse mapping with a small fixed number of targets per row: interpolation, allocation keys. • Native / systems: Texture or mesh skinning weights, histogram soft binning. • Audio / DSP / graphics: Mel or Bark spectra, loudness bands. • Embedded: The tables are small enough for on-chip memory.
Watch out: The scattered adds go to shared targets, so vectorising or splitting the loop needs separate sums per lane or thread. Elements above the highest band need weights of zero, not an index past the end.
Seen in speexdsp: 7a58c5385e 2006-10-10 Implemented the preprocessor's mel filterbank with left and right band numbers and weights per frequency, used both to gather band power and to expand band gains. • 407aa5c143 2006-10-20 Uses the same tables to mix gains computed per band with gains computed per frequency.

### speexdsp-046 — Store trained tables in the narrowest type that keeps their precision
Lens: memory-layout · Source: speexdsp
Principle: Tables from training or measurement rarely carry more than a few significant bits. Scale them to fill a small integer type, round once offline, and fold the scale factor into a later step. The rounding must be small next to the noise already in the data.
Why it is faster: Going from 32-bit to 8-bit elements makes the table a quarter of the size, so a search reads a quarter of the cache lines and the program is smaller. Loads that widen with sign cost nothing extra on most processors, and integer products suit fixed-point units directly.
Applies elsewhere: Web / backend: Quantised embeddings and model weights. • Native / systems: Vertex attributes, normal maps, animation curves. • Audio / DSP / graphics: Codebooks, impulse responses, wavetables. • Embedded: Often decides whether a table fits in flash or on-chip RAM.
Watch out: Encoder and decoder must use the same rounded table, so this changes the format if data is already stored. Outliers force a coarse scale for all entries; give rows their own scale if they differ. Quantise first, then search with the quantised values.
Seen in speexdsp: 3c0acdd90b 2003-01-27 Turned all excitation codebooks into signed byte arrays, "reducing their size (in the final binary) by a factor of 4". • 73400f8a91 2003-01-28 Did the same for the codebooks of the spectral parameters. • 8fa236051c 2003-01-28 Converted the gain codebook as well.

### speexdsp-047 — Store independent values and compute the products when needed
Lens: memory-layout · Source: speexdsp
Principle: If a table holds columns that are simple functions of others, such as squares and cross products kept to save multiplies, keep only the independent ones and rebuild the rest in the loop. This pays when a multiply is cheaper than loading the extra data.
Why it is faster: Precomputed products made sense when a multiply was slow. Now a multiply takes a few cycles and is pipelined, while a larger table takes more cache lines and more program memory. The smaller table can also be stored in a narrower type, since products need twice the bits.
Applies elsewhere: Web / backend: Drop materialised columns that a query can derive cheaply. • Native / systems: Rebuild a normal or quaternion component from the others. • Audio / DSP / graphics: Gain codebooks, filter designs stored as pole pairs. • Embedded: Trades spare multiplier cycles for scarce ROM.
Watch out: Keep the products if the multiply count per row is what limits you, for example on a core without a fast multiplier. Products computed at run time have slightly different rounding, which can change close decisions.
Seen in speexdsp: afd0ad289f 2003-01-25 "Shrunk the pitch gain codebook by removing redundent data": rows went from twelve values to the three gains, and the products are formed during the search.

### speexdsp-048 — Pass the summary the reader needs instead of the raw data
Lens: memory-layout · Source: speexdsp
Principle: Before copying an array between components, look at what the receiver does with it. If it only reduces the array to a few numbers, let the owner compute those numbers from its own copy and pass them on.
Why it is faster: The receiver no longer needs a buffer of its own, nor any history or delay line kept to line the copy up in time. The reduction reads data that is already in the owner's cache. Traffic between components drops from one value per sample to one per block.
Applies elsewhere: Web / backend: Push aggregates down to the database instead of fetching rows. • Native / systems: Bounding boxes or occupancy instead of full geometry between systems. • Audio / DSP / graphics: Levels to a meter thread instead of audio. • Embedded: Keeps large arrays inside the module that owns them.
Watch out: The interface is now tied to one use; if new consumers need other statistics, avoid adding a query for each and reconsider. Block borders and scaling must match what the receiver computed before.
Seen in speexdsp: 71d983adf9 2006-12-04 The query between codec layers now returns one RMS value per subframe instead of the whole excitation signal. Together with the buffers this made unnecessary, the message counts 5 kB removed from the wide-band encoder.

### speexdsp-049 — Size each history buffer by how far back it is really read
Lens: memory-layout · Source: speexdsp
Principle: Give each delay line the length of its furthest look-back plus one block, instead of one generous common size. Work the reach out from the parameter that defines it, such as the largest lag.
Why it is faster: Histories that are moved down after each block cost time in proportion to their length, so an oversized buffer is paid for on every block. Smaller buffers also leave more of the first-level cache to the actual processing. Unused histories stand out and can be removed.
Applies elsewhere: Web / backend: Retention limits per metric set by the longest query window. • Native / systems: Temporal effects: keep only as many frames as are sampled. • Audio / DSP / graphics: Delay lines, look-ahead buffers, echo tails. • Embedded: Direct RAM savings per channel.
Watch out: Interpolated reads reach one or more samples past the integer lag, so add the filter length. Assert the reach in debug builds: an over-read lands in a neighbouring buffer and is hard to notice.
Seen in speexdsp: cedfccc367 2005-03-01 Removed the common 640-sample size from the encoder. The input buffer became one analysis window long, two others the frame plus the largest pitch lag, and a further history was dropped.

### speexdsp-050 — Keep high precision for updating and a narrow copy for reading
Lens: memory-layout · Source: speexdsp
Principle: State that is built from many tiny increments needs many bits, but the loop that applies it may not. Update in the wide type and let the hot loop read only the top bits, or keep a narrow copy that is refreshed when the wide one is adopted.
Why it is faster: Narrow operands halve the memory read in the hot loop, double the values per vector and allow a single 16-bit multiply where a wide one takes several steps. Small updates still add up, because the wide state keeps the fraction.
Applies elsewhere: Web / backend: Running totals in 64 bits with a 32-bit snapshot for readers. • Native / systems: Training weights in full precision, inference in reduced precision. • Audio / DSP / graphics: Adaptive filters, parameter smoothing. • Embedded: Lets the single-cycle 16-bit multiplier do the filtering.
Watch out: Truncating instead of rounding gives a steady bias, which is heard as noise or an offset with long filters. When a copy exists, define when it is refreshed, or adaptation works against outdated output.
Seen in speexdsp: cf442f2044 2006-01-07 Widened the echo canceller weights from 16 to 32 bits because small updates were lost; the filter itself still multiplies with the top 16 bits. • db6c7f3850 2006-04-08 A signal that is only read was reduced to 16 bits, saving 500 bytes of state and as much scratch space. • 034e6403d9 2006-05-16 The decoder excitation went from 32 to 16 bits, together with a rounding divide. • 8c649220e2 2007-03-05 The second, only occasionally updated copy of the filter is stored in 16 bits, with its own multiply-accumulate routine, "saves some memory in fixed-point".

### speexdsp-052 — Give all layers one scratch stack
Lens: allocation · Source: speexdsp · Also: meshoptimizer
Principle: Put temporaries in one block reserved at start-up and used as a stack: a call advances the position and restores it on return. Nested or sequential components pass on the same block instead of owning one each, since their temporaries are not alive at the same time.
Why it is faster: Taking and releasing memory becomes one add, with no allocator, no lock and no failure path in the middle of processing. The total equals the deepest chain of live temporaries, not the sum over components, and the same warm memory is reused.
Applies elsewhere: Web / backend: Per-request arenas passed down through helper functions. • Native / systems: Frame allocators in games. • Audio / DSP / graphics: Audio callbacks, where calling a general allocator is not allowed. • Embedded: Makes the worst-case memory a number you can check.
Watch out: Nothing placed on the scratch stack may outlive the call. One stack serves one thread. Restore the mark on every exit path, and align each block for the widest vector load used on it. Free tables needed only at the start before the large later allocations.
Seen in speexdsp: c511551c96 2003-01-06 Replaced many small allocations per codec state with one block that is divided up. • a31b151418 2005-06-09 Separated scratch memory from persistent state, so that an application may place it in memory shared with other code. • 80b3286613 2007-03-17 The wide-band layer now asks the narrow-band layer for its scratch stack and uses that instead of allocating a second one. • Also seen in meshoptimizer (meshopt-087): e794cb439f 2018-11-12 Introduced the scoped allocator that returns plain pointers; also cut debug-build times, for example 26.1 s to 5.6 s for one function. • ca31df6c1a 2019-02-16 Used the stack-like order to replace the general heap in the WebAssembly decoder by the program-break pointer; 19.7 KB down to 15.4 KB. • f44fa0a231 2019-02-19 Made the backing functions replaceable by the application. • a51e0a6a4e 2023-06-19 Released the position table right after its use; 6-7 bytes per vertex and about 4% of the footprint on large meshes.

### speexdsp-055 — Use the transposed form so a recursive filter keeps one state array
Lens: signal-processing · Source: speexdsp
Principle: The direct form of a recursive filter keeps past inputs and past outputs. The transposed form keeps running partial sums instead: each new sample adds its share to every future output it will affect. One state array of the filter order replaces two histories, and the result is the same in exact arithmetic.
Why it is faster: The direct form ends each sample with a horizontal sum and must shift or copy two histories. The transposed form updates each state element from its neighbour with no dependency between elements, so the loop over the order vectorises and all state can stay in registers.
Applies elsewhere: Web / backend: Smoothing and forecasting recurrences over many series: update the state in parallel. • Native / systems: IIR filters in physics or sensor code. • Audio / DSP / graphics: Equalisers, linear-prediction synthesis, shelving filters. • Embedded: Half the filter memory per channel.
Watch out: The state holds sums, not samples, so changing coefficients in mid-stream gives a different transient from the direct form. In fixed point the partial sums need more head-room than the signal. The order of additions changes, so floats differ in the last digits.
Seen in speexdsp: 340fb95ad5 2002-09-20 Added routines for all-pole, all-zero and combined filters that keep their memory in the transposed form. • 7a0695d514 2002-10-20 Removed the remaining direct-form filters so that all callers use the transposed ones. • 5df2cbc003 2002-10-21 Merged a zero filter and a pole filter that ran one after the other into one loop sharing a single state. • 9955464bb9 2004-01-16 SSE version for order 10: the whole filter state lives in three vector registers for the length of the block.

### speexdsp-056 — When splitting into two bands, compute only kept samples and share the products
Lens: signal-processing · Source: speexdsp
Principle: A band split followed by keeping every second sample wastes half the filtering. Step through the input by two. If the high-pass filter is the low-pass one with alternating signs, the even-tap and odd-tap sums give both bands: one is their sum, the other their difference.
Why it is faster: Skipping discarded outputs halves the multiplies, and sharing the partial sums halves them again. The two bands then cost the same multiply count as a single filter at the reduced rate. The requirement is a mirrored filter pair and a rate change by two.
Applies elsewhere: Web / backend: Rolling statistics that are reported only every k-th step: compute only those steps. • Native / systems: Wavelet transforms, image pyramids. • Audio / DSP / graphics: Sub-band codecs, crossover filters, decimators. • Embedded: Fewer multiply-accumulates per sample, so a lower clock is enough.
Watch out: The input needs taps extra samples past the block. An odd block length drops its last sample here, so carry it over if blocks can be odd. The sign pattern has to match the synthesis side or the aliasing no longer cancels.
Seen in speexdsp: 82f373fd3f 2002-10-23 The message says useless values are no longer calculated. One routine steps through the input by two and yields both bands in one loop. It also folds the symmetric filter, combining mirrored samples before each multiply.

### speexdsp-060 — Run a long filter as equal blocks in the frequency domain
Lens: signal-processing · Source: speexdsp
Principle: Cut a long impulse response into pieces of one block each and transform every piece once. For each input block do one forward transform, multiply it and the stored spectra of older blocks with their pieces, add everything up, and do one inverse transform.
Why it is faster: Direct filtering costs one multiply per tap per sample. Here the per-sample cost is two transforms spread over a block plus a few multiplies per piece, so it grows far more slowly with length. The delay is one block, whereas a single large transform would delay by the whole filter.
Applies elsewhere: Web / backend: Convolution of long sequences that arrive in chunks. • Native / systems: Large blurs or simulations with a fixed long kernel. • Audio / DSP / graphics: Reverbs with long impulse responses, echo cancellers, room correction. • Embedded: Replaces thousands of taps on a modest DSP.
Watch out: For short filters the direct loop wins, so find the crossover on the target. The first half of each inverse transform is wrapped-around data and must be dropped. Use a ring index for the stored spectra instead of moving them. Measured for this catalogue on a Ryzen 9 7900X: slower at 256 taps or fewer (0.1-0.7x), 1.4-12x faster from 1,024.
Seen in speexdsp: 206e10d9be 2003-08-18 First version of the echo canceller: a filter of M blocks held as spectra, one transform of twice the frame size per frame, and overlap-save output. Its comments later name the published algorithm, the multidelay block frequency-domain filter. • 31817a4307 2006-08-16 Stores the newest input spectrum first, so block j of the filter always multiplies slot j.

### speexdsp-062 — Count operations inside the arithmetic primitives
Lens: observability · Source: speexdsp
Principle: If all arithmetic goes through a small set of macros or inline functions, a debug build can swap in versions that also add to a counter. Read the counter around a function to get its cost in operations, independent of the machine you run on.
Why it is faster: Timing on a workstation says little about a small target processor. Weighted operation counts repeat exactly, show regressions of a single multiply, and can be collected before hardware exists. The release build uses the plain versions, so it costs nothing there.
Applies elsewhere: Web / backend: Count queries, allocations or bytes per request and fail the build above a limit. • Native / systems: Draw-call and state-change counters in renderers. • Audio / DSP / graphics: Complexity figures for codecs and effects. • Embedded: Estimates of the clock speed a product will need.
Watch out: Counts leave out memory stalls, branches and instruction pairing, so they rank versions of an algorithm but do not predict time. Code that bypasses the primitives is not counted.
Seen in speexdsp: 2c4a7539e4 2003-11-02 "added code to count MIPS": with an option set, each fixed-point operator adds its cost to a global counter, and the remaining plain operators were rewritten to use those macros.
