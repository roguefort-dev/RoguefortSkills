# ripgrep — technique cards (52)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### ripgrep-NNN " ripgrep.md

### ripgrep-001 — Search the whole buffer and find record boundaries only around hits
Lens: algorithms · Source: ripgrep
Principle: When records are delimited by a byte and hits are rare, run the matcher across the full buffer instead of once per record. The precondition is that the pattern can be proved, or rewritten, never to match the delimiter, so a hit always lies inside one record.
Why it is faster: Per-record searching pays a delimiter scan plus matcher start-up and shutdown for every record, including the vast majority that do not match. One long scan keeps the matcher in its vectorised inner loop and pays for boundaries per hit. The gain shrinks as the share of matching records grows.
Applies elsewhere: Web / backend: Scan a raw log or NDJSON chunk for the needle first, then cut out and parse only the enclosing record. • Native / systems: Filter delimiter-separated files or memory-mapped tables without building a record index. • Audio / DSP / graphics: Scan a whole sample block for a threshold crossing, then find the enclosing frame only when one occurs. • Embedded: Search a UART receive buffer for a command byte sequence before splitting it into messages.
Watch out: Anchors and look-around see different surroundings than in the per-record version. ripgrep returns to the slow path for text anchors, and commit 805fa32d18 had to disable the fast path for NUL records until the engine's own anchors honoured that delimiter. Measured: with a byte-at-a-time matcher there is nothing to gain (0.8 to 1.0x), and with a literal matcher it runs at 0.5 to 0.9x when every 60-byte line matches.
Seen in ripgrep: 403bb72a4d 2016-03-10 Replaced the read-one-line loop with a regex search over the whole mapped buffer, locating the line only after a hit. • d9ca529356 2018-04-29 The searcher library keeps this as its fast path (`core.rs`), chosen only when the matcher's line terminator equals the searcher's or the terminator is in the set of bytes the pattern cannot match; otherwise it steps line by line. • e2b508de36 2026-11-21 Passed a custom delimiter down to the regex engine, so NUL-separated input takes the whole-buffer path too; this removed the 2023 workaround that forced the per-record path.

### ripgrep-002 — Find candidates with a cheap necessary condition, then verify only those
Lens: algorithms · Source: ripgrep
Principle: If every match must contain one of a few fixed strings, search for those strings and run the full matcher only on the record around each hit. The condition must be necessary (no false negatives); false positives merely cost a verification.
Why it is faster: Multi-substring search runs in vector registers over many bytes at a time, while a general automaton advances byte by byte. Restricting the verification to one short record also bounds its cost. The trade-off is wasted work when the cheap condition fires often.
Applies elsewhere: Web / backend: Check a request body for a required token before running a full parser or validation rule set. • Native / systems: Test a bloom filter, tag byte or minimum key before the exact comparison. • Audio / DSP / graphics: Use bounding spheres or a coarse energy measure before exact intersection or pitch detection. • Embedded: Compare a cheap address or length field before computing a frame checksum.
Watch out: One wrong extraction rule silently drops results. Test the filtered path against the unfiltered one on generated patterns, and drop the filter if it fires on most records. Measured at 0.7 to 0.9x when every line matches.
Seen in ripgrep: 2a2b1506d4 2016-09-21 Used the pattern with its Unicode word boundaries removed as the candidate finder, then verified with the full pattern, because the boundary assertions made the engine very slow on non-ASCII text. • d9ca529356 2018-04-29 The matcher interface distinguishes a confirmed hit from a candidate hit, so the searcher verifies only when needed. • ca740d9ace 2023-06-21 New extractor for literals inside a pattern, not just at its ends: for a pattern shaped like whitespace, name, whitespace it searches for the names and verifies the line. • 9d738ad0c0 2024-09-08 Fixed an extraction that was not a necessary condition and so lost matches: when two literal sets are merged, the result may be treated as a prefix only if both were.

### ripgrep-003 — Score the possible prefilters and refuse the poor ones
Lens: algorithms · Source: ripgrep
Principle: A compound condition usually offers several necessary sub-conditions. Rank them by expected selectivity and cost, pick one, and use none when even the best is likely to fire constantly.
Why it is faster: A prefilter's benefit is the distance skipped between hits. Longer needles and fewer alternatives give longer skips; a single common byte stops the scan every few bytes, so the filter adds restart overhead without removing work. Limits on set size also keep extraction itself bounded.
Applies elsewhere: Web / backend: Drive a multi-condition query from its most selective index, and skip the index when it would return most rows. • Native / systems: Pick the rarest byte or n-gram of a key as the scan target. • Audio / DSP / graphics: Test the culling plane that rejects most objects first. • Embedded: Match on the least common header byte rather than a preamble value that also fills idle time.
Watch out: Frequency tables encode assumptions about the data; binary or non-English input can invert them. Keep a way to print the chosen filter so a bad choice can be diagnosed.
Seen in ripgrep: 6a8051b258 2016-09-25 Stopped combining literals across repetitions, where the resulting set was no longer guaranteed to appear. • ad97e9c93f 2020-02-16 Extraction continues past a repeated element, so ` +Sherlock Holmes +` yields the name with its spaces rather than a single space. • e772a95b58 2020-03-15 Refuses literals that are only whitespace, since they match almost everywhere. • ca740d9ace 2023-06-21 The replacement extractor compares sets from different parts of the pattern, prefers finite sets with longer minimum length, treats empty or very frequent single bytes as poison, and caps class size, repeat count, literal length and set size.

### ripgrep-005 — Analyse the core expression before wrapping it in generic decoration
Lens: algorithms · Source: ripgrep
Principle: When options are implemented by wrapping a user's expression, run analysis that drives optimisation on the unwrapped core, or teach it to see through the wrapper. Constraints that only narrow the result can be ignored when deriving a necessary condition.
Why it is faster: A wrapper such as a boundary assertion hides simple structure (a plain string) behind something the analyser treats as opaque, so the program drops from substring search to a general engine. Looking at the core restores the fast path; the wrapper is still enforced in the verification.
Applies elsewhere: Web / backend: Choose the query plan from the user's predicate before tenant and permission clauses are appended, then apply those as residual filters. • Native / systems: Constant-fold and specialise a kernel before adding instrumentation wrappers. • Audio / DSP / graphics: Detect an identity or pure-gain node before wrapping it in bypass and smoothing logic. • Embedded: Recognise a constant register write before the generic access-checking layer hides it.
Watch out: Only constraints that narrow the set may be ignored. Decoration that can add matches, such as case folding, must be part of the analysis.
Seen in ripgrep: 9f15e3b671 2019-04-05 Fixed a slowdown in whole-word mode by deciding on literals before the boundary wrapper was added. • 6a0e0147e0 2020-02-16 Improved literal detection for whole-word searches by using the pattern's prefixes and suffixes.

### ripgrep-006 — Get the overall bounds cheaply and ask for sub-parts only when ambiguous
Lens: algorithms · Source: ripgrep
Principle: Extracting inner groups is far more expensive than finding a match. If the inner part can usually be computed from the outer bounds, do the cheap search and arithmetic, falling back to the full extraction in ambiguous cases.
Why it is faster: Reporting sub-group positions forces an engine off its table-driven automaton onto one that tracks position sets per state. The arithmetic costs a few instructions. Correctness rests on detecting the ambiguous cases exactly.
Applies elsewhere: Web / backend: Match a route with a combined automaton first and extract parameters only for the winning route. • Native / systems: Locate a field with a byte scan and parse its inner structure on demand. • Audio / DSP / graphics: Compute the bounding interval of a note, then its internal envelope only if it is displayed. • Embedded: Verify a frame by length and header before decoding individual fields.
Watch out: The trimmed character may be more than one byte in a variable-width encoding, and multi-line anchors add further ambiguous cases. If the engine can express the constraint natively, that is simpler and safer.
Seen in ripgrep: cd8ec38a68 2020-02-16 Added a fast path to whole-word search that finds with the plain engine, trims the surrounding separators and confirms with an anchored match, falling back to capture groups. • 341a19e0d0 2023-07-31 Corrected it: when the candidate touches either end of the text, the fast path must give up, since no separator may have been consumed. • 9626f16757 2023-10-09 Deleted the module once the regex engine gained half word-boundary assertions, which express the rule without groups or trimming.

### ripgrep-007 — Compute an inverted selection as the gaps between hits
Lens: algorithms · Source: ripgrep · Also: CRoaring
Principle: To return everything that does not match, keep the fast search for things that do match and emit the ranges in between as whole runs.
Why it is faster: Testing each record for non-match gives up the skip-ahead search. With gaps, the matcher still jumps from hit to hit and untouched runs are described by two offsets. Output remains proportional to the number of emitted records.
Applies elsewhere: Web / backend: Answer an exclusion query by complementing a sorted id list. • Native / systems: Free memory between live ranges in runs during a sweep. • Audio / DSP / graphics: Find silent stretches as gaps between detected events. • Embedded: Erase flash in runs between pages that must be kept.
Watch out: If most records match, gaps are tiny and the bookkeeping dominates. Limits, context and early exit each need separate handling in the inverted path. Measured at 0.5 to 0.9x when every 60-byte line matches. The complement of n sorted points has at most n + 1 intervals, so its size is known before starting.
Seen in ripgrep: d9ca529356 2018-04-29 The fast inverted search in `core.rs` finds the next matching line and reports the run of lines before it. • 991405e86e 2026-11-12 Fixed the early-stop handling of that path, which could go on to report the rest of the input when a match limit was combined with context. • Also seen in CRoaring (croaring-014): 17e8a2dc23 2026-10-14 Negating a sparse list gives a run container when its runs, at most one more than its values, take less room than a bitmap. • 72d9ab0fd4 2026-10-15 Writes the gaps in one pass. Flipping 100M values at 1% density went from 4.1 to 0.8 ms, against 1.3 ms with bitmaps. • f66cb928d7 2026-10-15 Applied the same routine to flips that cover whole chunks.

