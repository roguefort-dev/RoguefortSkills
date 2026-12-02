# liquid-dsp — technique cards (53)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### liquiddsp-NNN " liquiddsp.md

### liquiddsp-001 — Remove processing stages that do not change the outcome enough
Lens: algorithms · Source: liquid-dsp
Principle: Review multi-pass pipelines and parallel detectors for stages whose contribution to the result is negligible, such as an extra scrambling pass or a second correlator at another lag, and drop them.
Why it is faster: Each whole-buffer pass or per-sample correlator adds a fixed cost on every call. If a single correlator or a single permutation already meets the requirement, the extra stage doubles work for no gain.
Applies elsewhere: Web / backend: duplicate validation or sanitization passes on the same request • Data / databases: redundant sort or dedup steps in ETL pipelines • Audio / DSP: duplicate detection stages in a receiver
Watch out: Confirm with tests or measurements that detection or quality metrics do not degrade; some stages exist for robustness in rare conditions. Wire-format changes break compatibility.
Seen in liquid-dsp: 40e56a6b2 2008-11-18 In `interleaver_interleave` and `interleaver_deinterleave` (`src/interleaver/src/interleaver.c`), the `interleaver_circshift_L4` / `interleaver_circshift_R4` passes were commented out, leaving only the masked permutation. No measurement given. • 82778f43d 2009-11-23 In `ofdmoqamframe64sync_execute_plcpshort` (`src/multicarrier/src/ofdmoqamframe64sync.c`), `autocorr1` (delay `num_subcarriers/2`) was removed, keeping one `autocorr_cccf` and one `cabsf`; message: "removing unnecessary additional autocorrelator". No measurement given.

### liquiddsp-002 — Use a minimal circular delay line when only one lagged sample is needed
Lens: algorithms · Source: liquid-dsp
Principle: If a stage needs only the sample from a fixed number of steps ago, keep a small array of that length with one read-then-write index instead of a general sliding-window object that maintains a contiguous view of the whole history.
Why it is faster: A general window does extra bookkeeping on each push and may copy to present a contiguous read. A delay line costs one load, one store and an index update per sample.
Applies elsewhere: Audio / DSP: fixed delays, comb filters and Hilbert-transformer branches • Native / systems: tracking a value from N events ago for rate computations • Games / graphics: frame-delayed input or previous-frame values
Watch out: If later code needs more than one tap, a full window may be the better structure again.
Seen in liquid-dsp: b44638628 2008-12-16 In `FIRHILB(_decim_execute)` and `FIRHILB(_interp_execute)` (`src/filter/src/firhilb.c`), the in-phase branch's `WINDOW(_push)`/`WINDOW(_read)` and `r[m]` lookup were replaced with a `T * wi` array of length m+1 and a `wi_index`. No measurement given.

### liquiddsp-004 — Compute the nearest point on a regular grid directly instead of searching
Lens: algorithms · Source: liquid-dsp
Principle: To find the closest of P equally spaced values (points on a ring, levels on a grid), divide the offset by the spacing and round, instead of looping over all P candidates comparing distances.
Why it is faster: The direct formula is O(1) with one divide and one round, while the search is O(P) with a distance computation per candidate.
Applies elsewhere: Audio / DSP: PSK and APSK symbol decisions • Games / graphics: snapping to a grid or angle increments • ML / numerics: uniform quantization of weights or activations
Watch out: Handle wrap-around (modulo P) and rounding ties consistently with the search version; non-uniform spacing still needs a search or table.
Seen in liquid-dsp: 732050ed7 2009-12-16 In `modem_demodulate_apsk` (`src/modem/src/modem_demodulate.c`), the loop over `_mod->apsk_p[p]` ring points was replaced with `s_hat = roundf((theta - apsk_phi[p]) / dphi) % apsk_p[p]`. No measurement given.

### liquiddsp-005 — Generate partial-sum based windows with one prefix-sum pass
Lens: algorithms · Source: liquid-dsp
Principle: When each output sample is defined by a partial sum of a base sequence, compute the base sequence once and produce all outputs with a running prefix sum, instead of calling a per-sample function that recomputes the sum from scratch.
Why it is faster: Per-sample recomputation is O(N^2) overall, and the base sequence may itself be expensive (Bessel functions); the prefix version is O(N) and evaluates the base once per index. The commit calls the new form much faster.
Applies elsewhere: Audio / DSP: Kaiser-Bessel-derived windows • Data / databases: cumulative distributions and running totals in reports • ML / numerics: cumulative sums for sampling from discrete distributions
Watch out: Long floating-point prefix sums accumulate rounding error; use double accumulation or pairwise summation when outputs must be precise.
Seen in liquid-dsp: 88a1b7851 2010-04-22 Added `liquid_kbd_window(_n, _beta, _w)` in `src/math/src/math.c`, which computes `w_kaiser[]` once and accumulates `sqrtf(w_acc / w_sum)`, mirroring the second half; callers like `fbasc_create` switched from looping over the per-sample `liquid_kbd`. Message: "much faster". No measurement given.

### liquiddsp-006 — Compute DCT and MDCT variants through an FFT instead of the defining sum
Lens: algorithms · Source: liquid-dsp
Principle: Cosine transforms and their modified variants can be computed by reordering, folding or symmetrically extending the input into an FFT of the same or small multiple length followed by a twiddle rotation, giving O(N log N) instead of the O(N^2) nested cosine loop; prefer the mapping that uses the shortest FFT.
Why it is faster: The defining double sum evaluates a cosine for every input-output pair. Fast mappings reuse the FFT's butterfly structure; folding an MDCT into a half-length DCT-IV doubled its speed, and an even/odd reorder lets a DCT-II use an N-point FFT instead of a zero-padded 4N-point one.
Applies elsewhere: Audio / DSP: MDCT in audio codecs • Games / graphics: DCT in image and texture compression • ML / numerics: spectral features and fast cosine transforms
Watch out: The FFT path only wins for sizes the FFT handles efficiently (one commit notes a gain only from N=64 and radix-2); keep the direct method for small or awkward sizes.
Seen in liquid-dsp: 932aca29c 2010-04-23 `mdct()` and `imdct()` in `src/fft/src/mdct.c` replace the O(N^2) cosf double loop (kept under `#if 0`) with a fold into `x0[]` followed by `dct_typeIV(x0,_X,_N)`; the commit subject says this "effectively doubles its speed". No other measurement given. • 7a99f1aeb 2011-02-17 `FFT(_execute_REDFT10)` in `src/fft/src/dct_execute.c` replaces the 4N interleaved/zero-stuffed preconditioning with the even/odd reorder and a `cexpf` post-rotation, and `fft_create_plan.c` allocates `_n` instead of `4*_n` elements and plans an `_n`-point FFT. No measurement given. • 0e64246e9 2011-02-18 `FFT(_execute_REDFT11)` in `src/fft/src/dct_execute.c` disables the "ugly, slow method" double loop and builds a 4N-point extended input, with the plan allocating 4N buffers in `fft_create_plan.c`; the commit notes "speed improvement only when n >= 64 and is radix-2". No measurement given.

### liquiddsp-007 — Run long FIR filters as FFT overlap-add block convolution
Lens: algorithms · Source: liquid-dsp
Principle: When a long filter is applied to blocks of samples, zero-pad each block, FFT it, multiply by the precomputed FFT of the taps, inverse FFT, and add the overlapping tail saved from the previous block, instead of a per-sample dot product over the whole filter.
Why it is faster: Direct filtering costs one multiply-accumulate per tap per output sample, while block convolution costs O(log N) per sample through the FFTs, so it wins once the filter is long enough. The tap spectrum is computed once at construction.
Applies elsewhere: Audio / DSP: convolution reverb and long equalizer filters • ML / numerics: FFT-based convolution for large kernels • Games / graphics: large blur kernels applied via frequency domain
Watch out: Adds latency of one block and is slower than direct filtering for short filters; benchmark the crossover length. Sample-by-sample callers need a buffering layer.
Seen in liquid-dsp: dc5b6d4fe 2014-02-09 Added `fftfilt.c` with `FFTFILT(_execute)` performing forward FFT, element-wise multiply with `H`, inverse FFT, and overlap-add via the `w` buffer; the commit message says it "efficiently uses FFTs to efficiently realize FIR filter". No measurement given.

### liquiddsp-008 — Restrict maximum-likelihood search to tabulated neighbours of the hard decision
Lens: algorithms · Source: liquid-dsp
Principle: Instead of scoring a received soft word against every possible codeword, start from the hard-decision codeword and only score the small precomputed set of codewords at minimum distance from it.
Why it is faster: Exhaustive search encodes and scores every message value; the neighbour list is small and fixed per codeword. The commit reports a 14x speedup in soft decoding.
Applies elsewhere: Audio / DSP: soft decoding of short block codes • ML / numerics: candidate pruning before exact scoring in nearest-neighbour search • Data / databases: spell-correction limited to edit-distance neighbours
Watch out: This is an approximation of full ML decoding when the true codeword is outside the neighbour set; measure the error-rate loss.
Seen in liquid-dsp: 0a5d9b901 2011-07-27 New `fecsoft_hamming128_decode_n3()` in `src/fec/src/fec_hamming128.c` hard-decodes, then loops over `fecsoft_hamming128_n3[s_hat][0..16]` (table in new `fec_hamming128_gentab.c`); `fec_hamming128_decode_soft()` switches to it. Commit message: "soft decoding speed improved a factor of 14".

### liquiddsp-009 — Minimize expensive 1-D objectives with parabolic interpolation and early exit
Lens: algorithms · Source: liquid-dsp
Principle: When searching for the minimum of an expensive smooth one-dimensional function, fit a parabola through three bracketing points and jump to its vertex, stopping when the step falls below a tolerance, instead of a fixed number of bisection iterations.
Why it is faster: Each objective evaluation may be a full design run; parabolic steps converge superlinearly near a smooth minimum and the tolerance check stops once further steps do not matter.
Applies elsewhere: ML / numerics: line search in optimizers • Audio / DSP: filter parameter tuning by objective search • Data / databases: tuning a single configuration knob by measured cost
Watch out: Parabolic steps can misbehave on non-smooth or multimodal functions; keep a bracketing fallback such as Brent's method.
Seen in liquid-dsp: 4de6005c4 2011-08-17 Adds `design_rkaiser_filter_quadratic` in `src/filter/src/rkaiser.c` and switches `design_rkaiser_filter` to it from the bisection method (renamed `design_rkaiser_filter_bisection`); each objective call is `design_rkaiser_filter_internal_isi`, a full filter design. No measurement given.

