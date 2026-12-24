# Lens: signal-processing (45 techniques)

Transforms, filters, resampling and other numeric kernels over samples and pixels.

Format: `id | title | principle (first sentence)`. `[path: x]` names the page of `../paths/` where the technique was measured against others for the same problem; a line without it was not compared. The id prefix names the cards file: `../cards/<prefix>.md`.

- astcenc-101 | Clamp a vertical filter once per row, not per pixel | For the vertical pass, the number of rows cut off at the top or bottom is the same for all pixels of a row. [path: filter-columns-with-borders]
- csound-095 | Update a sliding Fourier transform from the entering and leaving sample | If the analysis window moves by one sample, each frequency bin changes only by the difference of the new and the oldest sample, followed by a fixed rotation.
- csound-098 | Solve a least-squares fit once and apply it as fixed weights | Fitting a polynomial to equally spaced samples is linear in the samples. [path: polynomial-fitted-to-each-window]
- faiss-109 | Replace a dense random matrix with sign flips and butterflies | A random rotation spreads energy evenly over the dimensions.
- ffmpeg-273 | Fold scale, normalisation and rounding constants into coefficients that are already applied | If a pipeline multiplies by a table and later multiplies or shifts by a constant, multiply the table by that constant at init. (also: KFR, PFFFT, Filament, SoundTouch, Highway, libjpeg-turbo, Embree, astc-encoder, libjxl, r8brain-free-src) [path: block-scaled-changed-and-divided]
- ffmpeg-275 | Use transform structure: split-radix recursion and compute only the non-redundant half | Choose the factorisation with the lowest operation count (split-radix for power-of-two FFTs) and exploit output symmetry: an inverse MDCT of N outputs contains only N/2 independent values, so compute those…
- ffmpeg-276 | Interpolate two filter outputs instead of interpolating every coefficient | A polyphase resampler with linear interpolation between adjacent phases can either blend the two coefficient sets per tap and then filter, or filter with each set and blend the two results. (also: speexdsp) [path: stored-signal-read-between-its-samples]
- ffmpeg-277 | Add a tiny kernel for the degenerate input, and a batched one for runs of it | When a transform's input very often has only its first (DC) coefficient set, or none, detect that from a count you already have and run a constant-fill kernel instead of the full transform. (also: x264, SVT-AV1)
- ffmpeg-278 | Convert straight from source to destination representation; skip the canonical intermediate when no stage needs it | Pipelines often normalise input to one internal format, process, then convert out. (also: libvips)
- ffmpeg-279 | Compute half of a symmetric filter bank and generate trig values by recurrence | Windowed-sinc filters are symmetric and their phases share sine values.
- ffmpeg-280 | Evaluate a symmetric function once and apply it to both mirrored positions | When weights are symmetric around the centre (windows, linear-phase filters, radial kernels), compute each weight once in a half-length loop and use it for index i and index n-1-i. (also: r8brain-free-src) [path: polynomial-fitted-to-each-window]
- ffmpeg-281 | Compute the shared product once per butterfly and derive both outputs by add and subtract | In rotation and butterfly stages the two (or four) outputs contain the same products with opposite signs.
- ffmpeg-282 | Build non-power-of-two transforms from a tiny odd kernel combined with the optimised power-of-two one | For a length N = small odd factor x power of two, run several interleaved power-of-two transforms and merge them with a fixed 3-, 5- or 15-point kernel, using a precomputed index map.
- ffmpeg-283 | Sum in the transform domain and run one inverse transform per output | A linear transform commutes with addition. (also: Go, libsodium)
- ffmpeg-284 | When the interpolation fraction is exactly zero, call the non-interpolating kernel | A polyphase resampler that blends two adjacent filter phases can skip the blend whenever the phase lands exactly on a table entry. [path: items-interpolated-from-a-small-grid]
- ffmpeg-285 | Precompute the minimal swap list for an in-place permutation | To permute a buffer in place, analyse the permutation once and store only the indices that start a non-trivial cycle; at run time follow each cycle with a single temporary.
- ffmpeg-286 | Run a divide-and-conquer kernel bottom-up instead of by call/return recursion | When a recursive algorithm always bottoms out in the same base case, start at the base case and construct ever larger results in a loop, jumping straight between stages.
- ffmpeg-287 | Assemble transforms from small registered kernels chosen by priority | Instead of one monolithic routine per transform type and size, register small building blocks (each stating the sizes, factors and CPU features it supports and a priority) and let an init-time constructor…
- ffmpeg-289 | Exploit known-zero regions of a transform's input | Decoders know where the last non-zero coefficient lies. (also: dav1d, SVT-AV1)
- ffmpeg-290 | Process vertical passes in blocks of columns through a packed scratch buffer | A column-at-a-time vertical filter walks memory with a large stride and cannot be vectorised across columns.
- flac-057 | Keep the intermediate results of a recursion that grows the model step by step | Some solvers build the solution for size n from the solution for size n - 1. [path: models-of-every-size, one-model-size-chosen-by-its-error]
- harfbuzz-148 | Compute exact pixel coverage with a running sum along the row | Each edge piece writes two numbers into the cell it crosses: its signed height and the area on its left. (also: Skia)
- jpegturbo-082 | Test for an all-zero tail and replace the transform by a fill | In a separable transform, a row or column whose elements are all zero except the first has a constant result.
- jpegturbo-084 | Produce a smaller result directly from the low-frequency part of the data | When the consumer needs a reduced version, use a representation that already separates coarse from fine detail and evaluate only the coarse part at the target size.
- kfr-052 | Use a self-sorting variant when a scratch buffer is affordable | Some in-place algorithms leave the result scrambled and need a final reordering.
- kfr-053 | Pack real data into a half-size complex transform | A real sequence of length N can be reinterpreted as N/2 complex values, transformed once and separated afterwards. (also: speexdsp, libvips, Eigen, Csound, SLEEF)
- kfr-054 | Precompute the part of a sum that cannot change within the block | A partitioned convolution sums products of filter partitions with past input blocks.
- kfr-055 | Change the sample rate by using different forward and inverse transform sizes | For ratios that are powers of two and long filters, transform a block, shape the spectrum, then invert at a different size. (also: r8brain-free-src)
- kfr-056 | Compute only the outputs you keep and only the inputs that are non-zero | Rate conversion by L/M is defined as inserting zeros, filtering and discarding. (also: r8brain-free-src)
- kfr-057 | Compute only the wanted frequency bins with a two-term recurrence | If just a few spectral bins are needed, run a second-order recurrence per bin instead of a full transform.
- libjxl-115 | Blur with a recursive filter whose cost does not grow with the radius | A bell shaped kernel can be written as a sum of a few cosines cut off at a point where they are zero.
- libvips-084 | Approximate a large filter by a few boxes with running sums | Cut the shape of a filter kernel into horizontal layers.
- libvips-086 | Shrink by a whole factor with boxes, then finish with the good filter | For a strong reduction, average whole blocks first until a factor of about two or three is left.
- pffft-029 | Use a cheaper product when one operand is known to be real | A symmetric, zero-phase filter has a purely real frequency response. (also: r8brain-free-src)
- pffft-032 | Decimate with integrators and combs in wrapping integers | A cascade of running sums at the input rate, then differences at the output rate, equals a moving-average filter of any length without multiplications.
- r8brain-032 | Trade waiting time for less work with longer transform blocks | Block filtering throws away as many outputs of each transform as the filter is long.
- skia-123 | Write a ring buffer twice so windows are contiguous | Store each new sample at position p and at p + size. [path: taps-of-a-signal-delayed-twice, window-over-ring-buffer]
- soundtouch-021 | Weight the fixed side of a repeated correlation once | When one block is compared with many shifted blocks under the same weights, multiply the weights into the fixed block before the loop.
- speexdsp-055 | Use the transposed form so a recursive filter keeps one state array | The direct form of a recursive filter keeps past inputs and past outputs. (also: Csound)
- speexdsp-056 | When splitting into two bands, compute only kept samples and share the products | A band split followed by keeping every second sample wastes half the filtering.
- speexdsp-060 | Run a long filter as equal blocks in the frequency domain | Cut a long impulse response into pieces of one block each and transform every piece once. (also: SuperCollider, Csound)
- svtav1-125 | Compute only the outputs that are kept | If only the low part of a transform is used, leave out all operations that lead to the other outputs, in both directions.
- svtav1-126 | Measure dropped data before reordering it | If part of the data is only summed and then discarded, do the sum before a costly reordering.
- svtav1-128 | Derive neighbouring results in one pass | If the results for left and right neighbours use the same intermediate values one step apart, compute the values once and use each of them twice.
- x264-099 | Compare simple predictions in the transform domain where they are sparse | A linear transform of a difference equals the difference of the transforms.