### ripgrep-008 — Remove duplicate rules before building the matcher
Lens: algorithms · Source: ripgrep
Principle: If results do not reveal which rule matched, duplicates add only cost. Drop them with a hash set at the edge, on their textual form, before compilation.
Why it is faster: Compile time, automaton size and cache pressure grow with rule count. The set costs one hash per rule and preserves first-seen order.
Applies elsewhere: Web / backend: Deduplicate ids before building an IN clause or batching lookups. • Native / systems: Merge identical filter or firewall rules before compiling a classifier. • Audio / DSP / graphics: Merge identical materials or pipeline states before building draw lists. • Embedded: Collapse repeated interrupt-mask or address-filter entries at configuration time.
Watch out: Not valid when the caller needs the index of the matching rule or counts per rule; then map duplicates to a list of indices.
Seen in ripgrep: 88524a2b52 2023-09-30 Deduplicated patterns by their concrete syntax, so generated pattern lists with many repeats no longer cost extra.

### ripgrep-009 — Hand trivially simple input straight to the specialised structure
Lens: algorithms · Source: ripgrep
Principle: When input needs none of a general language's features, build the specialised structure directly instead of printing it as source text and parsing it back.
Why it is faster: Escaping, joining, parsing, simplifying and planning are linear passes with heavy constants and allocation. With a dictionary of literals they dominate run time, although the final algorithm is the same multi-string search.
Applies elsewhere: Web / backend: Route exact-path endpoints through a hash map rather than the pattern router. • Native / systems: Execute primary-key lookups without the general query planner. • Audio / DSP / graphics: Copy or scale directly when a graph contains only a gain node. • Embedded: Handle the few fixed commands by direct dispatch before invoking the script interpreter.
Watch out: The test for simplicity must account for escapes and modes. Prefer producing the general form's own intermediate tree over a parallel engine, so later stages remain shared.
Seen in ripgrep: 09108b7fda 2019-04-07 Skipped regex construction, and in fixed-string mode even parsing, for dictionaries above 100,000 literals: roughly 10x by the message. That version went directly to a multi-string automaton. • adb9332f52 2019-08-01 Fixed the bypass treating escape sequences as literal text; patterns containing an escape now take the general route.

### ripgrep-010 — Sort rules by shape and match each class with its cheapest structure
Lens: algorithms · Source: ripgrep · Also: mold
Principle: Large pattern sets are mostly simple: exact names, extensions, fixed prefixes or suffixes. Classify every rule at build time and leave only the remainder to the general engine, preserving original indices.
Why it is faster: Exact and extension rules collapse into one hash lookup regardless of count, and fixed affixes into one multi-string scan. The general automaton shrinks to the irregular rules, which reduces both compile time and per-item matching. Overhead is one probe per non-empty class.
Applies elsewhere: Web / backend: Split routes into exact, prefix and pattern tables. • Native / systems: Classify packet-filter rules by exact tuple before longest-prefix match. • Audio / DSP / graphics: Batch draw calls by material type before the generic path. • Embedded: Dispatch common CAN identifiers through a table and masks for the rest.
Watch out: Precedence must survive bucketing: hits have to be merged back in rule order. For a handful of rules, a linear scan may win. Measured: at 4 rules a linear scan with shape-specific tests was 1.5 to 2.7x faster; at 400 rules the buckets won clearly.
Seen in ripgrep: 0e46171e3b 2016-09-15 Reworked glob sets into buckets: hash lookups for extensions, literal names and base names, multi-string search for affixes, regexes last. • b9d5f22a4d 2016-09-30 Interim measure for very large ignore files, using individual regexes because one huge combined set performed badly. • e96d93034a 2016-10-10 Finished it as separate strategy types, including one that looks up the extension first and then runs only the regexes requiring it. • Also seen in mold (mold-022): 3699cc68e2 2026-07-15 Split version-script patterns into match-all, exact, prefix and suffix classes in front of the general matcher. • 8fa6fc86d3 2025-06-05 Rejected names by the literal suffix first and searched for the literal that follows a star. • 990b0daae2 2024-04-28 Stopped the automaton early when all patterns are anchored at the start. • 0a59e34909 2026-07-31 Matched tokens with simple backtracking to the last star and shrank trie nodes from 1,040 to 24 bytes; the pass went from 0.503 s to 0.179 s and the link from 3.626 s to 3.285 s.

### ripgrep-011 — Use the any-match form when identity of the match is irrelevant
Lens: algorithms · Source: ripgrep · Also: Embree
Principle: Determining which rules match requires tracking all of them to the end; determining whether any matches can stop at the first. Use the yes/no form when it suffices, or as a gate ahead of the full form when hits are rare.
Why it is faster: A combined automaton can report on the first accepting state and forget the rest, so state sets stay smaller and scans end early. As a gate it adds a second pass only on hits.
Applies elsewhere: Web / backend: Use an existence query instead of a count. • Native / systems: Check a combined event mask before looking up individual handlers. • Audio / DSP / graphics: Use an any-hit ray for shadows and closest-hit only for shading. • Embedded: Test the interrupt status word against zero before decoding bits.
Watch out: With frequent hits the gate is pure overhead. Later glob-set versions replaced the general gate with bucketing by shape. In a tree search it can also drop the visiting order and the stored distances, which measured about equal and is simpler.
Seen in ripgrep: 065c449980 2016-08-27 Placed one alternation of all globs ahead of the which-one-matched set when filtering paths. • 2b943eda47 2016-09-11 File-type filtering needs only a yes or no, so it uses a single alternation, described as a lot faster. • Also seen in Embree (embree-002): e8aa112afa 2017-09-29 Took the distance sorting out of the packet kernel for occlusion queries; the message says this improves it significantly. • 7502c34550 2017-09-05 Stopped asking further acceleration structures once the occlusion query was answered; d29f6463fc did the same in the other entry points. • 4c481d54e0 2016-07-07 Added a separate fast path for coherent occlusion queries in ray streams.

### ripgrep-012 — Match against the shortest field that decides the answer
Lens: algorithms · Source: ripgrep
Principle: Prove at build time that a rule depends only on one component of a key, for example the final path segment, then compile and run it against that component alone.
Why it is faster: The scan covers a dozen bytes instead of the entire path, and the leading any-prefix part of the pattern vanishes, giving a smaller automaton that compiles faster. The proof is that the pattern can never match the separator.
Applies elsewhere: Web / backend: Match host rules against the host header alone, not a rebuilt URL. • Native / systems: Compare a key's distinguishing suffix once the shared prefix is known. • Audio / DSP / graphics: Test collisions in one axis when objects move on rails. • Embedded: Filter on the message-id field rather than the full frame.
Watch out: A character class that includes the separator breaks the proof. Also define how empty components, such as a trailing slash, behave.
Seen in ripgrep: 0d14c74e63 2016-09-16 Tested base-name-only patterns against just the base name. • d19650f4fc 2026-10-15 Restored this for filename-only regexes: building a set of Python ignore rules is about 23% faster and warm replay over one path set improves 4–9%. One parallel walk in the default build was 3.7% slower.

### ripgrep-013 — Scan only the window that the longest key can reach
Lens: algorithms · Source: ripgrep
Principle: For anchored prefix or suffix rules, a match lies within the first or last L bytes, L being the longest key. Slice the input to that window before scanning.
Why it is faster: The scan becomes constant instead of proportional to input length, and hits elsewhere that would fail the anchor test are never produced.
Applies elsewhere: Web / backend: Check allowed file endings on the last few characters of a long URL. • Native / systems: Search for an end-of-archive record within its maximum distance from the end. • Audio / DSP / graphics: Search for a loop point only within the longest allowed crossfade. • Embedded: Look for a sync word only within one maximum frame length.
Watch out: Update the maximum on every insertion. One extremely long key removes the benefit for all.
Seen in ripgrep: e96d93034a 2016-10-10 The prefix and suffix strategies store the longest literal and scan only that much of the path.