### liquiddsp-010 — Skip operations on coefficients known to be zero or one
Lens: algorithms · Source: liquid-dsp
Principle: When the structure guarantees that some coefficients are always zero (every other bin) or one (a binary sparse matrix, the first DFT twiddle), stride past the zeros and replace multiplications by one with plain additions.
Why it is faster: Multiplying by zero or one produces no information but costs a load and a multiply per element. Skipping them reduces work in proportion to how many such elements exist.
Applies elsewhere: ML / numerics: binary or pruned sparse matrices • Audio / DSP: pilot or null subcarriers in OFDM • Data / databases: bitmap-weighted sums
Watch out: The structural guarantee must hold for every configuration; encode it in the type or assert it, since a later change could introduce nonzero values.
Seen in liquid-dsp: 0065c9241 2011-10-20 `ofdmframesync_S0_metrics` in `src/multicarrier/src/ofdmframesync.c` changes the loop from `i++` to `i+=2` because "all the odd subcarriers for the S0 sequence are NULL"; commit says "reduces computational complexity slightly". • 66f87f566 2012-04-29 `FFT(_create_plan_dft)` in `fft_dft.c` now builds each `DOTPROD` object from twiddles k=1..N-1 (length `nfft-1`), and `FFT(_execute_dft)` calls it on `&_q->x[1]` then adds `_q->x[0]`. Message: "first twiddle is exp(0)=1, no multiplication necessary for first value"; no measurement given. • b204880a5 2012-06-29 `smatrixb_vmulf` in `src/matrix/src/smatrixb.c` changed `p += _q->mvals[i][j] * _x[_q->mlist[i][j]]` to `_y[i] += _x[_q->mlist[i][j]]`. No measurement given.

### liquiddsp-011 — Compute prime-length FFTs as cyclic convolutions of length N-1
Lens: algorithms · Source: liquid-dsp
Principle: A DFT of prime length can be reindexed with a primitive root into a cyclic convolution of length N-1, computed with fast FFTs, instead of falling back to an O(N^2) direct sum.
Why it is faster: Mixed-radix FFTs cannot factor primes, so they degrade to the direct DFT; the convolution route keeps O(N log N) cost.
Applies elsewhere: Audio / DSP: FFTs of arbitrary user-chosen sizes • ML / numerics: spectral methods with non-power-of-two grids • Data / databases: polynomial multiplication with prime moduli sizes
Watch out: The inner FFT of length N-1 must itself be fast; overhead dominates for small primes where a direct codelet is better.
Seen in liquid-dsp: aad54507c 2012-03-01 Adds `fft_rader.c` with `FFT(_create_plan_rader)`/`FFT(_execute_rader)` and makes `liquid_fft_estimate_method` choose `LIQUID_FFT_METHOD_RADER` when `liquid_is_prime(_nfft)`. Message notes "functionally correct" and "internal FFT of length n-1 not optimized"; no measurement given.

### liquiddsp-012 — Let composite transforms recursively plan their sub-problems
Lens: algorithms · Source: liquid-dsp
Principle: Implement a composite FFT of size P*Q as planned sub-transforms of size P and Q (each chosen by the general planner, possibly recursively or as a codelet) with a twiddle step between, and favour factors that map onto the fastest hand-written small kernels, instead of hard-wiring a generic routine for each stage.
Why it is faster: Generic per-stage direct butterflies are O(p^2) and allocate per call; recursive planning gives each sub-problem its best algorithm and reuses persistent buffers. Reported gains were up to twice as fast for one composite and 1.4x for power-of-two sizes using radix-8/4/2 codelets.
Applies elsewhere: ML / numerics: recursive divide-and-conquer GEMM and convolution planners • Audio / DSP: FFT libraries supporting arbitrary sizes • Data / databases: query planners that recursively optimize subplans
Watch out: Planning cost and memory grow with recursion; cache plans for repeated sizes.
Seen in liquid-dsp: 8966007b4 2012-04-17 `FFT(_create_plan_rader)` in `fft_rader.c` now builds `data.rader.fft`/`ifft` sub-plans of length nfft-1 via `FFT(_create_plan)` instead of mixed-radix factors and twiddles, and `FFT(_execute_rader)` calls `FFT(_execute)` instead of `FFT(_mixed_radix_cycle)` and drops its malloc/free of `xp`/`Xp`. Message: "in some cases up to twice as fast". • db432b0cc 2012-04-17 `fft_mixed_radix.c` replaces `FFT(_mixed_radix_cycle)`/`FFT(_mixed_radix_bfly)` with a two-factor scheme in `FFT(_execute_mixed_radix)` using `subplans[0]` (P-point) and `subplans[1]` (Q-point) created in `FFT(_create_plan_mixed_radix)`. Message: "previous method allowed mixed radix, but each transform was simply a DFT"; no measurement given. • 608188447 2012-04-19 `liquid_fft_estimate_method` in `fft_utilities.c` returns `LIQUID_FFT_METHOD_MIXED_RADIX` instead of `RADIX2` for 2^m sizes, and `FFT(_estimate_mixed_radix)` returns 8, 4 or 2 ("use codelets") instead of a large aggregate power of two. Message: "use recursive mixed-radix method (improvement by 1.4x)".

### liquiddsp-013 — Solve linear systems by elimination instead of explicit inversion
Lens: algorithms · Source: liquid-dsp
Principle: To solve Ax = b, run Gaussian or Gauss-Jordan elimination on the augmented matrix rather than computing the inverse and multiplying it by b.
Why it is faster: Inversion does roughly three times the work of elimination for a single right-hand side and adds a matrix-vector multiply; it is also less numerically stable. The change roughly doubled speed.
Applies elsewhere: ML / numerics: least-squares and Newton steps using solve instead of inv • Games / graphics: small constraint solvers • Data / databases: regression in analytics engines
Watch out: Use pivoting for stability; for many right-hand sides, factor once (LU) and reuse.
Seen in liquid-dsp: 0af616de1 2012-07-10 `MATRIX(_linsolve)` in `src/matrix/src/matrix.linsolve.c` now builds an n x (n+1) augmented matrix and calls `MATRIX(_gjelim)`, reading the solution from the last column; the old `MATRIX(_inv)` + `MATRIX(_mul)` path is under `#if 0`. Subject: "speed roughly doubled".

### liquiddsp-015 — Test primality by trial division with 6k plus or minus 1 up to sqrt(n)
Lens: algorithms · Source: liquid-dsp
Principle: Reject multiples of 2 and 3, then trial-divide only by numbers of the form 6k-1 and 6k+1 while the candidate squared does not exceed n, instead of testing every integer up to n.
Why it is faster: Stopping at sqrt(n) turns O(n) into O(sqrt(n)), and the 6k pattern skips two thirds of the remaining candidates.
Applies elsewhere: Native / systems: choosing prime hash table sizes • ML / numerics: selecting transform algorithms for prime sizes • Web / backend: utility code validating numeric input
Watch out: For large n or many queries, use a sieve or a deterministic Miller-Rabin test.
Seen in liquid-dsp: d1568f7ce 2017-12-31 `liquid_is_prime` in `modular_arithmetic.c` replaced a loop `for (i=2; i<_n; i++)` testing every divisor with base-case checks and a `while (r*r <= _n)` loop testing `r` and `r+2` with `r += 6`; it also fixes results for 0 and 1. No measurement given.

### liquiddsp-016 — Use a denser polyphase bank instead of interpolating between branches
Lens: algorithms · Source: liquid-dsp
Principle: In a polyphase resampler, evaluate the single nearest branch from a sufficiently dense filter bank for each output instead of evaluating two adjacent branches and linearly interpolating between them.
Why it is faster: Interpolation doubles the dot products per output; a denser bank trades memory for half the arithmetic with comparable quality.
Applies elsewhere: Audio / DSP: sample-rate converters and fractional delays • Games / graphics: lookup tables with nearest instead of linear sampling at higher resolution • Embedded: fixed-ratio resampling on microcontrollers with spare flash
Watch out: Bank size grows with phase resolution and filter length; check cache footprint and that the phase quantization error meets the quality target.
Seen in liquid-dsp: 33448b394 2018-06-05 In `resamp.fixed.c` `RESAMP(_execute)` computes a single `FIRPFB(_execute)(_q->pfb, index, ...)` per output with a fixed `npfb = 256`, replacing the `resamp.c` state machine that called `FIRPFB(_execute)` for `b` and `b+1` and output `(1-mu)*y0 + mu*y1`; commit message: "no interpolation (single output, 256 filters in bank)". No measurement beyond "comparable performance to rresamp".

### liquiddsp-017 — Size prototype filters as exact multiples of the polyphase branch count
Lens: algorithms · Source: liquid-dsp
Principle: When splitting a prototype filter into M polyphase branches, choose a length that is an exact multiple of M so no branch is rounded up with a zero-padded tap.
Why it is faster: An extra padded tap per branch adds a multiply-accumulate per output in every branch for no effect.
Applies elsewhere: Audio / DSP: interpolators and channelizers • ML / numerics: strided convolutions decomposed into phases • Embedded: polyphase decimators in firmware
Watch out: Trimming a tap can change symmetry or the response slightly; verify passband and stopband specs.
Seen in liquid-dsp: bf6531d31 2021-05-19 `FIRINTERP(_create_kaiser)` now passes `h_len-1` instead of `h_len` to `FIRINTERP(_create)`, which computes `h_sub_len` as the smallest value with `M*h_sub_len >= h_len` and pads the rest with zeros; no measurement given.

### liquiddsp-018 — Prefer closed-form coefficient design over iterative optimal design in constructors
Lens: algorithms · Source: liquid-dsp
Principle: When an object designs its coefficients at construction, default to a closed-form method (such as a windowed design) instead of an iterative optimal exchange algorithm, accepting a slightly less optimal result for much cheaper setup.
Why it is faster: Iterative design runs many iterations of evaluation and root finding and can be very slow on some machines; a windowed design is a single pass of formula evaluations.
Applies elsewhere: Audio / DSP: filters created on the fly when parameters change • ML / numerics: closed-form initializations instead of fitted ones • Games / graphics: analytic approximations at load instead of solved fits
Watch out: The response is slightly worse for the same length; check that the spec is still met or lengthen the filter a little.
Seen in liquid-dsp: cf84ff082 2026-08-21 In `RESAMP2(_create)` in `src/filter/src/resamp2.proto.c`, `liquid_firdespm_halfband_as(q->m, q->as, hf)` is replaced by `liquid_firdes_kaiser(4*q->m+1, 0.25f, q->as, 0.0f, hf)` and the gain factor changes from 2 to 1; the code comment says the halfband design "is prohibitively slow on certain machines". No measurement given.

