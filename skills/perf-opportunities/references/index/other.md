# Lens: other (40 techniques)

Techniques that fit no other lens.

Format: `id | title | principle (first sentence)`. `[path: x]` names the page of `../paths/` where the technique was measured against others for the same problem; a line without it was not compared. The id prefix names the cards file: `../cards/<prefix>.md`.

- ares-083 | Move the loop inside the callee | When a dispatcher calls a component repeatedly until the component is "caught up", put that loop inside the component. (also: speexdsp) [path: parts-that-are-stepped-until-they-catch-up]
- ares-097 | Store a counter in the unit its hottest consumer uses | If a counter is converted on every read in a hot loop, for example multiplied by a clock ratio, store it already scaled. [path: counter-read-in-another-unit]
- cmsisdsp-048 | Encode long generated call sequences as a table-driven dispatch loop | When generated code would emit a long straight-line sequence of calls in a fixed order, such as a static schedule, emit an array of indices into a table of polymorphic objects and run it with a small loop.
- dolphin-037 | Hoist expensive lookups out of hot paths | Singleton accessors, plugin registries, symbol-table lookups and OS time calls look cheap at the call site but can involve locks, maps or syscalls. (also: fmt)
- dolphin-048 | Replace a general math call with its special case | Library functions like `pow` handle arbitrary exponents with logs and exponentials. (also: libvips, Faust, NumPy, Cycles) [path: power-curve-on-floats, power-with-a-half-exponent, power-to-the-quarter]
- dolphin-079 | Make sure one-time initialization really runs only once | A "build the table if it is empty" guard that tests a table entry can fail silently when that entry is legitimately zero after the build, so the table is rebuilt on every call. [path: table-made-at-first-use]
- dolphin-094 | Put costly accuracy behind per-workload switches | When a faithful but slow code path matters to only a few inputs, make it opt-in per item, with the fast approximation as the default. (also: DuckStation, Jolt Physics, PCSX2, ares, Flycast)
- dolphin-107 | Skip output-only work when a generator runs just to compute a key | When one routine both computes a cache key and emits the artifact, the key-only pass runs on every lookup, so any string formatting, canary checks or driver queries it performs are pure waste. [path: key-without-its-text]
- dolphin-122 | Pay for debugging hooks only when they're used | Debug support can quietly tax every user. (also: ares, CPython) [path: hooks-in-an-interpreter]
- dolphin-189 | Hoist per-iteration setup and teardown out of the loop | If a loop body saves and restores some state, or takes a lock and checks status, on every iteration, and nothing between iterations needs the restored state, do it once around the loop. [path: lock-and-state-around-each-item]
- dolphin-221 | Stay in integer arithmetic when the range allows it | Converting small integers to float to subtract, square and accumulate costs conversions and float latency. (also: FFmpeg)
- dolphin-230 | Recognize operations that are no-ops and emit nothing | Some general operations reduce to nothing, or to something trivial, for particular operands: OR with zero into itself, a blend that keeps the destination, a filter tap whose weight is zero. (also: PPSSPP)
- dolphin-280 | Use the lightweight UI component for append-only text, and bound it | Rich-text widgets keep a full document model and re-layout costs grow as content grows.
- duckstation-033 | Use fixed-point arithmetic instead of float round trips | Converting integers to float and back for a multiply costs conversions, rounding logic and branches.
- duckstation-043 | Apply targeted updates instead of re-running global reconfiguration | Routing a frequent UI control through a generic "settings changed" path can rebuild or re-check many subsystems on every tick of the control.
- duckstation-183 | Skip presenting frames that didn't change | If the producer hasn't generated a new frame, presenting the old one again costs GPU and compositor time for no visible change.
- duckstation-224 | Make disabled diagnostics nearly free | Logging and debug markers sit on hot paths.
- duckstation-300 | Use invariants to pick a cheaper equivalent operation | Signed division by a power of two needs a rounding fixup for negatives, but if negatives get clamped to zero afterwards, an arithmetic shift gives the same result. (also: FLAC) [path: divide-then-at-least-zero]
- flycast-227 | Short-circuit hot guest system calls at a magic address | When a guest OS calls a known service through a fixed entry point, the emulator can intercept it at dispatch and compute the answer natively, skipping thousands of emulated instructions.
- melonds-007 | Update each component only as often as its precision requires | Split periodic work into tiers by how fine-grained its observable effect is. [path: slow-units-in-lock-step]
- melonds-054 | Do nothing when nothing is happening | Idle work burns CPU and battery and steals time from the threads that matter. (also: mGBA, Bevy)
- melonds-113 | Pace frames with a high-resolution clock and carried-over error | Frame limiters built on millisecond ticks and ad-hoc resyncs either oversleep (stutter) or busy-spin. (also: Bevy) [path: frames-at-an-even-pace]
- melonds-119 | Make generated code visible to your profiler | Sampling profilers attribute time by mapping instruction addresses to symbols. (also: PCSX2)
- melonds-131 | Check a cheap precondition before an expensive call that will fail | Some API calls are slow even when they fail: device enumeration, driver round trips, timeouts. (also: RE2, HarfBuzz) [path: chains-that-may-be-hostile]
- mesen2-065 | Replace a general-purpose hook with a dedicated countdown | A generic instrumentation hook can force an interpreter onto a slower dispatch path for every instruction. [path: yield-from-long-work]
- mesen2-079 | Delay a state toggle that usually reverts right away | If an action flips UI state and the opposite action usually follows within milliseconds (resume, then break again when stepping), wait a short time before applying the change and drop it if it has already…
- mesen2-080 | Keep heavy views mounted and resize them instead of remounting | If a complex control is expensive to create and lay out, toggling it in and out of the visual tree with tabs repeats that cost on every switch.
- mesen2-081 | Give virtualized lists their real height on the first measure | A virtualizing list creates as many rows as fit in the height it is measured with.
- mesen2-116 | Compile out parts of a general library your target never uses | A third-party core written for a superset device runs every channel and feature on every sample.
- mgba-046 | Hot interfaces should return native width; transform at the call site | Rather than multiplying virtual entry points by signedness and width, expose a few functions that return full-width values and do cheap sign extension or masking in the caller.
- mgba-180 | Fold adjustments that cancel out; skip single-use temporaries | In hot functions, remove pairs of `+1`/`-1` that cancel each other, and don't precompute a value that is used only once.
- pcsx2-089 | Precompute derived values at decode time | If a hot loop keeps re-deriving a value from a header field (with a test, a mask or a count), compute it once when the header is decoded and store it beside the header. (also: Embree)
- pcsx2-243 | Measure at thread granularity, not per operation | Timing every operation with `rdtsc` start/stop pairs adds overhead to the hot path. [path: time-spent-in-short-work]
- ppsspp-026 | Gate diagnostics behind a cheap check | Timers, name lookups and log formatting in hot paths cost real time even when their output is discarded. (also: Tantivy)
- ppsspp-064 | Stay in the fast loop for common control-flow events | If an inner loop exits to an outer scheduler to “recalculate” on an event you assumed was rare, measure whether it really is. [path: inner-loop-that-stops-at-events]
- ppsspp-071 | Recognize an idiom and handle it in bulk | If inputs often contain the same recognizable sequence, such as a subroutine that just loads a matrix, check for that exact shape cheaply and run a specialized bulk routine. [path: commands-with-a-common-run]
- ppsspp-076 | Cap expensive optional work per frame and defer the rest | In a real-time loop, spikes hurt more than throughput lost on average. (also: Bevy) [path: uploads-that-come-in-bursts]
- ppsspp-113 | Hysteresis: stop optimizing data that keeps changing | An expensive enhancement step (scaling, compressing, indexing) pays off only if the result is reused.
- ppsspp-136 | Skip per-item teardown when the whole set is discarded | When you destroy everything at once, per-item cleanup that only keeps the remaining items consistent, like unlinking neighbors or fixing references, is wasted. (also: Valkey, Mesa, Faust) [path: delete-all-entries]
- snes9x-015 | Check output quality before replacing floating point with fixed point | Fixed point can be faster on FPU-poor hardware, but each multiply-and-shift loses precision.