### ripgrep-014 — Produce sorted output by ordering siblings during traversal
Lens: algorithms · Source: ripgrep
Principle: For a hierarchical key, visiting each node's children in order yields a globally ordered stream. Collect and sort everything only for orders that the hierarchy does not support.
Why it is faster: Sorting small sibling groups costs less than sorting all items, needs memory for one path of directories rather than all, and lets the first result appear at once.
Applies elsewhere: Web / backend: Use a composite index order to stream sorted pages. • Native / systems: Merge already ordered partitions rather than sorting the union. • Audio / DSP / graphics: Traverse a spatial tree front to back instead of sorting all objects by depth. • Embedded: Insert records in key order so that output needs no sort buffer.
Watch out: Component order differs from plain string order, since the separator sorts between other characters. Compare by components in both paths.
Seen in ripgrep: 40e310a9f9 2018-08-25 Added sorting by path or time stamp. Path order is produced inside the traversal, and sorting disables parallelism. • 082245dadb 2023-10-16 The rewritten option handling streams ascending path order straight from the traversal and collects everything first when ordering by time stamp (`flags/hiargs.rs`).

### ripgrep-015 — Take the streaming path when the request provably does not need the whole input
Lens: laziness · Source: ripgrep
Principle: A general mode may require all data in memory, yet most concrete requests in that mode do not use the generality. Analyse the request, and use the incremental path when the result is provably the same.
Why it is faster: Whole-input processing costs memory proportional to file size, page faults and no early exit. The incremental path keeps a small buffer in cache. The proof is a small static check, for example that the set of bytes the pattern can match excludes the record delimiter.
Applies elsewhere: Web / backend: Stream a response unless the transformation really needs the full document, such as a sort. • Native / systems: Use an external merge or window operator when the frame is bounded. • Audio / DSP / graphics: Render in blocks when no effect in the chain has unbounded look-ahead. • Embedded: Verify and flash an image page by page unless its format needs random access.
Watch out: The analysis must be conservative: classes, negations and anchors can include the delimiter implicitly. When unsure, answer that it may match.
Seen in ripgrep: d9ca529356 2018-04-29 The searcher computes whether multi-line handling is really needed for this matcher, using a 256-entry set of bytes the pattern can never match (`non_matching.rs`). The FAQ times the same 42-letter-word search at 1.783 s in default mode and 1.803 s with multi-line enabled.

### ripgrep-016 — Defer position counters until a result needs them
Lens: laziness · Source: ripgrep
Principle: If line or record numbers are shown only for hits, remember how far you have counted and count the skipped stretch when a hit is reported.
Why it is faster: Counting in bulk over a long range uses a vectorised population count, while incrementing per record ties the count to record-by-record stepping. Nothing after the last hit need be counted at all.
Applies elsewhere: Web / backend: Compute row numbers or offsets for the returned page only. • Native / systems: Resolve a byte offset to line and column only when an error message is printed. • Audio / DSP / graphics: Derive bar and beat numbers from the sample position when drawing, not per sample. • Embedded: Keep a free-running tick and convert it to a calendar time only for logging.
Watch out: When a buffer is recycled, the uncounted part must be counted before it is discarded. Measured at 0.4 to 0.6x when every line matches.
Seen in ripgrep: d9ca529356 2018-04-29 The search core keeps the offset of the last counted line and counts terminators only up to the line being reported (`core.rs`). The README reports 1.042 s without and 1.664 s with line numbers for one search over a 13 GB file.

### ripgrep-017 — Classify input from a prefix and from the parts you touch anyway
Lens: laziness · Source: ripgrep
Principle: When a whole-file property only decides how to treat a file, check a bounded prefix plus the regions that are about to be used, rather than scanning everything first.
Why it is faster: A full pre-scan reads every byte once more, and pages in data that a sparse search would skip. A fixed prefix is constant cost and catches most cases; checking the used regions keeps bad data out of the output.
Applies elsewhere: Web / backend: Sniff content type from the first kilobytes of an upload. • Native / systems: Choose a compression mode from a sample block. • Audio / DSP / graphics: Detect silence or channel layout from the first frames, and re-check at edits. • Embedded: Identify an attached device by its first response, not a full capability dump.
Watch out: Different read paths may then classify the same file differently. Document this, and scan fully where the property is a safety requirement.
Seen in ripgrep: d9ca529356 2018-04-29 For memory-mapped and in-memory input, binary detection covers the first buffer-sized prefix and then matched and context lines (`glue.rs`); the streaming path checks each newly read block exactly once.

### ripgrep-019 — Decide once whether fine-grained results are needed, and skip that pass otherwise
Lens: laziness · Source: ripgrep · Also: esbuild
Principle: A coarse pass finds the record and a second pass finds details inside it. Compute from the configuration, up front, whether any feature uses the details, and select a simple path if not.
Why it is faster: The second pass repeats matching on every hit, so it doubles work exactly where hits are frequent. The configuration test is done once per search instead of once per record or feature.
Applies elsewhere: Web / backend: Skip total-count or facet queries when the client did not ask for them. • Native / systems: Compute only min and max in a scan when the histogram is not requested. • Audio / DSP / graphics: Skip tangent or contact-point generation if no shader or listener uses it. • Embedded: Read the status byte only, unless diagnostics are enabled.
Watch out: Every new feature that uses details must update the predicate. Keep it in one function with a test per feature.
Seen in ripgrep: 004bb35694 2018-06-23 Avoided the second search unless a feature requires match positions: a 2x improvement for searches reporting many matches, per the message. • Also seen in esbuild (esbuild-016): 08618257b1 2021-03-06 Skips the hash if the template has no hash field. • baabf7e6a3 2021-03-26 Extends the early exit to entry-point chunks, "to improve performance in the common one-file case". • f0d8fdda9b 2022-12-04 Skips generating the source-map chunk when source maps are disabled; the commit gives 66ms to 52ms, about 25% faster.

### ripgrep-022 — Retain just the history that later output can still ask for
Lens: amortization · Source: ripgrep
Principle: In a sliding-window stream, separate look-back needs from look-ahead needs. Only look-back must stay in the buffer; look-ahead can be a counter that runs across refills.
Why it is faster: Retained data is rescanned and moved at every refill. When refills are small and the retained window is large, total work approaches refills times window. Dropping the unneeded side restores work proportional to the input.
Applies elsewhere: Web / backend: Keep the deduplication window, not the full session history, in a stream processor. • Native / systems: Trim a decompressor's history to the format's maximum distance. • Audio / DSP / graphics: Keep only the filter's past taps; future samples arrive with the next block. • Embedded: Size a ring buffer for the pre-trigger samples and count the post-trigger ones.
Watch out: Do not mask the retention cost by blocking for fuller reads: process whatever one read returned, or interactive producers stall.
Seen in ripgrep: d4b77a8d89 2025-10-14 Looked back by the before-context only. Reading standard input with 999,999 lines of after-context went from 6.658 s to 2.005 s, and peak memory from 51 MB to 30 MB. • 8c6595c215 2025-10-14 A companion change looped on reads until the buffer was full, to amortise short pipe reads. • d47663b1b4 2025-10-19 Reverted that companion: waiting for a full buffer delays output in line-buffered pipelines, and the retention fix alone cured the slowdown.

### ripgrep-023 — Build expensive immutable state once and clone handles to workers
Lens: amortization · Source: ripgrep · Also: Tantivy, Polars, Envoy
Principle: Separate a compiled object into a shared immutable part and small mutable scratch. Construct it once, then give every worker a cheap handle plus its own scratch.
Why it is faster: Compilation is repeated per worker or per file otherwise, and it can exceed the work on a small file. Private scratch avoids locking, and keeping it across items reuses warm, grown buffers.
Applies elsewhere: Web / backend: Create HTTP clients, validators and templates at start-up and share them. • Native / systems: Share a read-only index among threads and keep cursors thread-local. • Audio / DSP / graphics: Share FFT plans and sample data among voices with per-voice state. • Embedded: Put constant tables in flash and reuse one static work buffer.
Watch out: Reused buffers retain their high-water capacity and stale content. Reset lengths on each use, and check that no hidden lock guards the shared part. If patterns arrive at run time, keep compiled ones in a small bounded least-recently-used cache keyed by the pattern text.
Seen in ripgrep: c809679cf2 2016-08-28 Gave each worker its own input and output buffer, which need no synchronisation. • 9948e0ca07 2016-09-06 Created the searcher once instead of once per worker. • d9ca529356 2018-04-29 Kept decode, line and whole-file buffers inside the reusable searcher object (`searcher/mod.rs`). • Also seen in Tantivy (tantivy-044): c1635c13f6 2019-08-22 The regex query stores a compiled automaton, which users can share across fields and queries. • b9125aad55 2026-09-28 Phrase queries with regular expressions had compiled every pattern again for each segment, at a cost of milliseconds to tens of milliseconds for wide patterns. They now compile once for each query weight. • 1d294ea6dc 2026-09-29 Keeps the compiled form in the query itself, created on first use and shared by clones. The changelog reports up to 9x for the two changes together. • Also seen in Polars (polars-039): 260d4f9f32 2025-03-26 Regex compilation goes through one LRU cache of 32 entries, and fixed patterns are compiled on first use. • d382f277f7 2026-09-21 A regex pushed down into the Parquet reader is fetched as a thread-local copy, because, per the code comment, a shared regex pools its scratch cache behind a mutex for all but the owning thread. • Also seen in Envoy (envoy-124): 95dfc516d9 2019-11-25 and f2e7c973d4 2019-12-13 One copy of an RDS config per resource name, shared across listeners, with a shared init target. • c676c00bbd 2021-02-12 Strict-DNS resolve targets hold a `const&` into one owned load assignment instead of a by-value copy containing every endpoint.