### liquiddsp-019 — Skip expensive per-sample stages until the state machine needs them
Lens: laziness · Source: liquid-dsp
Principle: Keep updating cheap history buffers on every sample, but run costly computations such as a full correlation or a frequency-correction mixer only when the current state uses their output, for example after enough new data has arrived or after detection.
Why it is faster: In search or idle states, most per-sample work is thrown away. Gating it with a countdown or a state check removes that work while keeping buffers ready for when the result matters.
Applies elsewhere: Web / backend: deferring expensive enrichment until a request passes cheap filters • Audio / DSP: running a demodulator only after a preamble is detected • Games / graphics: skipping animation or physics updates for off-screen or sleeping objects
Watch out: Make sure buffers still receive every sample so the delayed computation sees correct history, and that the transition into the active state does not lose the first samples.
Seen in liquid-dsp: d2b71a141 2009-08-04 In `ofdmframesync_execute` (`src/multicarrier/src/ofdmframesync.c`), the window pushes were moved out of `ofdmframesync_cpcorrelate`, and a `cp_timer` initialised to `num_subcarriers` causes `continue` before the correlation until it reaches zero; the message says "improving performance by only computing correlation when necessary". No measurement given. • 7e93c67ad 2011-10-20 `ofdmframesync_execute` in `src/multicarrier/src/ofdmframesync.c` wraps `nco_crcf_mix_down`/`nco_crcf_step` in `if (_q->state != OFDMFRAMESYNC_STATE_SEEKPLCP)`; commit says "only applying mixer when frame is detected". No measurement given.

### liquiddsp-021 — Precompute per-element correction factors that depend only on configuration
Lens: amortization · Source: liquid-dsp
Principle: When every block multiplies element i by a factor that depends only on i and setup-time parameters (a phase rotation, a ratio of two calibration arrays, a normalization constant), compute that factor once into an array and apply it with one multiply per element per block. Hoist loop-invariant scalars such as a square root out of the loop.
Why it is faster: Per-element sin/cos, divisions and square roots are each far more expensive than a multiply. Folding two arrays into their quotient once replaces a division per element per block with a multiply, and the setup cost is paid once instead of every block.
Applies elsewhere: Audio / DSP: per-bin equalizer or calibration gains in an FFT pipeline • Games / graphics: per-vertex constants baked into a buffer at load • ML / numerics: folding batch-norm scale and shift into a single per-channel multiply-add
Watch out: The arrays must be rebuilt whenever any input parameter changes; stale tables give silently wrong output. Make sure the combined factor does not lose precision when the denominator is small.
Seen in liquid-dsp: 137ce59a8 2009-10-03 `ofdmframe64sync_create` fills `q->B[i] = liquid_crotf_vect(i*phi)` for 64 subcarriers, and `ofdmframe64sync_execute_rxpayload` and the gain-estimation functions use `_q->B[i]` instead of `liquid_crotf_vect(i*phi)` (`src/multicarrier/src/ofdmframe64sync.c`). No measurement given. • 77c98a1a4 2011-07-06 `ofdmframesync_execute_plcplong()` in `src/multicarrier/src/ofdmframesync.c` now fills `_q->R[i] = _q->B[i] / _q->G[i]` after gain estimation, and `ofdmframesync_rxsymbol()` applies `_q->X[i] *= _q->R[i]`; the commit says it "reduces number of multiplications and divisions". No measurement given. • 75f123972 2011-10-20 `ofdmframesync_execute_plcplong` in `src/multicarrier/src/ofdmframesync.c` replaces `liquid_cexpjf(i*phi)` with the stored `_q->B[i]` and hoists `sqrtf(M_pilot + M_data)/M` into a single gain `g`; commit says it "reduces computational complexity for acquisition". No measurement given.

### liquiddsp-023 — Keep sliding-window reads contiguous with an oversized buffer and rare memmove
Lens: amortization · Source: liquid-dsp
Principle: Implement a sliding window over an array longer than the window, append at an advancing offset, and move the tail back with one memmove only when the end is reached, so every read is a contiguous pointer with no copy. Use a power-of-two mask for the index, and when a wrapped region must be made contiguous, copy only the elements the current read needs.
Why it is faster: A plain circular buffer must copy or linearize on every read to give a contiguous view, which costs O(N) per sample. With slack space the copy happens once per buffer length, amortized to O(1), and the mask replaces a modulo. Copying only what was requested instead of the maximum span gave modest speedups for most operations.
Applies elsewhere: Audio / DSP: FIR filter history that is read as a contiguous array by a dot product • Native / systems: network receive buffers that need contiguous views for parsing • Web / backend: log tailers or streaming parsers that compact buffers only when full
Watch out: Memory use roughly doubles; the slack should be at least the window length. Pointers handed out from a read become invalid after the compaction memmove.
Seen in liquid-dsp: 22c95a0ec 2009-03-29 In `WINDOW(_create)`, `WINDOW(_push)` and `WINDOW(_read)` (`src/buffer/src/window.c`), the buffer became `n + len - 1` elements with `n` the next power of two, push uses `& _w->mask` and a `memmove` when the index wraps to 0, and `_read` no longer calls `WINDOW(_linearize)`. No measurement given. • 0b5aa1769 2026-10-04 `CBUFFER(_read)` now computes `num_before_wrap = max_size - read_index` and passes `_num_requested - num_before_wrap` to `CBUFFER(_linearize)`, which does `memmove(_q->v + _q->max_size, _q->v, _num_wrap*sizeof(T))` instead of moving `max_read-1` elements; the message reports "modest speed improvements for most operations".

### liquiddsp-024 — Prepare filter coefficients once in a kernel-specific object
Lens: amortization · Source: liquid-dsp
Principle: Instead of calling a dot-product routine with raw coefficient pointers for every output, create a kernel object at filter construction that copies the coefficients into the layout the vector kernel wants (aligned, padded, duplicated), and execute that object per sample.
Why it is faster: Preparing coefficients per call would add a copy per output; doing it once lets the inner kernel use aligned loads and special layouts with no per-call setup. It also gives one place to plug in architecture-specific kernels.
Applies elsewhere: ML / numerics: prepacked weight matrices in GEMM libraries • Audio / DSP: FIR filters whose taps are fixed for the filter's lifetime • Games / graphics: precomputed skinning matrices in a GPU-friendly layout
Watch out: Coefficient updates must go through the object so the prepared copy stays in sync.
Seen in liquid-dsp: 3f9acbe71 2009-12-09 `FIR_FILTER(_create)` now builds `f->dp = DOTPROD(_create)(f->h, f->h_len)` and `FIR_FILTER(_execute)` calls `DOTPROD(_execute)(_f->dp, r, _y)` instead of `DOTPROD(_run)(_f->h, r, _f->h_len, _y)` (`src/filter/src/fir_filter.c`); benchmark sizes 32 and 64 were added. No measurement given.

### liquiddsp-025 — Build sub-plans, tables and scratch buffers at plan creation, not per execute
Lens: amortization · Source: liquid-dsp
Principle: When a transform needs auxiliary data that depends only on its configuration (index permutations, the spectrum of a fixed kernel, sub-transform plans and their work buffers), create it once when the plan is created and reuse it on every execute.
Why it is faster: Rebuilding tables, allocating scratch and creating and destroying sub-plans per call repeats work and allocator traffic each time. Moving it to plan creation was reported as about a factor of 7 faster in one case and much faster in another, at a moderate memory cost.
Applies elsewhere: ML / numerics: cuFFT or FFTW plans created once and reused • Data / databases: prepared statements and cached query plans • Web / backend: compiled regexes and template caches
Watch out: Plans hold more memory; for many rarely used sizes, consider a cache with eviction.
Seen in liquid-dsp: 05bcd99ae 2012-03-01 In `fft_rader.c`, the primitive-root sequence `seq` and the DFT `R` of exp(j*2*pi*seq/nfft) moved from `FFT(_execute_rader)` to `FFT(_create_plan_rader)` and are stored in the plan. Commit message: "speeds up processing by about a factor of 7" and "results in moderate memory overhead". • 53a665d8a 2012-04-17 In `fft_rader2.c` (renamed from `fft_rader_radix2.c`) `FFT(_create_plan_rader2)` now allocates `x_prime`/`X_prime` and creates `fft`/`ifft` sub-plans of length `nfft_prime`; `FFT(_execute_rader2)` calls `FFT(_execute)` on them instead of `FFT(_run)` and no longer mallocs/frees `xp`/`Xp`. Message: "in some cases MUCH faster than Rader's initial method (e.g. nfft=509)".

### liquiddsp-026 — Replace bit-at-a-time loops with byte-indexed lookup tables
Lens: lookup-tables · Source: liquid-dsp
Principle: Operations such as finding the highest set bit or reversing bit order can be done one byte at a time through a 256-entry table and then reassembled. This replaces a loop that shifts and tests one bit per iteration.
Why it is faster: A bit loop runs up to 32 dependent iterations with a branch each, while a byte table needs at most four loads and a few shifts. A 256-byte table fits in a handful of cache lines and stays hot when the operation is frequent.
Applies elsewhere: Native / systems: bit reversal in CRC and FFT index generation, or bit-length when no clz intrinsic is available • Embedded: MCUs without a count-leading-zeros instruction • Data / databases: bitmap index utilities that compute bit widths
Watch out: On CPUs with clz, bsr or rbit instructions, the compiler builtin is faster than any table. Keep the table const so it lives in read-only memory.
Seen in liquid-dsp: 9714e8ab4 2008-11-02 In `msb_index` in `src/utility/src/count_bits.c`, the portable (non-x86) fallback that shifted `_x` right one bit per iteration was disabled (`#elif 0`) and replaced by a byte loop indexing `leading_zeros[b]`. No measurement given. • 7e3606d84 2011-07-19 In `src/fec/src/crc.c`, `reverse_uint16()`, `reverse_uint24()` and `reverse_uint32()` replace their bit-at-a-time loops with lookups into the new `const unsigned char liquid_reverse_byte[256]`, and `crc8_generate_key()` uses the table instead of `reverse_byte()`. No measurement given.