### ripgrep-024 — Derive an item's key parts once and hand the bundle to every matcher
Lens: amortization · Source: ripgrep
Principle: When many matchers inspect the same item, compute normalised path, base name and extension a single time into a small struct, and let each borrow the field it needs.
Why it is faster: The derivation cost is multiplied by matcher count otherwise, including possible allocation for normalisation. Borrowed slices keep the bundle allocation-free in the usual case.
Applies elsewhere: Web / backend: Parse cookies, URL and authentication once into a request context. • Native / systems: Extract the packet tuple once for all classifier stages. • Audio / DSP / graphics: Compute a block's peak and energy once for every meter and gate. • Embedded: Decode a frame header into a struct before running the handlers.
Watch out: Do not eagerly compute parts that few matchers use; make expensive ones lazy.
Seen in ripgrep: e96d93034a 2016-10-10 Introduced a candidate object with path, base name and extension prepared, reusable across glob sets. • 254b8b67bb 2019-04-05 Trimmed branches from the base-name helper that feeds it.

### ripgrep-025 — Spend a larger, bounded budget on full tables for hot automata
Lens: caching · Source: ripgrep
Principle: Give a table-driven engine enough memory to build its complete table for moderately sized inputs, or enough cache for lazily built states. Keep a hard limit and a fallback for the rest.
Why it is faster: With all states built ahead, matching is one table lookup per byte and self-looping states can be skipped with a vector scan. A lazy cache that is too small discards and rebuilds states until the engine falls back to a slower algorithm. The cost is build time and table memory.
Applies elsewhere: Web / backend: Raise prepared-statement or template cache limits until eviction stops during normal traffic. • Native / systems: Precompute perfect-hash or transition tables for protocol grammars at build time. • Audio / DSP / graphics: Precompute wavetables or filter tables for commonly used settings. • Embedded: Store generated transition tables in flash when RAM is scarce.
Watch out: Large tables overflow data caches, and short-lived processes may never recover the build time. Measure small inputs as well.
Seen in ripgrep: 04dde9a4eb 2023-06-20 Raised the limits for fully compiled automata; the message cites `(?-u)^\w{30,}$` as gaining from accelerated states. The FAQ likewise advises raising the lazy cache limit when a large pattern file causes a dramatic slowdown.

### ripgrep-026 — Keep the attributes that enumeration already returned
Lens: caching · Source: ripgrep
Principle: When an enumeration interface delivers metadata along with names, store it on the item instead of querying it again later.
Why it is faster: The data has been copied to user space already, so retaining it costs some bytes per item, while a later query repeats path lookup and a kernel transition for each.
Applies elsewhere: Web / backend: Use the size and timestamp in an object listing rather than a request per object. • Native / systems: Carry the row version or hash from the index scan to the fetch. • Audio / DSP / graphics: Reuse bounds computed during import instead of recomputing on load. • Embedded: Keep signal strength delivered with a received packet rather than polling it.
Watch out: The attributes are a snapshot, and may describe a link instead of its target. A 2017 change that kept directory handles open longer for loop checks was partly undone (5714dbde09), since it left a massive number open at once: cache values, not scarce resources.
Seen in ripgrep: d65966efbc 2018-02-20 Fixed a Windows regression that added a stat for every directory entry; the entry now carries the metadata that enumeration returned.

### ripgrep-027 — Summarise a chain of ancestors in one inherited flag
Lens: caching · Source: ripgrep
Principle: When each query walks a hierarchy that usually holds nothing relevant, compute at node creation whether any ancestor contributes, and skip the walk and its preparation if none does.
Why it is faster: A chain walk is a series of dependent loads, and preparing for it (here, building an absolute path) allocates. The flag is one OR at build time and one predictable branch per query.
Applies elsewhere: Web / backend: Mark route subtrees that have no middleware. • Native / systems: Keep a subtree-has-triggers or has-locks bit in a tree node. • Audio / DSP / graphics: Mark scene branches that contain no animated or lit nodes. • Embedded: Keep a pending-any bit over a group of event queues.
Watch out: The flag must be maintained if ancestors can change later. Here nodes are immutable once built, which makes it safe.
Seen in ripgrep: f5c85827ce 2016-09-15 Early version of the idea: does not traverse the directory stack when ignore rules are disabled. • 2d4fa85141 2026-10-23 Skips path construction and matching for parents without rules: warm incremental matching improved 13.4% with about half the allocations, and walks by 1–4%; one cached control case was 3.3% slower.

### ripgrep-028 — Key a cache on raw bytes and look up the immediate parent first
Lens: caching · Source: ripgrep
Principle: If keys are stored in one canonical spelling, hash their bytes directly rather than through a normalising hash. Probe for the closest ancestor with a simple backward scan, falling back to the full component walk on a miss.
Why it is faster: Component-aware hashing parses the path on every lookup. Scanning back to the last separator and hashing a flat slice is far less work, and most queries have a cached parent. Unusual spellings merely miss and take the slow, correct route.
Applies elsewhere: Web / backend: Cache by the exact raw URL first, and canonicalise only on a miss. • Native / systems: Compare interned pointers before falling back to string comparison. • Audio / DSP / graphics: Key a glyph cache on the packed style bits instead of a font object. • Embedded: Look up the last-used register bank before searching the table.
Watch out: Correct only if a non-canonical key can never equal a different entry's canonical key. Test alternative spellings.
Seen in ripgrep: b621e65b4f 2026-07-10 Introduced the incremental checker that caches one matcher per directory, so a single path can be tested without walking the tree. • 6892bc2b7e 2026-10-23 Moved to byte keys with direct parent lookup: warm replay improved 12–13% and 15–18% on two path sets and ignored-parent checks by about 68%; paths containing an internal dot component were 0.5–2.2% slower.

### ripgrep-029 — Hold cache entries weakly when they can point back to the cache
Lens: caching · Source: ripgrep
Principle: If cached objects own a reference to the cache that stores them, let the cache store weak references and rebuild on a dead entry.
Why it is faster: Strong references in both directions form a cycle that is never freed, so memory grows with each traversal in a long-lived process. Weak entries share work while a user is alive and vanish afterwards.
Applies elsewhere: Web / backend: Avoid leaking per-request objects through module-level maps. • Native / systems: Let an interning table hold weak handles to its strings. • Audio / DSP / graphics: Let a texture cache track resources without keeping them alive. • Embedded: Use generation-counted handles into a static pool for the same purpose.
Watch out: If nobody else holds the object between uses, a weak cache never hits. Dead entries still occupy the map until they are replaced.
Seen in ripgrep: b9c774937f 2023-12-20 Broke a reference cycle in the shared map of compiled parent matchers by storing weak references.

### ripgrep-030 — Use the bulk search for distant hits and a plain loop inside a run
Lens: branching-fast-paths · Source: ripgrep
Principle: When targets cluster, call the vectorised search only to reach the next cluster, then step byte by byte while adjacent elements also match.
Why it is faster: A bulk search has set-up cost that pays off over distance, not when the next hit is one byte away. A tight scalar loop handles the run with a well-predicted branch.
Applies elsewhere: Web / backend: Escape text by jumping to the next special character, then handling consecutive ones in place. • Native / systems: Walk bitmap words with a zero-skip, then handle set bits within a word. • Audio / DSP / graphics: Skip silent blocks quickly and process active stretches sample by sample. • Embedded: Skip erased flash words in bulk, then parse records individually.
Watch out: If targets are isolated, the inner loop only adds a failed comparison per hit. Check the run-length distribution first. Measured: for replacing bytes with AVX2, a plain vectorised loop was faster at every size that fits in cache (1.7x and more). The bulk search won only on sparse data larger than the cache (1.6x at 64 MB).
Seen in ripgrep: d9ca529356 2018-04-29 The line buffer replaces NUL bytes this way, since binary files contain long NUL runs (`line_buffer.rs`). • f7ff34fdf9 2023-10-08 Simplified the routine. The message says the rewrite was not believed to be faster, only more readable.

### ripgrep-031 — Reject impossible lengths with a bitmask before hashing
Lens: branching-fast-paths · Source: ripgrep
Principle: Record the set of key lengths, modulo the word size, in one integer at build time. At lookup, test the bit for the query's length before computing its hash.
Why it is faster: The length is already known, so the test is a shift and an AND, while hashing touches every byte. In small tables most queries have a length that no key shares.
Applies elsewhere: Web / backend: Skip header-name lookups whose length matches no known header. • Native / systems: Guard keyword recognition in a lexer by token length. • Audio / DSP / graphics: Reject parameter names by length before string comparison in automation lookups. • Embedded: Validate a command by length before computing its checksum.
Watch out: With keys of many lengths the mask fills up and the test never rejects. Removing keys requires a rebuild, since bits are shared. Measured: 4.2x with few key lengths, no gain once the mask is full or all lengths are equal.
Seen in ripgrep: 1752fb78f1 2026-10-23 Added the mask to literal glob tables: warm replay of real path sets improved 9–14% and serial walks of one tree 3.6–5.1%, while one parallel walk was 3.5% slower and building one rule went from 379 to 387 ns.

### ripgrep-033 — Format integers backwards into a fixed stack buffer
Lens: cpu-microopt · Source: ripgrep · Also: Folly, fmt
Principle: The decimal length of a bounded integer is bounded, so a small stack array suffices. Fill it from the last position and return the used slice.
Why it is faster: Digits emerge least significant first, so filling backwards needs neither a reversal nor a digit count. It bypasses generic formatting machinery and heap allocation, which matters when a number is printed on every line.
Applies elsewhere: Web / backend: Serialise numeric ids in a hot JSON encoder. • Native / systems: Write timestamps and counters in a logger without the format machinery. • Audio / DSP / graphics: Update on-screen numeric meters without allocating on the UI thread. • Embedded: Print integers over a UART without linking the full formatted-print library.
Watch out: Size the buffer for the full type range and handle zero with a do-while shape. Signed values need the sign and the minimum value treated separately. Do not reserve for a single number; the append already knows the exact length.
Seen in ripgrep: 1659fb9b43 2023-09-30 Hand-rolled the decimal formatting for line numbers, columns and offsets in the printer. • Also seen in Folly (folly-110): d51ca1761c 2016-06-23 Appended by pointer and length rather than by an iterator pair; one 64-bit test went from 228 to 211 ns. • 27d52d0f1a 2026-11-16 Skipped the reserve for single numbers, because it counted digits that formatting counts again. • Also seen in fmt (fmt-001): 65d47e5e09 2013-09-09 Added a stand-alone integer formatter whose object holds the buffer and exposes the position of the first character. • 58fcf0c0da 2015-08-05 Simplified the writer to a single pointer that is decremented before each store. • 1f8f5450b5 2020-06-14 Made the digit writer return both ends, so that a caller with an oversized buffer does not need the exact count.

### ripgrep-034 — Compile out result details nobody reads
Lens: compiler-build · Source: ripgrep · Also: RE2, Tantivy
Principle: Generated patterns, queries or shaders often request details by default. Use the form that asks only for what is consumed, such as non-capturing groups when just yes or no is needed.
Why it is faster: Each capture slot adds instructions to the compiled program and state to copy during matching. Removing them shrinks the program, its caches and compile time without changing which inputs match.
Applies elsewhere: Web / backend: Select named columns rather than every column in generated queries. • Native / systems: Build parsers in recognise-only mode when no tree is needed. • Audio / DSP / graphics: Strip unused varyings and render targets from generated shaders. • Embedded: Disable unused status and timestamp fields in a DMA descriptor or trace stream.
Watch out: Back-references and replacement templates number the groups, so changing the kind of a group renumbers the rest.
Seen in ripgrep: 7227e94ce5 2023-08-04 Switched the glob-to-regex translation to non-capturing groups; the message reports memory reduced by about half in the linked regex issue. • Also seen in RE2 (re2-054): 3ebe734 2017-10-11 Turns on the "never capture" option for all pattern sets, which can only report ids; the comment notes that this might unblock some optimisations. • Also seen in Tantivy (tantivy-061): 8909d72832 2026-12-18 Rewrites capture groups that are never referenced into groups without capture before compilation, and renumbers the remaining ones. The comment names the per-group tracking and the size of the location buffers as the reason.

### ripgrep-035 — Use dynamic dispatch where calls are already batched
Lens: compiler-build · Source: ripgrep · Also: Cap'n Proto, Polars
Principle: Specialise generic code on types used in the inner loop, and erase the types that are touched once per block. The precondition is that the erased call moves a whole buffer.
Why it is faster: Every type combination generates another copy of the full loop, costing compile time and instruction cache. One indirect call per tens of kilobytes is unmeasurable, whereas per-byte or per-record indirection would block inlining.
Applies elsewhere: Web / backend: Keep middleware interfaces dynamic but pass batches of rows through them. • Native / systems: Specialise kernels on element type, and pass allocators or streams as interfaces. • Audio / DSP / graphics: Use virtual process(block) between plugins, with templated inner loops. • Embedded: Share one protocol core across transports through a function pointer that sends a full frame.
Watch out: It holds only while the call stays batched. A later change to unbuffered single-byte reads would put the indirect call on the hot path. In a search tree, let one indirect call search a whole node, with the key comparison inlined inside it. Cutting a function that is generic over two types makes instances grow with the sum of the type counts, not the product.
Seen in ripgrep: 96fbf60f42 2026-11-21 Erased the reader type behind a trait object in the generic search entry point, because reads happen once per buffer fill and so amortise the virtual call. • Also seen in Cap'n Proto (capnp-026): 8707e73193 2018-04-29 The B-tree implementation is not a template; it receives a search-key object with a virtual method that searches one whole node, so there is one virtual call per level instead of one per comparison. • Also seen in Polars (polars-068): 18611065d9 2026-10-22 The as-of join with group keys separated the key type from the time type through a probe callback that fills batches of 512, to reduce binary size. • 60d831f7cc 2026-11-20 Column comparisons run through one non-generic function that receives the operation as a function pointer. • a8ee26834e 2026-11-20 The SQL lambda resolver visits the tree through dynamic dispatch, and a generic public function is a thin shell around a non-generic one.

### ripgrep-036 — Keep cold set-up code out of the hot function and inline only tiny accessors
Lens: compiler-build · Source: ripgrep · Also: Tantivy
Principle: Mark rare or once-per-file code as never inlined, and mark small cross-module helpers used per record as inlinable. Verify on workloads other than the one being tuned.
Why it is faster: Inlining a large cold body into a hot loop's function changes register allocation and spreads the loop over more instruction-cache lines. Tiny accessors have the opposite profile: the call costs more than the body, and separately compiled units cannot inline them unless permitted.
Applies elsewhere: Web / backend: Move error construction and logging out of request fast paths. • Native / systems: Outline slow allocation or growth paths of containers. • Audio / DSP / graphics: Keep parameter-change handling out of the per-sample function. • Embedded: Place cold fault handlers in slow flash and the hot loop in tightly coupled RAM.
Watch out: Such effects are compiler-version specific and sometimes just alignment luck. Recheck with counters after toolchain upgrades and remove hints that no longer help.
Seen in ripgrep: 8db24e1353 2017-03-12 Removed aggressive inlining and outlined byte-order-mark detection; small perturbations had moved UTF-16 search time by nearly 100%. • dd1bc5b898 2023-09-30 Added inline hints to small printer functions. • b9de003f81 2023-10-08 Added inline annotations across the matcher interface. • Also seen in Tantivy (tantivy-062): a9733ba8c2 2026-06-28 The compiler had started to inline the refill of the union iterator after an unrelated change. Forcing it out of line lowered the summed query time of a benchmark set from 0.918605 to 0.841659 s. • 735c588f4f 2026-01-02 Added inline hints and removed an unwrap from the hot path of unions, which the message says generates better assembly. • a8ed685e8c 2026-12-04 The opposite case: removed the cold and never-inline marks from an evaluation function, so that work could be hoisted out of the surrounding loop.

### ripgrep-037 — Give shipped binaries a separate whole-program build profile
Lens: compiler-build · Source: ripgrep
Principle: Keep the everyday profile quick to compile and add a second one with full link-time optimisation, a single code-generation unit and no unwinding, used only for release artefacts.
Why it is faster: Whole-program optimisation inlines and removes code across library boundaries, which matters if the hot path spans several packages. Build time rises sharply, so it should not burden development.
Applies elsewhere: Web / backend: Enable minification and scope hoisting only in production bundles. • Native / systems: Combine with profile-guided data where a representative workload exists. • Audio / DSP / graphics: Build plugin releases with it, but check floating-point output for changes. • Embedded: Link-time optimisation often shrinks firmware as well; inspect interrupt handlers afterwards.
Watch out: Aborting on panic disables any recovery logic. Benchmark the profile that ships: the ignore benchmarks' notes ask for results both with and without full LTO, because conclusions can differ.
Seen in ripgrep: d5c045469b 2016-09-23 In 2016 abort-on-panic had been removed again because it caused problems. • b6bac8484e 2023-11-27 Added the profile, but reported no meaningful gain in ad hoc tests, with builds going from under 10 to over 30 seconds. • 4c953731c4 2025-10-15 Adopted it for release binaries after a match-heavy count improved from 8.457 s to 8.200 s.