### liquiddsp-027 — Count bits or parity only over the bytes a narrow value can occupy
Lens: lookup-tables · Source: liquid-dsp
Principle: When an operand is known to fit in 12, 16 or 24 bits, compute its population count or parity with only the byte-table lookups those bits need, inline, instead of calling a generic full-word popcount function and taking the result modulo two.
Why it is faster: A generic routine processes every byte of the machine word and adds a call overhead; inside a decoder's search loop that is executed thousands of times per block. Two or three table lookups plus a mask is all a narrow value needs. Reported gains were about 20 to 25 percent in decoding speed.
Applies elsewhere: Native / systems: Hamming distance on short hashes or fingerprints • Embedded: error-correcting codes on radios and storage controllers • Data / databases: small bitset similarity scoring
Watch out: The width assumption must be guaranteed by masking or by the data type; a stray high bit silently gives wrong results. On hardware with popcnt, a single intrinsic beats table lookups.
Seen in liquid-dsp: aec57f140 2010-06-25 The `bdotprod(x,y)` macro in `src/fec/src/fec_hamming128.c` changes from `count_ones_static((x)&(y)) & 0x0001` to two lookups in `c_ones_mod2[]` over the low 12 bits; the code comment says "much faster". No measurement given. • 9a0ed70ad 2011-10-24 `golay2412_parity_search` and `fec_golay2412_decode_symbol` in `src/fec/src/fec_golay2412.c` replace `liquid_count_ones` with two `liquid_c_ones[]` lookups / `liquid_count_ones_uint16`; commit says "improves decoding speed by about %20 (no errors)". • b99a7c9b1 2011-10-24 `golay2412_matrix_mul` in `src/fec/src/fec_golay2412.c` replaces `liquid_count_ones_mod2(_A[i] & _v)` with three `liquid_c_ones[]` lookups and `c & 1`; commit says "improves Golay(24,12) decoding speed by 25% (no errors)".

### liquiddsp-028 — Precompute transform twiddle factors into a table at plan time
Lens: lookup-tables · Source: liquid-dsp · Also: Opus
Principle: The complex exponentials used in a direct DFT or a small transform depend only on the size and the index product, so compute them once when the plan is created and index the table (for example by (i*k) mod N) inside the loop. For very small sizes the whole coefficient matrix can be stored.
Why it is faster: A complex exponential costs a sin and a cos, tens of cycles each, while a table read costs one load. Evaluating them in the inner double loop makes trig the dominant cost; the commits describe the table version as an order of magnitude or much faster for small sizes.
Applies elsewhere: Audio / DSP: Goertzel or small DFTs for tone detection • ML / numerics: precomputed rotary position embedding tables • Games / graphics: precomputed sin/cos tables for fixed-angle-step rotations
Watch out: Memory grows with N (or N squared for a full matrix), so limit the full-matrix form to small sizes. Index modulo N to avoid accuracy loss from huge phase arguments.
Seen in liquid-dsp: 53b348ee3 2008-11-03 `fft_create_plan` now fills `p->twiddle[k*N+n] = cexpf(...)` when `_n <= FFT_SIZE_TWIDDLE` (16), and `fft_execute` dispatches to the new `fft_execute_twiddle_table`; the message claims it "achieves over an order of magnitude performance increase for small fft sizes". • 66af7a986 2012-03-01 `FFT(_create_plan_dft)` in `fft_dft.c` now fills `q->twiddle[i] = cexpf(...i/nfft)` and `FFT(_execute_dft)` uses `_q->twiddle[(i*k)%_q->nfft]` instead of `cexpf(_Complex_I*phi)`. Subject says "much, much faster"; no measurement given. • Also seen in Opus (opus-024): b15b30ce 2012-07-04 In `tonality_analysis` in `src/analysis.c`, `.5-.5*cos(M_PI*(i+1)/N2)` was replaced by a 240-entry `analysis_window[]` table. Commit message: "Speeds up analysis by getting rid of calls to atan2() and cos()"; no measurement given.

### liquiddsp-031 — Store precomputed syndromes of candidate error patterns in a table
Lens: lookup-tables · Source: liquid-dsp
Principle: When a decoder tests each single-bit error position by building the error pattern and computing its syndrome, store all those syndromes in a constant table and compare the received syndrome against it, stopping at the first match.
Why it is faster: Recomputing a matrix-vector product for every candidate at every decode repeats constant work; a table scan with early exit costs one comparison per candidate.
Applies elsewhere: Embedded: SECDED ECC on memory controllers • Native / systems: error-correction routines in storage stacks • Data / databases: checksum-based error locate routines
Watch out: The table must be regenerated if the parity-check matrix changes; derive it from the matrix in a generator or test.
Seen in liquid-dsp: 8ca0f5fd5 2011-10-25 `fec_secded7264_decode_symbol` in `src/fec/src/fec_secded.c` replaces the per-candidate syndrome computation (marked "TODO : these can be pre-computed") with a scan of the new `secded7264_syndrome_w1[72]` table plus `break`. No measurement given. • c10b99f49 2011-11-01 `fec_secded2216_decode_symbol` in `src/fec/src/fec_secded2216.c` fills the previously zeroed `secded2216_syndrome_w1[22]` table and compares `s` against it instead of calling `fec_secded2216_compute_syndrome(e_test)`; the sandbox test was modified to print the table. No measurement given.

### liquiddsp-032 — Map small alphabets through a precomputed output table behind the dispatcher
Lens: lookup-tables · Source: liquid-dsp
Principle: For an encoder or modulator with a small fixed alphabet, compute every output point once at construction and have the generic entry point return the table entry when a flag says a table exists, bypassing the per-variant function pointer; use the same table when a decoder must regenerate the reference point for its decision.
Why it is faster: Computing a point from an index can involve trig, loops or Gray coding per call; a table lookup is one load. Re-modulating decisions through the table instead of scheme-specific math was reported as a 2.7x speedup.
Applies elsewhere: Audio / DSP: PSK, QAM and APSK symbol mapping • Games / graphics: palette or lookup-based color mapping • Web / backend: precomputed responses for a small fixed set of keys
Watch out: Only valid when the alphabet is small and fixed at construction; schemes with run-time parameters need the table rebuilt.
Seen in liquid-dsp: e862176d8 2011-07-07 `modem_create_apsk()` and `modem_create_qam()` in `src/modem/src/modem_create.c` now allocate `symbol_map`, call `modem_init_map()` and set `modulate_using_map = 1`; the APSK modulate benchmark iteration multiplier rises from 1 to 100. No measurement given. • cde3a2fcf 2011-07-07 `modem_create_psk()` in `src/modem/src/modem_create.c` now allocates and fills `symbol_map` via `modem_init_map()` and sets `modulate_using_map = 1`; the PSK modulate benchmark iteration multiplier rises from 1 to 100. No measurement given. • 1deb7b24f 2011-07-07 Adds `modulate_using_map`, `modem_init_map()` (fills `symbol_map` by calling `modulate_func` for every index) and `modem_modulate_map()` in `src/modem/src/modem_create.c` / `modem_modulate.c`, and makes `modem_modulate()` branch to the map when the flag is set. No measurement given. • 3163ac3ed 2011-07-07 `modem_demodulate_apsk()` in `src/modem/src/modem_demodulate.c` calls `modem_modulate()` (which dispatches to the symbol-map lookup) instead of `modem_modulate_apsk()`; commit message: "speed improvement by a factor of 2.7".

### liquiddsp-034 — Inline tiny per-element helpers and remove dead loop work
Lens: cpu-microopt · Source: liquid-dsp
Principle: A one-line helper called out-of-line once per element in a decode loop should be inlined, and counters that are never read or masks that are already implied should be removed from the loop body.
Why it is faster: A call per element costs argument setup, a branch and a return, and blocks optimization across the call boundary. Dead counters and redundant masks add instructions to every iteration for no result.
Applies elsewhere: Native / systems: static inline functions in codec inner loops • Web / backend: small methods in hot loops of interpreted languages where the runtime will not inline • Embedded: compilers at low optimization levels that do not inline automatically
Watch out: Modern compilers inline static helpers at -O2; check the generated code before replacing functions with macros, which lose type checking.
Seen in liquid-dsp: 3e5a56085 2008-11-12 In `src/fec/src/fec_hamming74.c`, `fec_hamming74_decode_symbol` became a macro, an unused counter `j` was removed from `fec_hamming74_decode`, and the redundant `& 0x01` was dropped from `bdotprod`; a benchmark file `fec_benchmark.h` was added. No measurement given.

### liquiddsp-035 — Correlate binary sequences as packed bits with XOR and popcount
Lens: cpu-microopt · Source: liquid-dsp
Principle: When the reference pattern is binary and a hard decision on each sample is good enough, pack the decisions and the pattern into bit sequences and compute their agreement with XOR, complement and a population count, instead of a floating-point correlation with energy normalization.
Why it is faster: One XOR and one popcount compare eight or more symbols at once, replacing a multiply-accumulate per symbol plus a normalization divide and square root. The change was reported as a significant speed boost for preamble detection.
Applies elsewhere: Audio / DSP: sync-word and preamble detection in digital radios • Data / databases: Hamming-distance search over binary hashes • ML / numerics: binarized neural network dot products
Watch out: Hard decisions lose sensitivity at low signal-to-noise ratio compared with soft correlation; verify detection probability at the operating point.
Seen in liquid-dsp: 7ab89509b 2009-03-25 `framesync64_execute` in `src/framing/src/framesync64.c` switched from `pnsync_crcf_correlate` to `bsync_rrrf_correlate`; the message reports a "significant performance boost". No measurement given. • aa3daa55b 2009-03-25 Added `src/framing/src/bsync.c`, whose `BSYNC(_correlate)` pushes `crealf(_sym)>0` into a `bsequence` and calls `bsequence_correlate`, which sums `2*c_ones[~(a^b) & 0xFF] - 8` per byte; the old `PNSYNC(_correlate)` did a float window dotprod plus energy normalization. No measurement given.

### liquiddsp-036 — Store the reciprocal of a fixed divisor and multiply instead
Lens: cpu-microopt · Source: liquid-dsp
Principle: When a hot path repeatedly divides by a value that is fixed for the object's lifetime (a length, a rate factor), compute 1/value once at construction and multiply by it.
Why it is faster: Floating-point division has several times the latency of multiplication and lower throughput, and converting an integer field to float on every call adds more. A stored reciprocal turns each division into a multiply.
Applies elsewhere: Games / graphics: storing inverse width and height for texture coordinate math • Audio / DSP: per-sample normalization by a window length • ML / numerics: dividing by a batch size or feature count
Watch out: Results can differ from true division in the last bit; avoid where exact division semantics matter. Remember to update the reciprocal if the divisor can change.
Seen in liquid-dsp: c3abda82e 2009-03-25 `SYMSYNC(_create)` now stores `q->k_inv = 1.0f / (float)(q->k)` and `SYMSYNC(_execute)` uses `mf * _q->k_inv` instead of `mf / _q->k` in `src/filter/src/symsync.c`. No measurement given. • 5bfc83e65 2012-09-26 `BPRESYNC(_create)` in `src/framing/src/bpresync.c` stores `n_inv = 1.0f / (float)n`, and `BPRESYNC(_correlatex)` computes `(rxy_i0 + rxy_q0*_Complex_I) * _q->n_inv` instead of dividing real and imaginary parts by `(float)(_q->n)`. Subject: "increase speed (slightly)"; no measurement given. • 5bec94fd8 2012-12-16 `detector_cccf_create` now stores `q->n_inv = 1.0f / (float)(q->n)`, and `detector_cccf_correlate` uses `x2_sum * n_inv` and `cabsf(rxy) * n_inv / sqrtf(x2_hat)` instead of dividing by `(float)(_q->n)`; the commit also switches the energy estimate from a filtered to an unfiltered average. No measurement given ("slightly faster processing").