### ripgrep-038 — Count matching bytes in a whole word with exact zero-byte arithmetic
Lens: simd · Source: ripgrep
Principle: To count one byte value, XOR a machine word with that byte repeated, turn each zero byte into one flag bit and add the population count. Handle the tail bytewise.
Why it is faster: Eight bytes are tested with a handful of arithmetic instructions and no data-dependent branch, so dense hits cost the same as sparse ones. Wider vector registers extend the idea and hide it inside a library call.
Applies elsewhere: Web / backend: Count separators to pre-size arrays before parsing CSV or JSON lines. • Native / systems: Count set or empty tags in a hash-table group. • Audio / DSP / graphics: Count clipped or flagged samples in a packed mask. • Embedded: Count bytes in a buffer on a core without vector instructions but with fast 32-bit arithmetic.
Watch out: The shorter form `(x - 0x01..) and not x and 0x80..`, which the 2016 commit used, is exact for detecting a zero byte but not for counting: a borrow can also flag a 0x01 byte directly above a zero. Measured with AVX2: slower than the plain loop at 24 bytes (0.87x).
Seen in ripgrep: 19615245cd 2016-09-10 Replaced repeated byte searches with word-at-a-time counting to avoid a branch in the inner loop. • 02de97b8ce 2016-09-23 Moved to a dedicated vectorised byte-counting library; the changelog entry says some searches ran twice as fast. • 6cdb99ea61 2023-09-02 Swapped that dependency for the counting mode of the byte-search library already in use, accepting 1.473 s against 1.532 s on a 13 GB file for one dependency less.

### ripgrep-040 — Reuse the parent node when a child contributes nothing
Lens: memory-layout · Source: ripgrep · Also: esbuild, Jolt Physics
Principle: In an immutable chain of scopes, do not add a link for a scope with no content; return the parent itself. Track visited scopes separately if that matters.
Why it is faster: Lookups walk the chain, so its length should be the number of contributing scopes, not the nesting depth. It also saves an allocation and reference counting per empty scope.
Applies elsewhere: Web / backend: Skip context objects for middleware layers that add no values. • Native / systems: Collapse empty lexical scopes in a compiler's symbol table. • Audio / DSP / graphics: Collapse identity transforms when flattening a scene graph. • Embedded: Omit empty layers in a configuration overlay.
Watch out: Code that uses the node to find its own directory, depth or boundary must get that from elsewhere, because identity no longer maps one to one. The same holds for decorators: a transform wrapper with zero offset and identity rotation can return its payload when it is built.
Seen in ripgrep: 9d07a92260 2026-10-15 Reuses the parent matcher for directories without rules or repository boundary: warm replay improved 4.6–6.6% and 3.2–6.2% on two path sets, with dense-rule controls within 0.6%. • Also seen in esbuild (esbuild-013): d476c9cc33 2023-01-15 The renamer allocates a scope only when needed and walks chains of single children with a loop. The comment says that with cases like 10,000 nested scopes, 80% of the time was taken by this function without the change. • Also seen in Jolt Physics (jolt-018): dca46822 2023-06-30 A compound with one child that has no translation or rotation now yields the child shape itself.

### ripgrep-041 — Reserve the final size, plus one, before reading a file of known length
Lens: allocation · Source: ripgrep · Also: yyjson
Principle: If the total size is available from metadata, allocate once before reading. One spare byte lets the final read report end-of-file without a further growth step.
Why it is faster: Doubling growth copies the data repeatedly and can briefly need far more memory than the result. With an exact reservation, the end-of-file probe would trigger one last doubling; the extra byte avoids it.
Applies elsewhere: Web / backend: Use the content-length header, capped, to size a request body buffer. • Native / systems: Size vectors from a row-count estimate before materialising. • Audio / DSP / graphics: Allocate the decoded clip from the frame count in the header. • Embedded: Reserve the packet buffer from the length field after validating it.
Watch out: The length is a hint: files change, pseudo-files report zero, and an untrusted length can demand huge allocations. Keep the growing loop and cap the reservation. Include the padding the parser needs in the same reservation, so that no second copy is required.
Seen in ripgrep: d9ca529356 2018-04-29 Multi-line search of a file reserves the file length plus one in a reusable buffer before reading it whole (`searcher/mod.rs`). • Also seen in yyjson (yyjson-062): f0de94ace0 2021-03-17 Reads the whole file in one call when the size is known. Otherwise the chunk size starts at 64 bytes and has a maximum of 512 MB, and the padded buffer is parsed in place.

### ripgrep-042 — Append into the destination and copy only the slice you keep
Lens: allocation · Source: ripgrep
Principle: Helpers that return small new strings, or clone a whole value to trim it, allocate for nothing. Pass the destination in, and take the wanted sub-slice before making anything owned.
Why it is faster: Every temporary is an allocation, a copy and a free. Appending to one growing buffer amortises to constant cost per byte, and slicing first copies only the bytes that survive.
Applies elsewhere: Web / backend: Write templates into the response buffer instead of concatenating fragments. • Native / systems: Give formatters an output iterator or span parameter. • Audio / DSP / graphics: Let effects write into the caller's block instead of returning new arrays. • Embedded: Encode directly into the transmit buffer.
Watch out: Appending on error leaves partial output; record the length and truncate on failure.
Seen in ripgrep: c9ebcbd8ab 2024-06-05 Rewrote pattern escaping so the resulting string is the only allocation. The message doubts that it matters much overall. • 068a63ea25 2026-06-29 Copies only the needed suffix of an owned path rather than cloning it all and draining the front.

### ripgrep-043 — Make the empty instance free to build and free to query
Lens: allocation · Source: ripgrep · Also: EnTT
Principle: If most instances of a structure turn out empty, give them a constant representation with no heap parts, and return early from every query.
Why it is faster: Creating pools, tables and compiled automata for nothing costs allocations at each node of a hierarchy and cache misses at each query. A length check up front removes both.
Applies elsewhere: Web / backend: Share one immutable empty permission set or header map. • Native / systems: Do not allocate a bucket array until the first insert. • Audio / DSP / graphics: Represent a silent buffer by a flag that mixers test. • Embedded: Use a null callback list with a single check rather than an allocated table.
Watch out: Code that assumes the pool or program exists must be guarded at every entry point.
Seen in ripgrep: ab64da73ab 2018-04-24 Made the empty ignore matcher construct without going through the builder. • c5e744cb43 2026-10-15 The builder itself returns the empty matcher when no rules were given, so no scratch pools are created. • Also seen in EnTT (entt-062): 516a9209b7 2021-07-07 "no zero sized allocations on construction": both arrays of the sparse set start as null, and resize and release check for it.

### ripgrep-044 — Swap the allocator only on platforms where the default is slow
Lens: allocation · Source: ripgrep
Principle: The system allocator differs by C library. Benchmark each target and link an alternative just where it shows.
Why it is faster: A simple allocator with global locking hurts multi-threaded programs with many short-lived objects; one with thread caches does not. Restricting the swap keeps binary size and build complexity down elsewhere.
Applies elsewhere: Web / backend: Check allocator choice when moving a service to a minimal container image. • Native / systems: Measure fragmentation and thread scaling as well as single-thread speed. • Audio / DSP / graphics: Avoid the general allocator on the audio thread altogether, whichever it is. • Embedded: Use fixed-block pools in place of the C library heap.
Watch out: Static alternatives raise baseline memory and complicate leak tools. Reducing allocations in hot paths helps on every platform.
Seen in ripgrep: 03bf37ff4a 2019-04-24 Uses jemalloc for static musl builds, whose allocator caused a noticeable regression; glibc's showed none compared with jemalloc. • 53279db414 2024-09-12 Moved to a maintained jemalloc binding, still limited to 64-bit musl.

### ripgrep-045 — Format results privately and publish each unit under one short lock
Lens: concurrency · Source: ripgrep
Principle: When workers emit multi-part output that must not interleave, let each build its complete unit in a private reusable buffer, then lock only for a single append.
Why it is faster: Lock hold time falls from the duration of the work to that of one copy or write, and lock operations fall from one per fragment to one per unit. Cost: memory up to the largest unit, and no output from a unit until it finishes.
Applies elsewhere: Web / backend: Render page fragments concurrently, then append each finished fragment. • Native / systems: Encode log records in thread-local buffers and commit them with one write. • Audio / DSP / graphics: Record command lists per thread and submit complete lists. • Embedded: Compose a full telemetry frame before taking the bus mutex.
Watch out: A single unit with enormous output holds it all in memory. Bound the buffer, or let one worker stream directly while it owns the lock.
Seen in ripgrep: c809679cf2 2016-08-28 Introduced per-worker output buffers that need no synchronisation while a file is searched. • e8a30cb893 2016-11-20 The worker writes into a reusable buffer, and a shared buffer writer prints it whole; current code keeps this scheme.

### ripgrep-046 — Pool scratch space and give the pool a slot for every running thread
Lens: concurrency · Source: ripgrep
Principle: Matchers shared between threads need mutable scratch. Take it from a pool instead of allocating per call, and size the pool's stripes to the number of threads that can run at once.
Why it is faster: Reuse avoids allocator traffic and keeps grown buffers warm. With fewer stripes than threads, unrelated threads collide on the same lock and cache line, and the pool becomes the bottleneck it was meant to remove. The cost is memory proportional to threads times pools.
Applies elsewhere: Web / backend: Size connection or serializer pools to actual concurrency, not a library constant. • Native / systems: Shard counters and free lists by core count. • Audio / DSP / graphics: Allocate one work buffer per render thread up front. • Embedded: Provide one static work area per task priority that can preempt another.
Watch out: Many small objects each owning a wide pool multiply memory and construction cost. ripgrep therefore avoids creating pools for empty matchers.
Seen in ripgrep: 247a9398f4 2016-10-11 Moved scratch from a global thread-local to one owned per matcher. • be9e308999 2023-09-28 Replaced the thread-local crate with a pool of match-set scratch. • 020687a77d 2026-08-04 Raised the pool from a fixed 8 slots to the available threads: listing Chromium with 32 threads went from 156.3 ms to 131.6 ms, with user time from 2356 ms to 1628 ms.