### liquiddsp-037 — Wrap ring-buffer indexes with compare-and-reset instead of modulo
Lens: cpu-microopt · Source: liquid-dsp
Principle: For a circular buffer whose size is not a power of two, advance the index by incrementing and resetting to zero at the end (or subtracting the size once) rather than applying the modulo operator on every push or pop.
Why it is faster: Integer division behind a modulo by a runtime value costs tens of cycles, while a compare and conditional reset costs one or two and is well predicted. The change gave modest speed improvements for most buffer operations.
Applies elsewhere: Native / systems: lock-free queues and logging rings with arbitrary capacity • Embedded: UART and DMA buffers sized by hardware constraints • Web / backend: bounded in-memory event queues
Watch out: Valid only when the step is at most the buffer size; larger steps need a loop or a single subtraction with a check. Power-of-two sizes with a mask are simpler still.
Seen in liquid-dsp: 0b5aa1769 2026-10-04 In `src/buffer/src/cbuffer.proto.c`, `CBUFFER(_push)` and `CBUFFER(_pop)` replace `(index+1) % _q->max_size` with increment-and-reset, and `CBUFFER(_release)` replaces `(read_index + _n) % max_size` with an explicit wrap check; the message reports "modest speed improvements for most operations".

### liquiddsp-038 — Build unit phasors with sin and cos instead of a complex exponential
Lens: cpu-microopt · Source: liquid-dsp
Principle: To form exp(j*theta) for a real angle, compute cos(theta) and sin(theta) directly (or with a combined sincos) rather than calling the general complex exponential on an imaginary argument.
Why it is faster: A general complex exponential also evaluates exp of the real part and handles special cases; for a purely imaginary argument that work is wasted. The change sped up oscillator operations by about 30 percent.
Applies elsewhere: Audio / DSP: oscillators, mixers and FFT twiddle generation • Games / graphics: 2D rotation from an angle • ML / numerics: rotary position embeddings and complex-valued layers
Watch out: Gains depend on the math library; some compilers already lower cexp of an imaginary value to sincos. Measure on the target toolchain.
Seen in liquid-dsp: 1481ad346 2009-09-15 Added macro `liquid_crotf_vect(THETA)` in `include/liquid.internal.h` and used it in `nco_cexpf`, `nco_mix_up`, `nco_mix_down` and the block mixers in `src/nco/src/nco.c`; the message says it "speeds up NCO operations by about 30 percent".

### liquiddsp-040 — Track fractional timing with a fixed-point integer phase accumulator
Lens: cpu-microopt · Source: liquid-dsp
Principle: Represent a fractional sampling phase as a scaled integer so advancing it is an integer add and the table or filter index is a right shift, instead of accumulating a float, multiplying by a table size and calling floor every output.
Why it is faster: Float-to-integer conversion and floor are slow on many CPUs, and a float accumulator loses resolution over time. Integer add and shift take a cycle each and are exact. The resampler built this way performed comparably to the rational-rate resampler.
Applies elsewhere: Audio / DSP: arbitrary-ratio resamplers and wavetable playback • Games / graphics: texture stepping in software rasterizers • Embedded: timer-based fractional dividers
Watch out: The integer width bounds the ratio range and the timing resolution; make sure the step rounding error is acceptable for long runs.
Seen in liquid-dsp: 33448b394 2018-06-05 The build now uses `resamp.fixed.c` instead of `resamp.c`; `RESAMP(_execute)` advances `uint32_t phase` by `step = round((1<<24)/r)` and computes `index = phase >> 16`, replacing `RESAMP(_update_timing_state)` which did `tau += del; bf = tau*npfb; b = (int)floorf(bf); mu = bf - b`. Commit message says "comparable performance to rresamp (rational rate resampler)".

### liquiddsp-041 — Compare levels against thresholds in the linear domain, not in decibels
Lens: cpu-microopt · Source: liquid-dsp
Principle: When a measured power is converted to decibels only to compare it against a threshold, convert the threshold to linear units once when it is set and compare the raw measurement. Additive dB offsets become multiplicative factors.
Why it is faster: A logarithm per sample costs tens of cycles, while the comparison result is identical because log is monotonic. The conversion is moved to the rare setter call.
Applies elsewhere: Audio / DSP: squelch, noise gates and AGC thresholds • Web / backend: comparing log-scaled scores by comparing raw values • Embedded: RSSI threshold checks in radio firmware
Watch out: Keep the dB value for reporting where users expect it, and convert only on display. Watch for zero or negative values that the log path used to reject.
Seen in liquid-dsp: 49abd46b6 2009-12-10 In `src/framing/src/flexframesync.c`, `flexframesync_create` stores `powf(10.0f, squelch_threshold/10.0f)` and `flexframesync_execute` sets `_fs->rssi = agc_get_signal_level(...)` instead of `10*log10(...)`; the commit also switches the oscillator from `LIQUID_VCO` to `LIQUID_NCO`. No measurement given. • a3bb038d3 2010-04-28 `AGC(_execute_squelch)` in `src/agc/src/agc.c` drops `10*log10f(...)` on the signal level and compares linearly, while `AGC(_squelch_set_threshold)` now stores `powf(10.0f,_threshold / 10.0f)`; the auto-threshold headroom changes from addition to multiplication. Commit subject says "linear rssi (faster)"; no measurement given.

### liquiddsp-042 — Use the imaginary part of a conjugate product as a small-angle phase error
Lens: cpu-microopt · Source: liquid-dsp
Principle: When only a small phase difference between two complex values is needed as an error signal, take the imaginary part of x times conj(ref) instead of computing its exact angle with atan2.
Why it is faster: For small angles sin(theta) is close to theta, so the imaginary part is a good error estimate, and it costs two multiplies and a subtraction instead of an atan2 call.
Applies elsewhere: Audio / DSP: phase-locked loops and carrier recovery • Games / graphics: small-angle steering corrections • Embedded: motor control phase detectors
Watch out: The approximation saturates for large errors and scales with signal amplitude; normalize or limit loop gain accordingly.
Seen in liquid-dsp: f4b7a692a 2009-12-18 In `modem_demodulate_qam`, `modem_demodulate_bpsk` and `modem_demodulate_qpsk` (`src/modem/src/modem_demodulate.c`), `cargf(...)` (and `cabsf(x_hat)*cargf(...)`) was replaced with `cimagf(...)` for `phase_error`. No measurement given.

### liquiddsp-043 — Compute soft decisions with min-distance differences instead of transcendental functions
Lens: cpu-microopt · Source: liquid-dsp
Principle: Produce soft-bit confidence as the scaled difference between the squared distances to the nearest point carrying a 0 and the nearest carrying a 1 (the max-log approximation), then clamp to the output range, instead of evaluating tanh, exp or log per bit.
Why it is faster: Squared distances need only multiplies and adds, and the result is quantized to a small integer anyway, so the precision of the transcendental function is wasted. The commit says the result is faster than the tanh version.
Applies elsewhere: Audio / DSP: soft demodulators feeding Viterbi or LDPC decoders • ML / numerics: max approximations of log-sum-exp • Embedded: fixed-point receivers
Watch out: The max-log approximation loses a little decoding performance compared with the exact log-likelihood; check error rate at the operating signal-to-noise ratio.
Seen in liquid-dsp: 42f165c97 2011-07-22 `modem_demodulate_soft_bpsk()` and `modem_demodulate_soft_qpsk()` in `src/modem/src/modem_demodulate_soft.c` drop `tanhf(...)` and compute `LLR = (dmin_0 - dmin_1) * gamma`, then `soft_bit = LLR*16 + 127` clamped to 0..255; commit says "even faster than with tanh() function". No measurement given.

### liquiddsp-044 — Write fixed small-size cases as straight-line code with inline constants
Lens: cpu-microopt · Source: liquid-dsp
Principle: For a frequently used small fixed size (a second-order filter section, a 7- or 16-point DFT), provide a specialized routine with fixed-size inline arrays and fully unrolled arithmetic using compile-time constants, exploiting symmetries and trivial factors, instead of running the generic loop with tables and modulo indexing.
Why it is faster: Generic code pays for loop control, index arithmetic, table loads and dot-product objects sized for arbitrary orders. Straight-line code keeps everything in registers, lets trivial multiplies by 1 or -j become adds and swaps, and gives the compiler a fixed instruction schedule.
Applies elsewhere: Games / graphics: hand-written 4x4 matrix multiply and inverse • Audio / DSP: biquad cascades and small FFT codelets • ML / numerics: fixed 3x3 convolution kernels
Watch out: Code size grows quickly; reserve this for sizes that dominate runtime and test each specialization against the generic path.
Seen in liquid-dsp: 6d1638322 2010-02-16 Added `src/filter/src/iirfiltsos.c` with `struct IIRFILTSOS(_s) { TC b[3]; TC a[3]; TI v[3]; }` and an unrolled `IIRFILTSOS(_execute)`; previously sections ran through the generic `IIR_FILTER(_execute_norm)` with a shift loop and accumulation loops or dotprods. Message: "static struct, unrolled loops, etc." No measurement given. • 3b104f143 2012-04-20 `FFT(_create_plan_dft)` in `fft_dft.c` now dispatches nfft==7 to a new `FFT(_execute_dft_7)` with literal `g1..g3` constants and `g4..g6 = conjf(...)`; previously size 7 used generic `FFT(_execute_dft)`. No measurement given. • b9bd8b75f 2012-05-02 Adds `FFT(_execute_dft_16)` to `fft_dft.c`, dispatched from `FFT(_create_plan_dft)` when nfft==16, and `liquid_fft_estimate_method` routes `_nfft==16` to the DFT plan instead of the mixed-radix (Cooley-Tukey) plan. No measurement given.

### liquiddsp-046 — Compute squared magnitudes from components and simplify the algebra
Lens: cpu-microopt · Source: liquid-dsp
Principle: When only the squared magnitude of a complex value is needed, compute re*re + im*im instead of x*conj(x), reuse the value instead of recomputing it, and simplify chains such as 1/sqrt(a/n) squared to n/a.
Why it is faster: A full complex multiply does four multiplies and two adds and then discards the imaginary part; the component form does two multiplies and one add. Removing a square root and reciprocal that cancel saves expensive operations. One change gave about 7 percent speedup.
Applies elsewhere: Audio / DSP: power and energy estimation in AGC and detectors • Games / graphics: comparing squared vector lengths • ML / numerics: norms in complex-valued networks
Watch out: Algebraic simplification can change rounding and behaviour at zero; guard divisions explicitly.
Seen in liquid-dsp: 186ca669a 2011-08-09 `AGC(_estimate_input_energy)` and `AGC(_estimate_gain_true)` in `src/agc/src/agc.c` replace `crealf(_x * conj(_x))` with component products, and the buffer store reuses `x2`; commit says "speedup by about 7%". • 7e93c67ad 2011-10-20 `ofdmframesync_execute_seekplcp` in `src/multicarrier/src/ofdmframesync.c` accumulates component squares and replaces `g = 1/sqrtf(g/M); g = g*g;` with `g = M / g`; commit says "faster computation of initial gain estimate". No measurement given.