### ripgrep-047 — Give each worker its own stack and steal only when it runs dry
Lens: concurrency · Source: ripgrep · Also: Rayon, Embree
Principle: For recursive work, push children to the worker's own LIFO deque, and let idle workers take batches from others. No shared structure is touched while there is local work.
Why it is faster: A global queue or locked stack is contended at every push and pop, and its cache line travels between cores. Local operations stay in the owner's cache; steals are rare and take several tasks. LIFO keeps recently created work and its data warm.
Applies elsewhere: Web / backend: Crawl or fan out nested jobs with local queues per worker. • Native / systems: Parallelise recursive sorts, builds and graph walks this way. • Audio / DSP / graphics: Schedule frame-graph or voice jobs on per-core deques. • Embedded: On dual-core parts, keep a run queue per core and migrate only when idle.
Watch out: Execution order becomes nondeterministic. Do not use it when order matters; ripgrep drops to one thread when sorting is requested. Thieves should take the oldest end, where recursive splitting leaves the largest piece, while the owner's pop needs a store-load barrier against them.
Seen in ripgrep: 062aa5ef76 2016-09-02 An early switch to a work-stealing queue, described as slightly faster. • d938e955af 2023-08-21 Replaced a mutex-protected stack in the directory walker with per-thread work-stealing stacks; the message blames uneven work distribution for the slower naive stack. • 53679e4c43 2023-10-11 Simplified the steal order to begin with the next worker and wrap around. • Also seen in Rayon (rayon-044): b37d03a 2015-12-05 Replaced a mutex-guarded linked list per thread with a simplified Cilk THE deque, where the owner locks only when it may be racing a thief for the last job. • f374fc4 2015-12-05 Relaxed the owner-only and lock-protected accesses in that deque, which the message says "produces a noticeable speedup". • Also seen in Embree (embree-084): 0da88dbc13 2015-01-16 Started the internal scheduler with a task stack for each thread; in the current common/tasking the owner takes from the right end and thieves from the left. • 1f0e3fd922 2015-12-21 Marked a stolen task so that it cannot be stolen a second time. • 7e26bb3f41 2015-01-29 Tried asking the worker with the most remaining work first, which helped "a bit" on many-core processors.

### ripgrep-048 — Detect completion by counting active workers, not pending items
Lens: concurrency · Source: ripgrep
Principle: Work is finished when all workers are idle and the queues are empty. Keep a shared counter of active workers, changed only on transitions between busy and idle.
Why it is faster: A pending-item counter is an atomic update at each push and each completion, so all cores fight over a single line at the rate of the work. Transitions happen only near the end or on starvation.
Applies elsewhere: Web / backend: Track busy consumers rather than in-flight messages for batch completion. • Native / systems: Use the same scheme for parallel graph search or marking. • Audio / DSP / graphics: End a frame's job phase by idle workers instead of per-job counters. • Embedded: Enter sleep once the count of active tasks reaches zero.
Watch out: The proof needs only active workers to create work, and memory ordering between taking work and re-activating. Early versions of this walker had termination bugs; stress-test it.
Seen in ripgrep: f314b0d55f 2020-02-20 Introduced the pending-item counter to fix incorrect termination in the parallel walk. • 6d7550d58e 2023-10-30 Replaced it by a count of active workers, so there is no contention except when workers go to sleep or wake up.

### ripgrep-052 — Traverse depth first when each open node holds state
Lens: scheduling · Source: ripgrep
Principle: Trees are usually wider than deep. If visiting a node creates state that lives until its subtree is finished, use a stack rather than a queue so that few nodes are open at a time.
Why it is faster: Breadth-first order opens every sibling before finishing any, so live state is proportional to width. Depth-first keeps it proportional to depth times fan-out, which lowers peak memory and keeps the current node's state in cache.
Applies elsewhere: Web / backend: Crawl hierarchical APIs depth first to limit held page tokens. • Native / systems: Process recursive partitions depth first to bound temporary storage. • Audio / DSP / graphics: Traverse scene graphs with an explicit stack of transforms. • Embedded: Walk a file system with a fixed-depth stack instead of a growing queue.
Watch out: Some searches became slightly slower, attributed to very large files being reached last, which leaves one worker busy at the end.
Seen in ripgrep: 139f186e57 2020-04-17 Switched the parallel walker from a queue to a stack: searching all crates.io sources went from almost 1 GB of peak memory to 50 MB, the Linux tree 50% less, Chromium 25% less.

### ripgrep-053 — Queue the smallest independent item, not its container
Lens: scheduling · Source: ripgrep · Also: mold
Principle: Make each leaf a unit of work when leaves vary in cost or when there may be only one container.
Why it is faster: With per-container tasks, parallelism is limited by the number of containers and one big container keeps one worker busy while the others idle. With cheap local pushes the extra scheduling cost per leaf is small next to searching a file.
Applies elsewhere: Web / backend: Queue one job per record group rather than one per uploaded file. • Native / systems: Split scans into block ranges instead of one task per partition. • Audio / DSP / graphics: Dispatch tiles or voices, not whole layers. • Embedded: Break a long job into steps the scheduler can interleave.
Watch out: If leaves cost less than a queue operation, group them into batches. Measured at 0.3 to 0.9x when a leaf costs almost nothing. If one leaf holds most of the work, cut it into fixed-size shards.
Seen in ripgrep: b272be25fa 2016-11-05 Made the traversal itself parallel; the changelog credits it with major improvements on large repositories. • 5b73dcc8ab 2016-11-09 Sent explicitly listed files to the workers, where they had all been processed on one thread. • 95cea77625 2017-01-06 Queued every file individually, since a single flat directory had received no parallelism. • Also seen in mold (mold-083): 97867c5354 2026-07-17 Cut one section's 1.5 million relocations into shards of 65,536; a Chromium debug link went from 3.58 s to 3.49 s. • e3ae2eb7ff 2026-08-23 Processed 1.1 million absolute relocations of one section in parallel shards; scanning went from 84 ms to 50 ms, copying from 89 ms to 75 ms, and the link from 0.90 s to 0.86 s. • a30c483ffa 2026-07-17 Spread the marking of a couple of hundred thousand sections named by one reference over all threads. • f05a6fc56d 2026-09-03 Scanned the branches of a thunk batch in parallel, since one 161 MB section offered nothing to split between sections; about 72 ms became about 60 ms.

### ripgrep-055 — Let idle workers sleep briefly rather than spin on an empty queue
Lens: scheduling · Source: ripgrep
Principle: If a queue offers no blocking wait, or finishing is signalled separately, back off with a short sleep between polls.
Why it is faster: A spinning worker consumes a full core, competing with the productive threads and downstream processes for power and time slices. A millisecond of added latency matters only close to the end of the run.
Applies elsewhere: Web / backend: Use long polling or exponential back-off on empty job queues. • Native / systems: Spin a few iterations, then park the thread. • Audio / DSP / graphics: Never sleep in the audio callback; let helper threads wait on a semaphore. • Embedded: Use wait-for-interrupt in the idle loop.
Watch out: Sleep granularity can be far above 1 ms on some systems. Prefer a condition variable if work arrives sporadically over long periods.
Seen in ripgrep: 95cea77625 2017-01-06 Added a 1 ms sleep, after idle workers kept the CPU busy whenever output was piped into a pager and there were fewer files than threads. • 3d59bd98aa 2019-08-02 Used a blocking receive for a time; the current work-stealing version, whose deques do not block, sleeps for 1 ms again.

### ripgrep-056 — Enlarge the read buffer until refill overhead stops mattering
Lens: io · Source: ripgrep · Also: Cap'n Proto
Principle: Each refill costs a system call, a tail move and a restart of the scan. Pick a buffer that makes those rare yet still fits in a mid-level cache, using a real workload to choose.
Why it is faster: Fixed per-refill cost is divided by bytes per refill. Growing the buffer has diminishing returns, and past the cache size it starts to evict its own data. Memory cost is per worker, not per file, if buffers are reused.
Applies elsewhere: Web / backend: Tune proxy and file-copy buffers instead of keeping a library default. • Native / systems: Size stdio or decompressor buffers to amortise the call boundary. • Audio / DSP / graphics: Read audio streams from disk in blocks much larger than the render quantum. • Embedded: Use larger SPI or SD multi-block transfers, bounded by available RAM.
Watch out: Larger buffers multiply by the number of connections or threads, and waiting to fill them adds latency for interactive sources.
Seen in ripgrep: 46fb77c20c 2021-03-23 Raised the buffer from 8 KB to 64 KB: 2.109 s to 1.802 s on a large subtitle file without memory mapping, with system time falling from 1541.6 ms to 1337.9 ms. The message notes the process needs several megabytes anyway. • Also seen in Cap'n Proto (capnp-065): dae17ff99f 2026-01-26 Makes the gzip input buffer configurable. Local benchmarks at 16 KiB instead of 4 KiB gave "nearly ~2.5x increase in speed / 60% decrease in CPU usage". • 40734f8d00 2026-02-05 Makes 16 KiB the size for all gzip helpers and drops the option, judging the extra memory small.