### liquiddsp-047 — Search for maxima with cheap monotone keys and cache the best key
Lens: cpu-microopt · Source: liquid-dsp
Principle: When finding the element with the largest magnitude, compare squared magnitudes (which preserve order) and take the square root only for the winner, and store the key of the current best rather than recomputing it on each comparison.
Why it is faster: A magnitude needs a square root per element, and recomputing the best's magnitude doubles the work per iteration. Comparing stored squared keys reduces each step to two multiplies, an add and a compare.
Applies elsewhere: Audio / DSP: correlation peak search • Games / graphics: nearest-object search by squared distance • ML / numerics: argmax over norms
Watch out: Squared values can overflow in integer or low-precision types; use a wider accumulator if needed.
Seen in liquid-dsp: 1539f8805 2012-12-05 In `PRESYNC(_correlate)` (`presync.c`) and `BPRESYNC(_correlate)` (`bpresync.c`) a new `abs_rxy_max` variable holds `ABS(rxy_max)` and is compared against instead of calling `ABS(rxy_max)` twice per iteration; no measurement given ("slight speed improvement"). • d1078bbed 2025-06-30 In `src/framing/src/qdetector.proto.c` `QDETECTOR(_execute_seek)` replaced `cabsf(_q->buf_time_1[i])` (commented `// <-- slow`) with `vi*vi + vq*vq` in the peak-search loop and added `rxy_peak = sqrtf(rxy_peak);` after the loop; no measurement given.

### liquiddsp-049 — Replace per-index power computations with an incremental product
Lens: cpu-microopt · Source: liquid-dsp
Principle: When a loop needs successive powers g^1, g^2, ... (modulo n), keep a running value multiplied by g each step instead of calling a power or modular-exponentiation routine per index, and store the sequence for reuse across loops.
Why it is faster: Each modpow call costs O(log i) multiplications and divisions; the incremental form costs one multiply and one modulo per index.
Applies elsewhere: Data / databases: rolling hash polynomial powers • ML / numerics: geometric sequences for decay factors or positional encodings • Native / systems: generating permutation sequences from a primitive root
Watch out: Watch for overflow of the intermediate product before the modulo; use a wider type.
Seen in liquid-dsp: 89a5f0e1b 2012-03-01 In `FFT(_execute_rader)` (`fft_rader.c`) the permutation and reverse-permutation loops that called `liquid_modpow(g, i, nfft)` per element now read from an array `s` filled by `c = (c * g) % nfft`; the code comment says it is "equivalent to but much faster than liquid_modpow(g, i+1, _q->nfft)". Subject says "much faster"; no measurement given.

### liquiddsp-050 — Hoist repeated expensive subexpressions into a local
Lens: cpu-microopt · Source: liquid-dsp
Principle: When the same transcendental or expensive call with identical arguments appears in several expressions in a loop body, compute it once into a local and reuse it.
Why it is faster: The compiler often cannot merge calls to library functions it does not know are pure, so each occurrence costs a full evaluation.
Applies elsewhere: Games / graphics: computing sin and cos of an angle once per object • Audio / DSP: shared complex exponentials in frequency response loops • Web / backend: repeated parsing or lookup of the same value in a handler
Watch out: Minor readability cost; otherwise safe.
Seen in liquid-dsp: fbb8763c9 2013-05-08 In `iir_group_delay` (`group_delay.c`) the term `c[i] * cexpf(_Complex_I*2*M_PI*_fc*i)` was computed twice per iteration for `t0` and `t1`; it is now computed once into `c0`; no measurement given.

### liquiddsp-051 — Swap buffer pointers instead of copying arrays between iterations
Lens: cpu-microopt · Source: liquid-dsp
Principle: In an iterative algorithm that keeps previous and current versions of vectors, swap the pointers to the two buffers at the end of each iteration instead of copying the current contents into the previous buffer.
Why it is faster: A pointer swap is constant time, whereas each copy moves the whole vector through memory every iteration.
Applies elsewhere: ML / numerics: iterative solvers and stencil time-stepping with double buffers • Games / graphics: front and back buffers in simulations • Audio / DSP: ping-pong block buffers
Watch out: Code that keeps pointers into the old buffers must be updated; make sure the final result is read from the right buffer after an odd number of iterations.
Seen in liquid-dsp: 225d884ca 2026-10-04 In `MATRIX(_cgsolve)` in `src/matrix/src/matrix.cgsolve.proto.c` the stack arrays become `*_buf` backing stores addressed through pointers, and the three per-iteration `memmove(x0, x1, ...)`, `memmove(d0, d1, ...)`, `memmove(r0, r1, ...)` calls are replaced by pointer swaps. No measurement given.

### liquiddsp-052 — Make the build select hand-vectorized kernel sources per target ISA
Lens: compiler-build · Source: liquid-dsp
Principle: When a project ships hand-vectorized implementations of a kernel, the build system must choose the variant matching the target (including every target name that has the ISA, and the widest available) instead of always compiling the portable fallback.
Why it is faster: Optimized sources that are never compiled give no benefit; missing target names or commented-out branches silently leave capable machines on scalar or narrower code.
Applies elsewhere: Native / systems: CMake or autotools selection of per-arch sources • ML / numerics: building per-ISA kernels in inference engines • Mobile: enabling NEON for every ARM ABI including Apple silicon
Watch out: Verify with a build log or symbol check which object was linked; test every branch in CI on matching hardware or emulation.
Seen in liquid-dsp: 1263e845e 2012-01-16 `configure.ac` switches `MLIBS_DOTPROD` on x86 from `dotprod_crcf.o` to `dotprod_crcf.mmx.o`, and `makefile.in` adds a rule for it; the SSE2 file itself is not in this diff. No measurement given. • c821187dd 2021-11-21 `configure.ac` now matches `arm|armv7*|armv8*` (adding plain `arm`, as reported for M1 Macs) to the NEON `dotprod_*.neon.o` objects and uses `-ffast-math` on `darwin*` instead of the Linux Cortex-A7 flags; no measurement given. • 515da3a00 2025-01-03 In `CMakeLists.txt` the `dotprod` target previously always used `dotprod_cccf.c`, `dotprod_crcf.c`, `dotprod_rrrf.c`, `sumsq.c`; it now chooses `.neon.c`, `.sse.c`, `.avx.c`, `.avx512f.c` or `.av.c` sources and adds `-msse4.1`, `-mavx2`, `-mavx512f` etc. based on new `NEON`/`SSE`/`AVX`/`AVX512`/`ALTIVEC` options; no measurement given. • 95311c078 2025-01-12 In `CMakeLists.txt` the previously commented-out `elseif (C_AVX512_FOUND)` branch selecting `dotprod_*.avx512f.c` and `sumsq.avx512f.c` with `${C_AVX512_FLAGS}` was enabled, and the `AVX512_CODE` test in `cmake/FindSIMD.cmake` was rewritten to use float `_mm512_loadu_ps`/`_mm512_mul_ps`; no measurement given. • 3676384a5 2025-06-27 In `CMakeLists.txt` the AVX2 branch now compiles `src/vector/src/vectorf.avx.c` instead of `vectorf.port.c`; the new file includes the generic `vector_add.proto.c`, `vector_norm.proto.c`, `vector_trig.proto.c` but `vectorf_mul.avx.c` for multiplication; no measurement given.

### liquiddsp-053 — Detect SIMD support at configure time with header and compile tests
Lens: compiler-build · Source: liquid-dsp
Principle: Probe the toolchain at configure time, by checking intrinsic headers or compiling a small intrinsic test program, and enable the vectorized code paths automatically when the test passes, rather than hard-disabling them or requiring a manual option.
Why it is faster: Off-by-default options and hard-coded macros mean most users never get the fast paths. Automatic probing enables them wherever the compiler can produce the code.
Applies elsewhere: Native / systems: CMake check_c_source_compiles for intrinsics • ML / numerics: build scripts enabling AVX2 or NEON kernels • Data / databases: optional SIMD acceleration in compression libraries
Watch out: A compile test proves the compiler supports the ISA, not that the runtime CPU does; pair it with runtime detection for distributed binaries.
Seen in liquid-dsp: 538d1d66f 2012-01-26 `configure.ac` adds `AC_CHECK_HEADERS(mmintrin.h xmmintrin.h emmintrin.h pmmintrin.h ...)`, and `src/dotprod/src/dotprod_rrrf.mmx.c` replaces `#define SSE3 0` / `#if SSE3` with `#if HAVE_PMMINTRIN_H`; commit notes "BUG: dotprod_cccf fails tests if SSE3 unavailable". No measurement given. • e0edc4a8a 2025-01-09 In `CMakeLists.txt` the NEON source selection changed from the manual `if (NEON)` option to `if (C_NEON_FOUND)`, the result of the compile check in the SIMD find module; no measurement given. • 9239ef7d8 2025-01-12 Added an `ALTIVEC_CODE` test using `vec_madd` and `CHECK_SIMD(C "ALTIVEC" " ;-fno-common -faltivec;/arch:altivec")` to `cmake/FindSIMD.cmake`, and `CMakeLists.txt` switched `elseif (ALTIVEC)` to `elseif (C_ALTIVEC_FOUND)` for the `dotprod_*.av.c` sources; the commit notes the test may not be correct; no measurement given. • 6adda17e5 2025-01-12 `cmake/FindSIMD.cmake` gained an `SSE4_CODE` test (`_mm_loadu_ps`, `_mm_mul_ps`) checked with `-msse4.2`; `CMakeLists.txt` changed `elseif (SSE)` to `elseif (C_SSE4_FOUND)` and added `target_compile_options(dotprod PUBLIC -msse4.2)`; the SSE source files now include `<immintrin.h>` unconditionally instead of `HAVE_SSE*` guarded headers; no measurement given.

### liquiddsp-055 — Enable instruction sets per source file when dispatching at runtime
Lens: compiler-build · Source: liquid-dsp
Principle: When a binary contains kernels for several ISAs selected at runtime, enable each extension only in the file that implements it, using a target pragma or attribute, instead of adding every ISA flag to the whole library.
Why it is faster: Library-wide flags let the compiler auto-vectorize ordinary code with the widest ISA, which crashes on CPUs lacking it and defeats runtime dispatch; in one case AVX code was built with AVX-512 enabled and crashed under valgrind.
Applies elsewhere: Native / systems: __attribute__((target("avx2"))) on specific functions • ML / numerics: per-file ISA flags in multi-arch kernels • Data / databases: SIMD-accelerated hashing in portable builds
Watch out: Inlined helpers from headers compile with the caller's target; mark them consistently or keep them in the per-ISA files.
Seen in liquid-dsp: 05be016a7 2026-07-13 Removes the `target_compile_options(dotprod PUBLIC ${C_*_FLAGS})` blocks from `CMakeLists.txt` and adds `#pragma GCC target("sse")`, `("avx")` and `("avx512f,avx512dq,avx512vl,avx512bw,fma")` at the top of the respective `dotprod_*.c` SIMD files; the message notes AVX code had been compiled with AVX-512 extensions, crashing valgrind. No measurement given.

### liquiddsp-056 — Keep coefficient copies for every input alignment to allow aligned vector loads
Lens: simd · Source: liquid-dsp
Principle: When the input pointer of a vector kernel can have any alignment, store one copy of the coefficient array for each possible element misalignment (shifted by 0 to lanes-1 elements) and pick the copy matching the input's address, so all loads in the loop are aligned; for real coefficients against interleaved complex input, also duplicate each coefficient for the real and imaginary lanes.
Why it is faster: Older SIMD units like AltiVec have no unaligned load, and on others unaligned loads cost more. Shifting the coefficients instead of the data allows aligned multiply-adds on any input with no per-call realignment.
Applies elsewhere: Native / systems: PowerPC and older ARM SIMD code • Audio / DSP: FIR filters reading from arbitrary positions in a history buffer • ML / numerics: convolution kernels on hardware with strict alignment
Watch out: Memory for coefficients multiplies by the lane count. On modern x86 and ARMv8 unaligned loads are nearly free, so this is rarely worth it there.
Seen in liquid-dsp: 73b44cd65 2009-12-09 Added `src/dotprod/src/dotprod_rrrf.av.c` with an AltiVec `dotprod_rrrf_execute` using `vec_madd` on 4 accumulators and `h[al]` chosen by `((int)_x & 15)/sizeof(float)`; `configure.in` selects it on powerpc. No measurement given. • f10212f4b 2011-05-20 New `src/dotprod/src/dotprod_crcf.av.c` adds `dotprod_crcf_create()` building four shifted, duplicated coefficient arrays and `dotprod_crcf_execute()` using `vec_madd` with four accumulators `s0..s3`; `configure.ac` links it for powerpc targets. No measurement given.

### liquiddsp-058 — Unroll SIMD reductions with independent accumulators and dispatch on length
Lens: simd · Source: liquid-dsp
Principle: For long vectors, unroll the vector loop to handle four registers per iteration into four independent accumulators combined after the loop, and choose between the unrolled and simple kernel at run time by vector length.
Why it is faster: A single accumulator serializes on add latency (several cycles), leaving SIMD units idle; four independent chains keep the pipeline full. The length check keeps short vectors on the simple loop where unrolling only adds overhead.
Applies elsewhere: ML / numerics: dot products and norms in BLAS-like code • Audio / DSP: long FIR filters • Data / databases: vectorized SUM and SUM of squares aggregates
Watch out: The threshold must be tuned per ISA (16, 32 or 64 elements in different kernels). One unrolled complex kernel carried a known-bug comment, and another showed no gain from unrolling, so test correctness and measure.
Seen in liquid-dsp: 4d950027e 2012-01-15 Adds `dotprod_rrrf_execute_mmx4` in `src/dotprod/src/dotprod_rrrf.mmx.c` and makes `dotprod_rrrf_execute` call it when `_q->n >= 16`, else `dotprod_rrrf_execute_mmx`. No measurement given. • d781f7f1b 2012-01-17 Adds `dotprod_crcf_execute_mmx4` in `src/dotprod/src/dotprod_crcf.mmx.c` and makes `dotprod_crcf_execute` use it when `_q->n >= 32`; the code carries a "FIXME : something wrong with this method" comment. No measurement given. • 5fc76188d 2012-01-20 Implements the previously stubbed `dotprod_cccf_execute_mmx4` in `src/dotprod/src/dotprod_cccf.mmx.c` (with `_mm_mul_ps`, `_mm_shuffle_ps`, `_mm_addsub_ps`) and makes `dotprod_cccf_execute` call it; commit says "tests pass". No measurement given. • ad62a9bec 2012-08-04 `dotprod_rrrf_execute` in `src/dotprod/src/dotprod_rrrf.sse4.c` now calls new `dotprod_rrrf_execute_sse4u` when `_q->n >= 16`, which issues four `_mm_dp_ps` per iteration; a comment notes "these additions are by far the limiting factor" and the subject says "needs some help". No measurement given. • b49402030 2014-01-08 Added `dotprod_rrrf.neon.c` with `dotprod_rrrf_run` (one `float32x4_t` accumulator) and `dotprod_rrrf_run4` (four accumulators, 16 floats per iteration); `dotprod_rrrf_execute` picks `run4` when `n >= 16`, and `configure.ac` selects the NEON object for ARM with `-mfpu=neon -ffast-math`. No measurement given. • 0c8aa65ca 2022-11-19 In `src/dotprod/src/sumsq.avx.c`, `liquid_sumsqf` becomes a dispatcher that calls the original loop (renamed `liquid_sumsqf_avx`) when `_n < 32` and a new `liquid_sumsqf_avxu` that loads and squares four `__m256` vectors per iteration otherwise; an equivalent unrolled version is added to `sumsq.sse.c`. No measurement given. • 583cf31ca 2022-11-19 In `src/dotprod/src/sumsq.avx.c`, `liquid_sumsqf` becomes a dispatcher that calls the original loop (renamed `liquid_sumsqf_avx`) when `_n < 32` and a new `liquid_sumsqf_avxu` that loads and squares four `__m256` vectors per iteration otherwise; an equivalent unrolled version is added to `sumsq.sse.c`. No measurement given.

### liquiddsp-060 — Keep SIMD accumulators in registers instead of unions and scalar temporaries
Lens: simd · Source: liquid-dsp
Principle: Declare SIMD accumulators as plain vector types, keep partial sums in registers across the loop, and store to memory only once after the loop; continue scalar tail accumulation in the folded lanes rather than copying them into new locals.
Why it is faster: Unions of vector and float arrays, or reading lanes each iteration, force the compiler to spill registers to the stack and reload them, adding store-to-load latency. Register-only accumulation lets the loop run at arithmetic throughput.
Applies elsewhere: Native / systems: hand-written SSE, AVX or NEON kernels • ML / numerics: custom reduction kernels • Games / graphics: SIMD math libraries
Watch out: Inspect generated assembly; some compilers handle unions well and the change is neutral. Use explicit store intrinsics for the final unload.
Seen in liquid-dsp: 2342dfd29 2012-01-17 `dotprod_crcf_execute_mmx` in `src/dotprod/src/dotprod_crcf.mmx.c` replaces `sum_i`/`sum_q` locals with in-place updates of `sum.w[0]`/`sum.w[1]`; commit says "accessing array directly for further speed improvements". No measurement given. • 36536b494 2012-01-17 `dotprod_rrrf_execute_mmx4` in `src/dotprod/src/dotprod_rrrf.mmx.c` replaces union-based `total += s0.w[0] + ...` with four `__m128` accumulators reduced by `_mm_hadd_ps` after the loop. No measurement given. • a1403a996 2012-01-26 `dotprod_rrrf_execute_mmx` and `dotprod_rrrf_execute_mmx4` in `src/dotprod/src/dotprod_rrrf.mmx.c` replace `union { __m128 v; float w[4]; }` with `__m128` and unload via `_mm_store_ss`/`_mm_store_ps` into an aligned `w[4]`; commit says "eliminate unions, stricly SIMD". No measurement given.

### liquiddsp-061 — Lay out complex coefficients duplicated per lane to vectorize complex products
Lens: simd · Source: liquid-dsp
Principle: For dot products against interleaved complex input, prepare coefficients at setup time: duplicate each real coefficient across the real and imaginary lanes, or for complex coefficients build separate arrays of duplicated real parts and duplicated imaginary parts. The loop then does plain vector multiplies over the interleaved input, combined with a lane swap and add-subtract.
Why it is faster: Interleaved complex data does not map directly onto lane-wise multiply; duplicating coefficients once moves the shuffling out of the inner loop and gives two to four complex products per vector instruction.
Applies elsewhere: Audio / DSP: complex FIR filters and correlators in radios • ML / numerics: complex-valued matrix kernels • Games / graphics: SIMD quaternion or 2D rotation batches
Watch out: Coefficient memory doubles or quadruples. The add-subtract instruction requires SSE3 or later; provide a fallback or detect it.
Seen in liquid-dsp: d3f9e4579 2012-01-20 New file `src/dotprod/src/dotprod_cccf.mmx.c` with `dotprod_cccf_execute_mmx` using `_mm_mul_ps`, `_mm_shuffle_ps(..._MM_SHUFFLE(2,3,0,1))` and `_mm_addsub_ps`; `dotprod_cccf_create` builds the duplicated `hi`/`hq` arrays. No measurement given. • bf17b8b0d 2014-01-09 Added `dotprod_crcf.neon.c`: `dotprod_crcf_create` builds `h[2*i+0] = h[2*i+1] = _h[i]`, and `dotprod_crcf_execute_neon` casts `_x` to `float*` and accumulates `vmulq_f32(h,v)` over `2*n` floats, folding lanes 0+2 and 1+3 into real and imaginary parts; a 4x unrolled variant is used for `n >= 32`. No measurement given. • e76cbabdd 2014-01-10 Added `dotprod_cccf.neon.c`: `dotprod_cccf_create` fills `hi` and `hq` as `{re0,re0,re1,re1,...}` and `{im0,im0,im1,im1,...}`; `dotprod_cccf_execute_neon` accumulates `vmulq_f32(v,hi)` and `vmulq_f32(v,hq)` then folds `(wi[0]-wq[1])+(wi[2]-wq[3])` and `(wi[1]+wq[0])+(wi[3]+wq[2])`. A code comment on the unrolled variant notes "unrolling doesn't show any appreciable performance difference". • 066acfa78 2022-11-17 Adds `src/dotprod/src/dotprod_cccf.avx.c` with `dotprod_cccf_execute_avx` (using `_mm256_mul_ps`, `_mm256_shuffle_ps`, `_mm256_addsub_ps`) and selects the new AVX objects in `configure.ac` instead of the 4-wide SSE versions when AVX/AVX2 is detected; also adds AVX `dotprod_rrrf` and `dotprod_crcf` kernels. No measurement given. • 268fee41e 2022-11-17 Adds `src/dotprod/src/dotprod_cccf.avx.c` with `dotprod_cccf_execute_avx` (using `_mm256_mul_ps`, `_mm256_shuffle_ps`, `_mm256_addsub_ps`) and selects the new AVX objects in `configure.ac` instead of the 4-wide SSE versions when AVX/AVX2 is detected; also adds AVX `dotprod_rrrf` and `dotprod_crcf` kernels. No measurement given.