### ripgrep-057 — Buffer output in blocks unless a person is watching
Lens: io · Source: ripgrep
Principle: Detect whether output goes to an interactive device. Flush per line there and in large blocks everywhere else, with an explicit override.
Why it is faster: Line buffering costs one write call per line, so output-heavy runs become dominated by system calls. A block buffer turns thousands of writes into one. The trade-off is delayed visibility, which matters only to a live reader.
Applies elsewhere: Web / backend: Batch small response chunks, but flush at once for server-sent events. • Native / systems: Use asynchronous block-buffered logs, with immediate flush for fatal errors. • Audio / DSP / graphics: Accumulate meter updates and publish once per display frame. • Embedded: Fill a DMA transmit buffer and flush on newline only in console mode.
Watch out: Buffered data is lost on abnormal exit, and a downstream filter appears to hang. Flush on exit and offer the override.
Seen in ripgrep: cd6c190967 2018-06-23 Switched to a stream that is block-buffered unless standard output is a terminal, where line buffering would slow output dramatically. • b6e30124e0 2018-09-04 Added options to force either mode, since live pipelines need line buffering even without a terminal.

### ripgrep-058 — Drop the staging buffer when there is only one producer
Lens: io · Source: ripgrep
Principle: Intermediate buffering exists to prevent interleaving. With a single worker or a single input nothing can interleave, so write straight to the final buffered sink.
Why it is faster: Removes one copy of all output and its peak memory, and the first result appears immediately instead of after the unit completes.
Applies elsewhere: Web / backend: Stream a single upstream response instead of collecting it for a merge step. • Native / systems: Let a one-partition query bypass the exchange operator. • Audio / DSP / graphics: Render a single-source bus in place instead of through a mix buffer. • Embedded: Write directly to the UART FIFO when no other task shares it.
Watch out: Two paths need the same separators, headers and error handling. In ripgrep, separators between files are owned by a different component in each path.
Seen in ripgrep: fdca74148d 2016-09-13 Streams results directly when only a single file or standard input is searched. • f85822266f 2016-09-25 Skips the intermediate buffer whenever one thread is used.

### ripgrep-059 — Resolve names lexically, once, and only if something consumes them
Lens: io · Source: ripgrep
Principle: Making a path absolute can be string work on the current directory, whereas canonicalising consults the file system for every component. Use the lexical form when symlink identity is irrelevant, cache it per file, and skip it if the feature is off.
Why it is faster: Replaces several system calls per printed match with one in-memory join. Caching makes the cost per file, not per match, and the feature test makes the default case free.
Applies elsewhere: Web / backend: Build asset URLs from a known base instead of statting files per request. • Native / systems: Use directory handles and relative names rather than re-resolving full paths. • Audio / DSP / graphics: Resolve asset names to handles at load time, not per draw or note. • Embedded: Cache a file's start cluster rather than walking the directory again.
Watch out: Lexical normalisation of parent segments is wrong across symbolic links. Never use it for access-control decisions.
Seen in ripgrep: 119407d0a9 2024-08-03 Used lexical absolute paths instead of canonicalisation on Windows, with fairly dramatic speed-ups in large repositories with many matches. • 7fa391dd8c 2026-11-20 Skips path resolution entirely when the hyperlink format is empty.

### ripgrep-060 — Read the directory once and answer existence checks from the listing
Lens: io · Source: ripgrep · Also: esbuild
Principle: Before probing for several optional files in a directory you will enumerate anyway, enumerate first and test the names in memory. Only files that exist are then opened.
Why it is faster: Each failed open or stat is a full system call with path resolution, and most directories have none of the probed files. Enumeration returns names in batches, so the checks become string comparisons on data already fetched. Entries must be held until the scan finishes.
Applies elsewhere: Web / backend: List an object-store prefix once instead of issuing a head request per key. • Native / systems: Load a catalog page and answer several lookups from it. • Audio / DSP / graphics: Index an asset folder at start-up rather than probing for optional texture maps. • Embedded: Scan a flash directory block once and remember which records exist.
Watch out: Huge directories make the collected list large, and case-insensitive file systems need the same name comparison as the real lookup. The listing is a snapshot; files created later are missed.
Seen in ripgrep: a18cf6ec39 2019-09-17 Earlier step: a stat before opening each ignore file outside Windows, for example 396.4 ms to 376.0 ms on one tree. • 68b3c9e0d9 2026-03-10 Read each directory in full first and used it to decide which ignore files exist: 483.1 ms to 350.4 ms (1.38x) on a wide repository on Linux, with system time falling from 3192.9 ms to 2324.5 ms. Windows, where single probes are very costly, was the motivation. • Also seen in esbuild (esbuild-065): 94e9dc4e58 2020-01-18 Directory entries are read once and passed to the code that tries the plain path, the extensions and the index file.

### ripgrep-062 — Choose memory mapping or buffered reads from the shape of the workload
Lens: platform · Source: ripgrep · Also: mold, BLAKE3
Principle: Mapping suits a few large files; reading into a reused buffer suits many small ones. Decide from the request (number and kind of inputs, platform) instead of adopting one globally.
Why it is faster: Mapping avoids a copy and gives one contiguous slice, but each map and unmap edits page tables, takes page faults and, with many threads in one process, contends on address-space locks. For a small file those costs exceed a copy into a warm buffer.
Applies elsewhere: Web / backend: Serve a few large static files through mapping or sendfile and small ones from pooled buffers. • Native / systems: Map a big read-only index; use positioned reads for scattered small ones. • Audio / DSP / graphics: Map a large sample library but stream short clips through a buffer. • Embedded: Execute or read in place from memory-mapped flash for large tables; copy small ones to RAM.
Watch out: Truncating a mapped file raises a fault that kills the process, and errors surface as signals instead of return codes. The threshold is a heuristic and should be overridable. For files of up to a few pages, a plain read into a heap buffer is cheaper than a mapping.
Seen in ripgrep: c809679cf2 2016-08-28 Removed mapping, noting that it degrades quite a bit with multithreading. • ca058d7584 2016-09-06 Brought it back for a handful of explicit files, about 20% faster on Linux. • a44735aa87 2016-09-24 Never maps automatically on macOS. • d06f84ced3 2016-11-20 Reversed an earlier always-map rule for Windows: good for single large files, bad for large directory trees. • 767086db4c 2025-12-14 Added a sequential-access hint for mappings, while reporting that a performance improvement was generally not observable. • Also seen in mold (mold-095): 4af8d3f8e9 2026-08-23 Read objects of up to 32 KiB, 64% of the files but 16% of the bytes; that phase went from 228 ms to 108 ms and the link from 0.69 s to 0.56 s. • e732289120 2026-09-02 Mapped large inputs instead of reading everything, in the Mach-O linker; that step went from 139 ms to 12 ms. • Also seen in BLAKE3 (blake3-039): 7cf6b8f 2019-12-12 The first command-line tool had a mapping fast path and a reading slow path. • f26880e 2020-01-15 Stopped mapping files smaller than 16 KiB. • cb32f0b 2023-09-10 Library methods with documentation: mapping improves single-threaded speed by about 10% for large files already in cache, and small files can be slower.

### ripgrep-063 — Delay-load libraries that only a rare path calls
Lens: platform · Source: ripgrep · Also: LuaJIT, Polars
Principle: A dynamic library imported for a fallback path is still loaded and initialised at each start. Mark it for loading at first call.
Why it is faster: Loading involves file lookup, mapping, relocation and initialisers, for the library and all its dependencies. For short-lived processes started many times, this is a notable share of the run.
Applies elsewhere: Web / backend: Import heavy modules inside the handler that uses them. • Native / systems: Load optional codecs or drivers through a plugin interface on demand. • Audio / DSP / graphics: Scan plugin metadata from a cache and load binaries on insertion. • Embedded: Leave optional overlays in flash until requested.
Watch out: A missing library now fails at the first call instead of at start. Do not let that first call happen on a latency-critical thread. In a scripting runtime, register a small stub per module that loads the real one when it is required. Move imports that only serve type annotations out of the run-time path as well.
Seen in ripgrep: 46d0130597 2020-06-09 Linked the C runtime statically on Windows, primarily so the tool runs on a fresh installation. • ac063229eb 2026-11-21 Delay-loads a Windows system library that is needed only if a home-directory variable is unset; it had pulled in two more libraries on every start. • Also seen in LuaJIT (luajit-016): a13b9206dc 2013-09-08 The compiler's utility module is loaded on demand, which saves 1 KB of memory. • 2c293a96de 2013-01-15 The foreign function library is loaded on demand. • 4ed8a1931b 2010-11-30 Lets libraries register for a deferred load. • Also seen in Polars (polars-030): ccb35ea2f5 2022-10-21 All expensive Python imports became lazy, including tables of types that are now built from functions; the subject claims about `-85%`. • e5cd795f1d 2026-11-26 Further standard modules such as `json`, `uuid`, `hashlib`, `subprocess` and `zoneinfo` are loaded on first use.