### liquiddsp-062 — Defer complex recombination shuffles until after the accumulation loop
Lens: simd · Source: liquid-dsp · Also: VOLK
Principle: In a vectorized complex dot product, accumulate the products against duplicated real parts and duplicated imaginary parts into two separate accumulators and do the lane swap and add-subtract once after the loop, instead of per iteration.
Why it is faster: The recombination is linear, so it commutes with the summation; moving it out of the loop removes a shuffle and an add-subtract from every iteration.
Applies elsewhere: Audio / DSP: complex correlators • ML / numerics: complex GEMM micro-kernels • Native / systems: any SIMD loop that applies a fixed linear permutation before accumulating
Watch out: Needs an extra accumulator register; check register pressure in heavily unrolled loops.
Seen in liquid-dsp: 066acfa78 2022-11-17 In `src/dotprod/src/dotprod_cccf.avx.c`, `dotprod_cccf_execute_avx4` (used when `_q->n >= 64`) unrolls 4x into `sumi`/`sumq` accumulators and applies `_mm256_shuffle_ps` once and folds with add/sub in scalar code after the loop, whereas `dotprod_cccf_execute_avx` shuffles and calls `_mm256_addsub_ps` every iteration. No measurement given. • 268fee41e 2022-11-17 In `src/dotprod/src/dotprod_cccf.avx.c`, `dotprod_cccf_execute_avx4` (used when `_q->n >= 64`) unrolls 4x into `sumi`/`sumq` accumulators and applies `_mm256_shuffle_ps` once and folds with add/sub in scalar code after the loop, whereas `dotprod_cccf_execute_avx` shuffles and calls `_mm256_addsub_ps` every iteration. No measurement given. • Also seen in VOLK (volk-025): 5e92aa3 2011-01-25 New `volk_32fc_conjugate_dot_prod_unaligned_sse3` (alongside a two-accumulator `_generic`) in `volk_32fc_conjugate_dot_prod_unaligned.h`; no measurement given. • 0e9d89a 2017-05-12 Adds `volk_32fc_x2_conjugate_dot_prod_32fc_u_avx` / `_a_avx` in `volk_32fc_x2_conjugate_dot_prod_32fc.h` using `_mm256_complexconjugatemul_ps`; commit message says they "appear to be maybe 10% faster than SSE" and that the generic version is "~magnitude better" than a naive `result += a * lv_conj(b)` loop. • c554c95 2019-05-20 In `volk_32fc_x2_conjugate_dot_prod_32fc_{u,a}_avx`, inlined the logic of `_mm256_complexconjugatemul_ps` into two accumulators updated with `_mm256_mul_ps`/`_mm256_addsub_ps` and moved the `_mm256_permute_ps` swap after the loop; message: "This allows the removal of two instructions in the loop (xorps and shufps). Small speed gain." No measurement given.

### liquiddsp-064 — Provide kernels for wider vector registers when the CPU supports them
Lens: simd · Source: liquid-dsp
Principle: When the target supports wider registers (256 or 512 bits), provide dedicated kernels that process the full width per iteration and use the ISA's native reduction, instead of running the narrower implementation, and select them when available.
Why it is faster: Doubling lanes doubles arithmetic per instruction for contiguous data; native reduce instructions also shorten the final fold compared with hadd shuffles through a stack array.
Applies elsewhere: ML / numerics: AVX-512 inference kernels • Data / databases: vectorized scans and aggregates • Audio / DSP: long dot products on servers
Watch out: Wide vector units can lower clock frequency on some CPUs, and short vectors gain nothing; keep length-based dispatch. Duplicate commits of the same kernel are a sign to check what is actually built.
Seen in liquid-dsp: d547d63ff 2022-10-05 Added `sumsq.avx.c` whose `liquid_sumsqf` uses `_mm256_loadu_ps`, `_mm256_mul_ps`, `_mm256_add_ps`, then `_mm256_hadd_ps` twice and `_mm256_extractf128_ps` to fold; `configure.ac` selects it with `-mavx` when AVX is detected, ahead of the SSE4.1 path. No measurement given. • 4115f5adf 2022-10-05 Same change as d547d63ff (duplicate commit with identical `sumsq.avx.c`, `configure.ac` and `makefile.in` edits): `liquid_sumsqf` in `sumsq.avx.c` uses `_mm256_loadu_ps`/`_mm256_mul_ps`/`_mm256_add_ps` with an `_mm256_hadd_ps` + `_mm256_extractf128_ps` fold, enabled with `-mavx`. No measurement given. • 0267234b5 2023-03-25 Added `dotprod_rrrf.avx512f.c`, `dotprod_crcf.avx512f.c` and `dotprod_cccf.avx512f.c` (using `_mm512_mul_ps`, `_mm512_reduce_add_ps`, `_mm512_fmaddsub_ps`, `_mm512_mask_reduce_add_ps`) with 64-byte aligned coefficients, and changed `configure.ac` so AVX512 builds link these instead of the `.avx.o` objects; no measurement given. • 47215ed7a 2023-03-25 Added `src/dotprod/src/sumsq.avx512f.c` with `liquid_sumsqf_avx` (16-wide), `liquid_sumsqf_avxu` (64 floats per iteration) and `liquid_sumsqf` choosing between them at `_n < 64`; `configure.ac` now links `sumsq.avx512f.o` instead of `sumsq.avx.o` for AVX512 builds; no measurement given. • 56331a1ff 2023-03-25 Diff is identical to commit 0267234b5 (same patch committed twice): adds `dotprod_rrrf.avx512f.c`, `dotprod_crcf.avx512f.c`, `dotprod_cccf.avx512f.c` and switches the AVX512 branch of `configure.ac` to them; no measurement given. • 5a30cb57b 2023-03-25 Diff is identical to commit 47215ed7a (same patch committed twice): adds `src/dotprod/src/sumsq.avx512f.c` and links `sumsq.avx512f.o` for AVX512 builds in `configure.ac`; no measurement given.

### liquiddsp-065 — Store vector results directly with unaligned stores, not via bounce buffers
Lens: simd · Source: liquid-dsp
Principle: When the destination may be unaligned, write each result register with an unaligned store instruction straight to the output instead of storing to an aligned temporary and copying it out.
Why it is faster: The bounce adds a store, a load and a memmove call per register; on modern CPUs an unaligned store to aligned addresses runs at full speed.
Applies elsewhere: Native / systems: SIMD string and buffer routines • ML / numerics: writing kernel outputs into strided tensors • Audio / DSP: in-place gain on caller-provided buffers
Watch out: Very old CPUs penalize unaligned stores more; measure on the oldest supported target.
Seen in liquid-dsp: 80e6ebbb8 2025-06-27 In `src/vector/src/vectorf_mul.avx.c`, `liquid_vectorf_mul` and `liquid_vectorf_mulscalar` replaced `_mm256_store_ps(w, y); memmove(&_y[i], w, 8*sizeof(float));` with `_mm256_storeu_ps(&_y[i], y);` and dropped the aligned `w[8]` array; no measurement given.

### liquiddsp-069 — Order matrix multiply loops so the innermost loop is unit-stride
Lens: memory-layout · Source: liquid-dsp · Also: CMSIS-DSP
Principle: For row-major matrices, use the i-k-j loop order: broadcast one element of the left matrix and accumulate it times a contiguous row of the right matrix into a contiguous output row, instead of a dot product that walks a column of the right matrix.
Why it is faster: Walking a column touches a new cache line per element, while the i-k-j inner loop streams contiguous memory and vectorizes. The change gave moderate gains for n of 64 and up and negligible change on small matrices.
Applies elsewhere: ML / numerics: naive GEMM and convolution fallbacks • Games / graphics: batch transforms on row-major data • Data / databases: column versus row traversal of tables
Watch out: For large matrices blocking or a BLAS library is still far faster; the output row must be zeroed first.
Seen in liquid-dsp: 466f6e7cd 2026-10-04 `MATRIX(_mul)` in `src/matrix/src/matrix.math.proto.c` replaces the r-c-i dot-product form with zeroing the output row then `z[c] += x * y[c]` over `y = _Y + i*_YC`; the message reports "moderate performance improvement for square matrix multiplication (n=64+)" and "negigible performance on small matrices". • Also seen in CMSIS-DSP (cmsisdsp-045): 2bd52924 2022-07-29 In `arm_mat_qr_f64` (and the f32/f16 scalar paths) the `v.T A(col:,col:)` step was rewritten from a per-column dot product striding by `numCols` to a row-major accumulation into `pTmpB`, unrolled over 4 rows (`pa0..pa3`), and the rank-1 update now hoists `f = beta * pTmpA[j]` out of the inner loop; no measurement given. • 2bd52924 2022-07-29 Added an `ARM_MATH_MVEF` (Helium) version of `arm_mat_qr_f32` (and `arm_mat_qr_f16`) that uses `vfmaq_n_f32` over 4 rows per pass with `vgetq_lane` broadcasts and `vctp32q`/`vst1q_p_f32` for the tail; no measurement given.

### liquiddsp-071 — Implement bulk writes as contiguous block copies, not repeated single pushes
Lens: batch-processing · Source: liquid-dsp
Principle: A function that writes an array into a buffer should copy the largest contiguous run up to the next wrap or compaction point with one memory copy, instead of calling the single-element append routine in a loop.
Why it is faster: Each single push repeats bounds checks, index updates and occasional compaction; a block copy pays those once per run and lets memcpy move data at full bandwidth. The commit reports 4 to 10 times faster writes across buffer sizes.
Applies elsewhere: Native / systems: ring buffers fed by read() or DMA in large chunks • Web / backend: appending batches to in-memory queues or byte builders • Audio / DSP: pushing a whole audio block into filter history
Watch out: Keep the single-element path consistent with the bulk path; differences in wrap handling are a common source of bugs. Test block sizes larger than the buffer.
Seen in liquid-dsp: b1bf3761f 2026-10-04 `WINDOW(_write)` in `src/buffer/src/window.proto.c` replaces the loop calling `WINDOW(_push)` with a loop that memmoves `count = mask - read_index` samples at a time, compacting the window only when the read index reaches the mask; the message reports "substantial speed improvement (4 to 10 times faster) across various buffer sizes and write operations".
