# esbuild — technique cards (31)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### esbuild-NNN " esbuild.md

### esbuild-002 — Remember the last suffix tried for each colliding name
Lens: algorithms · Source: esbuild · Also: Oxc
Principle: When unique names are made by adding a number, store the last number used for each base name. The next collision continues from there. Candidates still have to be checked, because a user may already have chosen the suffixed name.
Why it is faster: Restarting at 2 for the k-th duplicate probes k names, so n duplicates cost about n squared lookups. A saved counter makes the total linear apart from genuine clashes.
Applies elsewhere: Web / backend: Generate unique slugs or upload names from a stored counter per base name. • Native / systems: Temporary files, labels and anonymous symbols can continue from the last number. • Audio / DSP / graphics: Auto-number tracks, layers or duplicated scene nodes from the last suffix. • Embedded: Continue log file numbers from a saved index and avoid probing the card from 1.
Watch out: The saved counter is valid only while names are never released. If names can be freed and low numbers reused, the results differ from a fresh search. If all given names are entered first with their highest number, new names need no test, but they differ from those of a search.
Seen in esbuild: 318e8453e7 2020-05-18 The renamer keeps a count per name in place of a set. The release notes say it fixes accidental O(n^2) behaviour that did not show in the benchmarks but caused problems in certain artificial test cases. • Also seen in Oxc (oxc-024): 8bde1a1b0b 2026-12-19 Among other changes in the React compiler, continues with the last temporary name instead of trying again from the start. • 79e462dac1 2025-05-02 Creates names from a map with the highest number and the number of underscores for each base name. The names differ slightly from those of Babel, and the message says that three tests had to be changed.
Where it doesn't help: when hardly any names collide: it tied, 0.91-1.27x; about two names for each base gained only 1.06-1.19x • if other numbers than those of a search are acceptable: entering all given names first, with their highest number, needs no test; this ran at 0.37-1.00x of it

### esbuild-003 — Mark finished nodes so cycle detection visits each edge once
Lens: algorithms · Source: esbuild · Also: ispc, Git, Mesa, Cycles
Principle: In a depth-first search for cycles, keep three states per node: unseen, on the current path, and finished. A finished node has already been shown to lead to no cycle, so it is never explored again.
Why it is faster: Following every path separately repeats shared subgraphs, and the number of paths can grow exponentially with depth. With the finished state, work is proportional to nodes plus edges, at the cost of one small state per node.
Applies elsewhere: Web / backend: Validate workflow, permission or template include graphs in linear time. • Native / systems: Lock-order checks, build graphs and module loaders use the same marking. • Audio / DSP / graphics: Check a patch graph for feedback loops each time the user adds a cable. • Embedded: Two bits per task are enough to verify a static dependency table at start-up.
Watch out: The marks belong to one graph version. Clear them after edges change, and use an explicit stack if depth is not bounded. It holds for any check that visits each node of a graph; the key must contain everything that the result depends on. Test inner nodes against a stored result set too, but only if the set is closed: everything below a member is a member. Store both verdicts, "reaches the target" and "does not"; later starting points then stop at the first node with either mark.
Seen in esbuild: 9092a1ba1e 2023-04-22 The check for cycles between output chunks enumerated paths by brute force; it was replaced by a three-colour depth-first search. • Also seen in ispc (ispc-004): daabdae9e9 2026-10-22 Records which structure types were checked or collected when functions are exported. The message gives a case with 24 levels of structures, each with two pointers to the next: 5.5 s to compile and 4.5 s more for writing the header, both exponential before. • Also seen in Git (git-033): 540cdc11ad 2021-03-22 Hands the mark "to be left out" on from a tag to the object behind it, so that this object is no longer walked. • aa9ad6fee5 2021-06-14 Tests folders against the bitmap before opening them; until then only commits were tested. The gain is large for big trees with many commits without a bitmap and small elsewhere, says the message. • Also seen in Git (git-094): ffc4b8012d 2011-06-11 Adds a depth-first walk that marks each visited commit as containing the target or not, for the question which tags contain a commit; on linux-2.6 the query fell from 15.4 to 5.3 s. • ca96eeee79 2026-06-12 Uses this for another case, where the walk had started again for each of 62,174 names: 104.4 to 0.5 s. • Also seen in Mesa (mesa-001): 96c87707ee 2026-11-20 In the Broadcom shader compiler, the check whether a value comes from a register followed every source of every instruction. The commit keeps a set of visited values and stops at them. The message says a shader that squares a value 40 times and uses the result as a certain memory offset had never finished compiling. • da6c3ad237 2026-02-03 The search for inputs that can be replaced by constants now stores its verdict (suitable or not) on each instruction and returns it on the next visit. The message says some shaders took multiple minutes and billions of calls, and compile within a second with the change. • Also seen in Cycles (cycles-013): 9f419793aa 2015-11-25 Added this test to the functions that gather dependencies in the shader compilers. The bug report behind it was about very slow updates of complex node graphs, and the message names the exponential cost for branches with several connections. It gives no timings.

### esbuild-004 — Convert offsets to line numbers from the last position, not from the start
Lens: algorithms · Source: esbuild · Also: HarfBuzz, Oxc, Bun
Principle: Keep a cursor with a byte offset and its line number. For the next query, scan only the text between the cursor and the new offset, in either direction. This suits queries that are close to each other or roughly in order.
Why it is faster: Counting newlines from the start for every message costs file length times message count. A moving cursor makes sorted queries linear in total, and it needs no table for files that never report anything.
Applies elsewhere: Web / backend: Editors and log viewers can map offsets to lines from the last viewport position. • Native / systems: Compilers and debuggers can keep a cursor per source file for diagnostics. • Audio / DSP / graphics: Convert sample positions to bars and beats by moving through the tempo map from the previous position. • Embedded: Track record numbers in a log on flash with one offset and one counter.
Watch out: Random access over a large file is still linear per query. Build a sorted table of line starts and use binary search in that case. A shared cursor also needs a lock or one copy per thread. For the nearest earlier item of a kind, keep the answer together with the position up to which it is valid.
Seen in esbuild: b4cb901e03 2021-05-05 Added a tracker that scans forwards or backwards from the last location, for long files with many warnings. • 32d79cd243 2021-05-16 The linker creates one tracker per file on demand and reuses it for all messages in that file. • 013722433b 2022-07-28 Line and column values for elements in development mode are found by scanning ahead from the previous element; a comment notes that only forward scanning is ever needed. • Also seen in HarfBuzz (harfbuzz-058): 8708b9e081 2023-02-06 Kept the last base and the position up to which it holds in the apply context for mark to base attachment. The message says that this avoids quadratic behaviour and an arbitrary limit on the look-back. • Also seen in Oxc (oxc-012): 3e62f71420 2026-12-19 Continues from the last position when several findings of a file are reported together. The message counts about 380 MB read for 4,010 findings before. • 2c4240ad18 2026-11-22 Builds an index of the lines in the language server. For one large file the message gives 628 and 31.5 ms with 61 findings, and 45.3 s and 99 ms with 5,462. • Also seen in Bun (bun-019): 3d5fe5ed0c 2026-05-23 the message log keeps such a tracker, created with the first message that has a place. In the message, a broken file of 250 KB with about 150,000 messages takes 3.2 s in a debug build after about 60 s in a release build before.
Where it doesn't help: for thousands of positions in random order: a table of line starts with binary search was 40-4600x faster, building it included • for about 20 positions anywhere in the text: use `oxc-090` (Store a checkpoint per block instead of an entry per line); it gained only 1.0-1.9x over full rescans; a checkpoint for each block was up to 5.88x faster

### esbuild-005 — Walk long one-sided chains with a reused explicit stack
Lens: algorithms · Source: esbuild
Principle: Left-leaning trees, such as long operator chains, can be walked by looping down the left side while pushing nodes, then processing them on the way back. Keep one stack for the whole pass and skip the push when there is no chain.
Why it is faster: Call-stack depth stops depending on input shape, so generated files cannot overflow it. A heap entry is smaller than a full call frame, and the reused stack rarely allocates. A lone node costs about the same as before.
Applies elsewhere: Web / backend: Evaluate long filter expressions or nested comment threads without recursion limits. • Native / systems: Use it for expression trees, list-like syntax trees and left-recursive grammars. • Audio / DSP / graphics: Walk long serial effect chains or nested transforms with a preallocated stack. • Embedded: A fixed-size explicit stack gives a checkable bound where call-stack depth would not.
Watch out: The recursive version may do extra work around each call. Every such step has to be reproduced on the way down or up, or limited to nodes that do not need it.
Seen in esbuild: 452060510a 2020-07-27 First version of iterative visiting for nested binary operators, to avoid stack overflow. The release notes for 0.6.10 record that this change was reverted because it caused bugs in the generated code. • 33daf46fa4 2023-02-13 Visits binary expressions by iterating along the left side with one shared stack; a single binary expression pushes nothing. • 93a54976f9 2023-02-13 Applied the same approach to printing.
Where it doesn't help: for random trees: plain recursion ran 1.08-1.20x faster • for short chains of about three operators: it ran at 0.94-0.99x of plain recursion • for releasing the children of dead objects: use `sqlite-014` (Fuse separate passes over the same data); one loop with its own stack gave 2.18-3.07x over recursion for 1,000 objects, separate steps 1.02-2.3x

### esbuild-006 — Drop the sort when the traversal order is already deterministic
Lens: algorithms · Source: esbuild
Principle: If items come from walking a graph in a fixed way from fixed roots, their order is stable from run to run. A sort added only to make output reproducible can then be removed.
Why it is faster: This removes n log n key comparisons, which for path strings follow pointers and compare long shared prefixes. The walk is needed anyway.
Applies elsewhere: Web / backend: Bundles, sitemaps and migrations can follow declaration order. • Native / systems: Link inputs or symbols in discovery order from the command line. • Audio / DSP / graphics: Process nodes in the topological order of the graph without a second sort by id. • Embedded: Emit configuration tables in declaration order for reproducible images.
Watch out: The walk must not depend on hash-map iteration or on thread completion order. Test by running with different thread counts.
Seen in esbuild: 91756250c7 2020-11-28 Removed the sort by path because the depth-first postorder already gives a stable order.

### esbuild-009 — Process everything uniformly, then subtract the exceptions
Lens: algorithms · Source: esbuild
Principle: For a total or histogram that should leave out some parts, scan the entire input with a simple loop, then subtract the parts that do not count. The operation must be reversible, as counts and sums are.
Why it is faster: The main loop has no context tests and reads memory sequentially. The exceptions are already listed in another structure, so removing them costs only their own size and needs no second classification of the input.
Applies elsewhere: Web / backend: Compute a grand total from a rollup and subtract the excluded segments. • Native / systems: Take population counts over whole pages and subtract holes from the free list. • Audio / DSP / graphics: Sum all channels once, then subtract one's own signal for each mix-minus feed. • Embedded: Checksum a full frame with a simple loop and subtract the skipped field.
Watch out: Floating-point sums do not subtract exactly. Estimated use counts also make the result approximate, which suits a heuristic but not a reported figure.
Seen in esbuild: f64c8fe752 2020-08-14 The character histogram used to choose short names scans the whole file, then subtracts each renamed symbol multiplied by its estimated use count. The release notes call it a consistent small win in compressed size that is very fast to compute.

### esbuild-010 — Assign reusable slots by nesting depth, then count per slot
Lens: algorithms · Source: esbuild
Principle: Items in sibling scopes never coexist, so they can share numbers. Each scope starts numbering where its parent stopped. Statistics are kept in an array indexed by slot, not per item.
Why it is faster: Slot assignment needs only one file, so it runs in the parse worker with no coordination. The counter array has as many entries as the deepest nesting needs, which is far fewer than the number of items, and sorting it is correspondingly cheap.
Applies elsewhere: Web / backend: Allocate CSS class or z-index ranges per component subtree. • Native / systems: Assign stack slots or registers to variables of sibling blocks. • Audio / DSP / graphics: Reuse scratch buffers across parallel branches of an effect graph. • Embedded: Overlay buffers of modes that are never active together.
Watch out: Sharing is safe only if siblings cannot overlap. Hoisted or captured items must be numbered in the scope where they really live.
Seen in esbuild: 1d38622540 2020-05-20 Minified-name counting became parallel, with dense counters indexed by slot. A comment explains that sibling scopes cannot collide and so reuse slots. • 940e992971 2020-08-10 Slots for nested scopes are computed in the parser, because it already runs in a dedicated goroutine per file, and are shared by all output chunks. The release notes describe the rewrite as usually using a little less memory and running a bit faster.

### esbuild-017 — Count during a scan you already do, and size the next table from it
Lens: amortization · Source: esbuild
Principle: If an earlier pass reads all the data anyway, have it count the items a later pass will store. The later pass reserves its table once. The count may be approximate when it only affects capacity.
Why it is faster: One increment in an existing loop costs almost nothing, while growing a table with an entry per line reallocates repeatedly and leaves large discarded blocks for the collector.
Applies elsewhere: Web / backend: Count rows or tags in a request parser, then reserve the result list. • Native / systems: A lexer can count identifiers and string bytes for the symbol table and string arena. • Audio / DSP / graphics: Count onsets or primitives in the analysis pass, then reserve event or index buffers. • Embedded: Count records while checksumming a block, then check them against a fixed pool.
Watch out: Never use an approximate count as a bound for unchecked writes. Cap a count taken from untrusted input before reserving memory.
Seen in esbuild: 81ce1d593a 2020-08-08 The lexer counts newlines as it goes and the count preallocates the line offset table, which a comment calls the highest allocation in the heap profile. The comment notes that an approximate count is harmless.
Where it doesn't help: when few items are counted for the text scanned, such as lines of 40 bytes: it gained at most 1.10x over a growing table; lines of 4 bytes gave 1.15-1.26x

### esbuild-018 — Keep one helper process alive and send it requests
Lens: amortization · Source: esbuild · Also: astc-encoder
Principle: Replace a process start per call with a long-lived process that takes framed requests. For blocking callers, let a worker thread do the asynchronous communication while the caller sleeps on a shared flag.
Why it is faster: Process start, code loading and warm-up are paid once. Small requests gain the most, because start-up dominates them.
Applies elsewhere: Web / backend: Use warm worker pools for image, PDF or script helpers. • Native / systems: Compiler and formatter daemons avoid start-up on every edit. • Audio / DSP / graphics: Keep a scanner or render process open across plug-ins or frames. • Embedded: Keep a debug probe session open instead of reconnecting for each command.
Watch out: State can leak between requests, and a crash needs a restart. The helper must not keep the parent process from exiting. One runner can keep threads, contexts and inputs for a whole matrix of settings, and repeat short cases up to a minimum time.
Seen in esbuild: 284062c187 2020-12-11 First version of synchronous calls through a worker thread and one long-lived child process; the release notes give 1.5x to 15x, with more benefit for smaller inputs. A later release reverted it because of a problem with worker threads in one loading mode. • e5127cb19d 2021-03-20 Brought the approach back behind an environment variable. • aa8b9ce8d4 2021-06-27 Enabled it by default; the subject reads "improve sync performance of js api by ~20x". • Also seen in astc-encoder (astcenc-108): 6c07cc4448 2026-12-04 Adds a native test runner with one pool of threads and one of contexts, one load per image, and repeats until short cases have run for at least 500 ms. The message says that campaigns run significantly faster, and warns that single images also compress faster because caches are warm, so the figures cannot be compared with the older runner.

### esbuild-019 — Cache facts per directory, built from the parent's cached facts, misses included
Lens: caching · Source: esbuild · Also: Git, Bun
Principle: When many lookups walk up the same tree, cache one record per directory. Build it from the parent's record plus what is new at this level. Also store "does not exist", so failed lookups are not repeated.
Why it is faster: Each directory is examined once, however many files sit below it. A search that climbed level by level becomes a read of an inherited field. Negative entries matter because searches of this kind mostly fail.
Applies elsewhere: Web / backend: Cache resolved settings per path prefix or organisation level, with inheritance. • Native / systems: Ignore rules, build settings and permissions all inherit down a tree. • Audio / DSP / graphics: Cache world transforms or effective gain per group node. • Embedded: Precompute the effective configuration per device-tree node at start-up.
Watch out: Cached misses go stale when files appear. Give the cache the lifetime of one run, or invalidate it with the tree.
Seen in esbuild: 493b609868 2020-01-18 Added a directory cache with immutable records that point to the parent record. Failed reads are cached as well. The architecture notes call the system-call overhead of path resolution very high and the caching "a very sizable speedup". • 56dac3fd7e 2020-04-20 The real path of a directory is stored in the record and derived from the parent's. • Also seen in Git (git-090): 351f592e1d 2025-03-12 Collects the names of a transaction and checks them in one call; the message says that this alone does not change the speed. • 9e39a966ec 2025-03-12 Remembers in a set which prefixes were checked. Creating 10,000 names beside 100,000 existing ones fell from 63.1 to 40.0 ms with the block-based storage format. • Also seen in Bun (bun-023): c766c14928 2025-10-11 the module resolver marks folders that cannot be opened because they do not exist, in place of opening the same folder again and again; the comment in the change shows the repeated failed opens of one package folder. For a file in a folder that was reached through a link, the same commit joins the known real path of the folder with the file name; before, it opened the file and asked the system for its path.

### esbuild-024 — Keep parsed data immutable and place changes in a small overlay
Lens: caching · Source: esbuild · Also: V8
Principle: If results are shared between runs or jobs, never modify them. Each job keeps its own overlay holding only the entries it changed, and looks there first.
Why it is faster: The base can be cached and read by many threads without locks or copies. The job's cost is proportional to its changes, not to the size of the map.
Applies elsewhere: Web / backend: Tenant settings over shared defaults, or draft edits over a published document. • Native / systems: Copy-on-write environments, layered file systems and symbol tables. • Audio / DSP / graphics: Automation edits over a shared preset, or instance overrides over a prefab. • Embedded: RAM overrides over constant tables in flash.
Watch out: Every access must go through the accessor, since a direct read of the base misses changes. Collapse the layers if overlays grow large. When places nest, one table changed on the way down and undone on return was 1.99-3.17x faster than overlays.
Seen in esbuild: 20c9895e22 2021-05-16 The linker stopped cloning a map per file and overlays its few additions on the parser's immutable map. • b6bf44d546 2020-11-19 Immutable syntax trees are reused across builds, keyed by file contents and options. • Also seen in V8 (v8-135): 19c31ff2b3 2026-11-16 The range analysis of one compiler kept the range of every value for every block, so joins and repeated passes over loops merged all of them, quadratic in time. It now has one global map that only widens, and per block a sparse map with the ranges that a branch made narrower.
Where it doesn't help: with about ten lookups for each key: cloning the whole map ran 1.15-1.56x faster, since most lookups here probe two maps • when places nest, as in branches of a program: one table changed on the way down and undone on return was 1.99-3.17x faster

### esbuild-025 — Preprocess the constant part once and copy it only when customised
Lens: caching · Source: esbuild
Principle: If configuration consists of a large built-in set and a few user entries, process the built-in set once. When there are no user entries, share the processed object itself.
Why it is faster: Processing hundreds of defaults dominates very small jobs. Sharing makes the usual case free, and customised cases pay for a copy and their own entries only.
Applies elsewhere: Web / backend: Default headers, validation schemas or locale tables with rare overrides. • Native / systems: Keyword tables, default key bindings and built-in macros. • Audio / DSP / graphics: Factory presets or default material parameters. • Embedded: Build the default parameter block at compile time and patch a RAM copy only if needed.
Watch out: Return a read-only object, because one caller's change would affect everyone.
Seen in esbuild: 883d61c7c9 2020-05-25 Known globals are processed once and reused when the user defines nothing. User definitions are processed once when arguments are parsed and shared by all parsers, with the comment "Processing defines is expensive".
Where it doesn't help: when there are custom entries and about ten lookups for each entry: it gained only 1.10-1.41x over rebuilding • when there are custom entries but few lookups: a small overlay map was 1.3-760x faster than copying

### esbuild-028 — Find near matches by indexing every word with one character removed
Lens: lookup-tables · Source: esbuild
Principle: To suggest a correction for a one-character mistake, store each valid word under all its forms with one character deleted. Look up the unknown word itself and each of its own one-deletion forms.
Why it is faster: A lookup takes as many probes as the word has characters, whatever the size of the dictionary. An edit-distance comparison against every entry grows with the dictionary.
Applies elsewhere: Web / backend: Suggest corrections for option names, routes or search terms. • Native / systems: "Did you mean" hints in compilers and command-line tools. • Audio / DSP / graphics: Suggest parameter or uniform names when a script refers to an unknown one. • Embedded: Generate the index at build time for a serial command shell.
Watch out: The index holds one entry per character of the dictionary. The second probe also accepts some two-step differences, such as a character moved elsewhere, so treat results as suggestions.
Seen in esbuild: 89fa02125e 2022-01-20 Added this detector to warn about misspelled CSS properties, built on first use.
Where it doesn't help: for a small dictionary of about 30 words: a plain scan was 2-6x faster for each query • when few queries follow: building the index cost more than 200 scans at every dictionary size

### esbuild-033 — Generate the construct that the target runtime executes fastest
Lens: compiler-build · Source: esbuild
Principle: A code generator can choose among constructs that give the same result for valid programs. Measure them on every important runtime and avoid those with hidden per-access checks on hot variables.
Why it is faster: Block-scoped declarations need a check that the variable is initialised whenever the engine cannot prove it. A large bundle has thousands of captured top-level names, so the checks and their bookkeeping add up. Function-scoped declarations have none.
Applies elsewhere: Web / backend: Check the output of bundlers and transpilers for constructs that engines handle slowly. • Native / systems: Emit bounds checks or thread-safe initialisation only where they cannot be proven unnecessary. • Audio / DSP / graphics: Shader generators can choose the branch or select form per driver. • Embedded: Generate table lookups or switch statements depending on the target's fetch cost.
Watch out: Programs that rely on the removed check behave differently, so report violations at build time. Engines improve, so measure again from time to time.
Seen in esbuild: 09641c18f9 2020-10-20 Added an option for this. The release notes report that initialisation of a large private code base ran 10x faster in Safari, about 2sec against about 200ms. • 869e8117b4 2020-11-23 Made it always apply when bundling.

### esbuild-034 — Replace constant lookups with their values across module boundaries
Lens: compiler-build · Source: esbuild
Principle: If a named constant's value is known when code is generated, write the literal at each use. Collect the values per module during parsing and look them up while printing.
Why it is faster: A property load on an object from another module becomes a literal. The engine then needs no load or type check and can fold conditions built on it.
Applies elsewhere: Web / backend: Inline feature flags and environment values at build time so dead branches disappear. • Native / systems: Put constants in headers as compile-time values, or use link-time optimisation. • Audio / DSP / graphics: Specialise shaders with constant values instead of uniforms that never change. • Embedded: Use compile-time configuration rather than a table read from memory.
Watch out: The value must be truly constant. If modules are built separately, a changed constant requires rebuilding everything that uses it.
Seen in esbuild: b52096b84b 2021-12-21 Inlines enum constants across modules. The release notes measured a bundled TypeScript compiler at 3.45s before and 2.95s after, around 15%.

### esbuild-035 — Key per-item data by (owner, index) and store it as arrays of arrays
Lens: memory-layout · Source: esbuild
Principle: Give each item an id with two parts: the owner that created it and a dense index within that owner. Data about items then lives in one plain array per owner, held in an outer array.
Why it is faster: A lookup is two array loads with no hashing. Different elements can be written by different threads without a lock, which a hash map does not allow. Merging the tables of all owners is only a matter of placing their arrays in the outer array.
Applies elsewhere: Web / backend: Use (shard, row) ids for in-memory indexes built by parallel loaders. • Native / systems: Object files, compilation units and ECS archetypes can own dense local tables. • Audio / DSP / graphics: Address voices as (instrument, slot) and meshes as (scene, index). • Embedded: Use (device, channel) indexing into static arrays.
Watch out: Indexes must be dense within an owner, or the arrays waste space. Adjacent small elements written by different threads can still share a cache line.
Seen in esbuild: 23c40b1b6a 2020-01-15 In the first import, the symbol table is a two-level array; its comment says this was more efficient than a map in profiles, apparently because no hash is involved, and that it makes merging the files' tables trivial. • 36bcaac8b0 2020-05-20 A set of renamed symbols changed from a map to an array of arrays, so threads could mutate it concurrently while renaming nested scopes per file.

### esbuild-036 — Do not give each item a table sized by its global index
Lens: memory-layout · Source: esbuild
Principle: If every one of n items allocates an array indexed by global item number, only to use its own slot, total memory grows with n squared. Store the item's own part and assemble the outer array once.
Why it is faster: The waste is invisible at small n and dominates at large n, both as allocation and as memory the collector must clear and scan. Removing it changes the growth rate, not only a constant.
Applies elsewhere: Web / backend: Watch for per-tenant arrays or bitmaps sized by the largest tenant id. • Native / systems: Per-thread tables indexed by global object id have the same growth. • Audio / DSP / graphics: Do not give each track a full matrix row for every other track unless routes are dense. • Embedded: Replace per-node arrays of all node ids with a short neighbour list.
Watch out: Check memory at several input sizes, since a single small benchmark cannot reveal quadratic growth.
Seen in esbuild: 23c85697bf 2020-08-08 Removed the per-file outer symbol array, which was sized by source index. The release notes for that version give ~30% less memory for all builds from avoiding unnecessary per-file symbol maps, adding that the figures are likely accurate only for builds with many files. • bf0a802b29 2020-08-10 Removed another per-file map that was no longer needed.

### esbuild-037 — Store a mapping only where it differs from the identity
Lens: memory-layout · Source: esbuild · Also: Oxc
Principle: If a conversion is the identity for most of the data, store a flag or start position for the first deviation and keep a table only from there on. The lookup returns the input for everything before it.
Why it is faster: For ASCII text, the byte column equals the character column, so a full table would only repeat its own index. Leaving it out removes most of the memory and the garbage, and the lookup is one comparison.
Applies elsewhere: Web / backend: Store translations or overrides only for keys that differ from the default. • Native / systems: Sparse relocation, page and permission tables. • Audio / DSP / graphics: Keep a tempo map only for songs with tempo changes. • Embedded: Store calibration corrections only for channels that need one.
Watch out: Data dominated by exceptions costs slightly more than before. Queries at the end-of-line position need a defined answer. Decide first for each line whether it holds any wide character, and make a table only for those that do.
Seen in esbuild: 1c544de85d 2020-07-31 Column tables are created only from the first non-ASCII character of a line. The comment says the tables use a lot of memory and create a lot of garbage, and that the mapping is 1:1 for ASCII. • Also seen in Oxc (oxc-083): 4da17528ce 2026-11-09 Puts all tables into one list, so that each unusual line stores only its start in it. • 8dd76e4780 2024-08-06 Stores the tables of the rare lines separately and reduces the data per line from 32 to 8 bytes. • b8e67538f8 2024-08-05 Uses 32-bit offsets before that, 8 bytes less per line. • 42fa8ebbc2 2024-03-04 Assumes that each line is ASCII, reads it byte by byte, and starts a table only at the first other character.
Where it doesn't help: when about a third of the characters are non-ASCII: it mostly ran at 0.77-1.0x of a full table • when each short line has one such character: it gained at most 1.14x over a full table

### esbuild-038 — Store an optional index as a complemented integer whose zero value means absent
Lens: memory-layout · Source: esbuild · Also: Polars
Principle: Replace a pointer to an optional number with a 32-bit field that holds the bitwise complement of the index. A zero-filled record then means "no index", and index 0 is still valid.
Why it is faster: The field takes four bytes instead of a pointer plus a separate heap object. Reading it follows no pointer, and the collector has less to trace. Cleared memory is already correctly initialised.
Applies elsewhere: Web / backend: Use a sentinel in typed arrays rather than arrays of nullable objects. • Native / systems: Compact links in node pools and entity tables. • Audio / DSP / graphics: Optional modulator or parent indexes in voice and scene records. • Embedded: Records in zero-initialised RAM need no set-up code.
Watch out: The largest value cannot be represented. Wrap the encoding in accessors, since a raw read gives a plausible wrong number. A maximum value as the marker works too, and lets the list serve as an index buffer unchanged.
Seen in esbuild: b3ff8e9890 2021-02-19 Introduced an index type stored this way. The comment says a pointer has the same properties but takes more space and costs an extra traversal. • 940e992971 2020-08-10 Slot and chunk indexes in the symbol record are stored as the complement so that the zero value is invalid. • Also seen in Polars (polars-083): fc3c663a29 2024-03-05 Optional join indices changed from an optional integer to an index type with a reserved null value. • f24e50d3ba 2026-10-21 The state of an as-of nearest join stores its two optional positions in the same type.

### esbuild-049 — Turn garbage collection off in a process that is about to exit
Lens: allocation · Source: esbuild
Principle: A command that runs once and exits can let memory grow and leave cleanup to the operating system. Switch the collector off only in that mode. Keep it on for watch, server and multi-build modes.
Why it is faster: Tracing the heap uses cores and memory bandwidth to free memory that disappears at exit anyway. For large live structures, such as syntax trees, most of each trace finds nothing to free.
Applies elsewhere: Web / backend: Build steps and short serverless functions with a known memory ceiling. • Native / systems: Compilers and command-line tools can use a bump allocator and never free. • Audio / DSP / graphics: Offline renderers of short clips can keep everything until exit. • Embedded: Boot-time tools can allocate from a region that is dropped as a whole.
Watch out: Memory use is then total allocation, not live data. Set a limit at which collection resumes, or large inputs may run out of memory.
Seen in esbuild: c25c6073a5 2020-05-18 Disables the collector in build-and-exit mode; the commit says the speedup "is not insignificant". The release notes call it noticeable, and give 0.54s to 0.4s for the JavaScript benchmark across this release and the next. • 3a706d4b2d 2021-02-04 Keeps the collector on in watch mode. • 2030df11c7 2022-12-04 Keeps it on when there are multiple entry points. • 1965348fdb 2025-04-22 Fixed the detection so that `--watch=true` also counts as watch mode.

### esbuild-050 — Release per-job state when a job ends, including on cancellation
Lens: allocation · Source: esbuild
Principle: A long-lived process must drop everything tied to a job on success, failure and cancel. Remove map entries, stop timers, and drain channels so that blocked producers can finish.
Why it is faster: Leaked state makes each collection trace more data and eventually forces swapping or a restart. A producer blocked on a channel also keeps everything it references alive.
Applies elsewhere: Web / backend: Remove abort listeners, timers and request-scoped map entries in a finally block. • Native / systems: Use scoped cleanup for handles registered in global tables. • Audio / DSP / graphics: Release voices and scratch buffers when a note is stolen, not only when it ends. • Embedded: Return pool blocks on timeout paths as well as on success.
Watch out: Do not clear state that background work still reads. Test by running thousands of cancelled jobs and watching memory.
Seen in esbuild: a15bb51b32 2024-08-16 Clears the plugin data stash after each build. • 34c77ca570 2025-07-06 On cancel, drains the result channel so the producing goroutines can finish; the subject names a memory leak inside the bundler. • f38cbe6550 2023-12-18 Clears pending timers on stop.

### esbuild-055 — Encode delta-coded chunks from zero and fix only the first entry when joining
Lens: concurrency · Source: esbuild
Principle: Delta coding seems to force serial output because each value depends on the one before. Encode each chunk as if it started from zero and record its end state. When joining, re-encode only the first entry of each chunk against the previous end.
Why it is faster: Within a chunk, deltas do not depend on the starting value, so all entries after the first stay valid. The expensive encoding runs in parallel and the serial join does constant work per chunk plus a bulk copy.
Applies elsewhere: Web / backend: Build compressed posting lists or time-series blocks per shard, then concatenate. • Native / systems: Parallel encoders for sorted ids and debug line tables can use the same join. • Audio / DSP / graphics: Encode event lists or differential samples per segment and correct the first delta. • Embedded: Let two buffers be encoded independently and patch one field when sending them together.
Watch out: This works for plain differences. Adaptive models and entropy coders with running state need a reset at each boundary.
Seen in esbuild: 23c40b1b6a 2020-01-15 Source-map chunks are computed in parallel relative to the zero state. A second pass rewrites the first mapping of each chunk against the end of the previous chunk and copies the rest unmodified.

### esbuild-056 — Hold one lock for the whole operation when fine-grained locks cost more
Lens: concurrency · Source: esbuild
Principle: If an operation takes the same lock many times for short map lookups, try one lock around the entire operation. This can win when most calls are served from a cache and other parallel work fills the cores.
Why it is faster: Every acquisition moves a contended cache line between cores and may put a thread to sleep. One acquisition per operation removes most of that traffic and stops threads from computing the same missing entry. Parallelism in this step is lost, so it must be measured.
Applies elsewhere: Web / backend: An in-process cache that is read several times per request may do better with one guarded section. • Native / systems: Allocators, interners and path caches with short critical sections are candidates. • Audio / DSP / graphics: Take the parameter lock once per block, not once per parameter. • Embedded: One critical section around a short driver transaction costs less than one per register.
Watch out: A slow miss blocks everyone while the lock is held. The commit's own comment says the cause was not understood, so treat this as something to measure, not a rule.
Seen in esbuild: 5988fd7ae6 2020-08-16 Replaced the read-write lock around single accesses with one mutex per resolve. With lazy stat calls, the release notes give 1.01s to 0.22s for a build using a package with over 11,000 files. • 5660fcd3ed 2021-02-24 Added the comment that one benchmark "mysteriously runs twice as fast" with the mutex around the whole operation, with a warning to change it only after extensive testing.
Where it doesn't help: when 4 or 12 threads fill missing entries under the lock: fine locks ran 1.25-9.09x faster • when the caches are warm and mostly read: a reader lock was up to 5.4x faster

### esbuild-057 — Replace a collector thread and channel with a locked append
Lens: concurrency · Source: esbuild
Principle: If a background thread only receives messages and stores them in a list, let producers append directly under a mutex. Ask for the final list when all producers have finished.
Why it is faster: A channel send may wake another thread and requires a shutdown handshake. A short uncontended lock and an append do the same job in the producer's own time slice.
Applies elsewhere: Web / backend: Collect per-request warnings or metrics in a locked list. • Native / systems: Diagnostics in compilers and test runners rarely need their own thread. • Audio / DSP / graphics: Fine for loader and tool threads; keep locks out of the real-time audio callback. • Embedded: A short critical section around a ring buffer replaces a logging task and its stack.
Watch out: Under heavy contention, or when the consumer does slow work such as printing, a queue is still better. Do not hold the lock during output.
Seen in esbuild: 0540d3bea1 2020-06-19 The log's channel and goroutine became a mutex-protected append behind a callback.
Where it doesn't help: when 4 or 8 threads append many messages without other work: the channel was up to 1.82x faster, and private lists for each thread 8-11x faster than this

### esbuild-062 — Test for trivial work before starting a task
Lens: scheduling · Source: esbuild
Principle: If a cheap check on the caller's side can show that a work item will do nothing, skip it there. Do not let the task discover it.
Why it is faster: Starting, scheduling and joining a task costs far more than reading one or two fields. With many trivial items the overhead can exceed the real work.
Applies elsewhere: Web / backend: Do not enqueue jobs whose filter already excludes the record. • Native / systems: Skip empty ranges before submitting to a thread pool. • Audio / DSP / graphics: Leave silent voices or empty tiles out of the job list. • Embedded: Check for an empty queue before waking a task.
Watch out: The filter has to stay in step with the task's own rule. If they diverge, real work is skipped silently.
Seen in esbuild: 9522ed1a4b 2020-10-03 Parts that contain only an import resolved inside the bundle are filtered out first. The comment calls it "a performance hit to spin up a goroutine only to discover this later".
Where it doesn't help: when no items are trivial: it tied, 0.94-1.01x

### esbuild-063 — Poll a random slice each tick and always re-check recent changes
Lens: scheduling · Source: esbuild
Principle: To watch many items by polling, shuffle them and check a fixed fraction each tick, so that a full cycle takes a bounded time. Keep a short list of recently changed items and check those on every tick.
Why it is faster: Processor use is spread evenly instead of arriving in bursts, and the worst delay is a known number of ticks. Changes cluster on a few items, so the short list detects most of them within one tick.
Applies elsewhere: Web / backend: Health checks and feed refreshers can rotate through targets and favour recently changed ones. • Native / systems: Use it where change notifications are unavailable or unreliable, such as network mounts. • Audio / DSP / graphics: Refresh distant or idle objects in rotation and active ones every frame. • Embedded: Scan inputs in groups per tick and keep active keys in every scan.
Watch out: The maximum delay grows if ticks are late. Prefer system notifications when they are dependable.
Seen in esbuild: 94f89b8d85 2021-01-30 Watch mode checks every 100 ms: up to 16 recent items plus a random batch of at least 64 items or one twentieth of all items. A full scan therefore takes around 2 seconds for large projects.

### esbuild-068 — Send large payloads through a temporary file and small ones through the pipe
Lens: io · Source: esbuild
Principle: Choose the transport by size. Below a measured threshold send data inline; above it write a temporary file and send only the path. Fall back to the pipe if the file cannot be written.
Why it is faster: A pipe moves data in small fixed chunks, each with system calls and a switch between processes. File I/O moves large blocks per call and stays in the page cache. Creating a file has a fixed cost that only large payloads repay.
Applies elsewhere: Web / backend: Upload large job inputs to object storage and queue only the key. • Native / systems: Use shared memory or a file for large inter-process messages. • Audio / DSP / graphics: Pass long clips to a plug-in host by shared buffer, and short events by message. • Embedded: Use a direct memory transfer for blocks and register writes for short commands.
Watch out: The threshold depends on the system, so measure it. Clean up files after a crash and restrict access to sensitive content.
Seen in esbuild: 02f54dce09 2020-07-27 Inputs over 1 MB go through a temporary file. The comment says that on macOS the pipe can be 2x slower than a file because it writes in 8kb chunks, with a crossover of around 1mb on the author's machine.

### esbuild-069 — Register a remote callback only if needed, and filter on the near side
Lens: networking · Source: esbuild
Principle: When extensions live across a process boundary, send their filters to the caller at setup. Cross the boundary only when a filter matches or someone is actually listening.
Why it is faster: A round trip costs serialisation, system calls and a thread switch, and may carry the entire result. A local pattern test is far cheaper, and most events match nothing.
Applies elsewhere: Web / backend: Push subscription filters to the broker or database trigger. • Native / systems: Editor and debugger extensions can declare file patterns or breakpoint conditions up front. • Audio / DSP / graphics: Ask a plug-in host which parameters are observed before sending changes. • Embedded: Use hardware acceptance filters on a bus so the processor wakes only for relevant frames.
Watch out: The near-side filter must accept everything the remote side would. Differences between two pattern engines can lose events.
Seen in esbuild: 38c5be5b53 2020-07-09 The plugin interface puts all JavaScript plugins behind one proxy to minimise IPC traffic, and plugins must provide filters that are matched in the native process. • 9df9a6565b 2023-01-07 Start, resolve and load callbacks are registered only if a plugin defined them. • f0bff33d91 2023-01-16 The end-of-build message is skipped when nobody listens; it would otherwise send the contents of all outputs.

### esbuild-071 — Use synchronous module compilation in a command-line process
Lens: platform · Source: esbuild
Principle: Asynchronous loading keeps a user interface responsive. A command-line process has nothing else to do, so use the synchronous interface if the platform offers it and it is faster there.
Why it is faster: The asynchronous path may start a different compilation strategy, thread hand-offs and extra turns of the event loop. None of it helps if the only next step is to wait for the result.
Applies elsewhere: Web / backend: Build scripts and tests can load modules synchronously; pages should not. • Native / systems: Read start-up configuration directly instead of through an asynchronous runtime. • Audio / DSP / graphics: Load an offline renderer's processing module synchronously before the first block. • Embedded: Poll for a short start-up transfer if no other task can run yet.
Watch out: This is specific to a platform version, so measure again after upgrades. Browsers may refuse large synchronous compilation on the main thread.
Seen in esbuild: 8d395aa8c3 2020-08-16 Switched the command-line tool to synchronous WebAssembly construction. The commit gives about 1 second faster for `--version` in node v12.16.2.

### esbuild-072 — End the process explicitly when only optimisation work remains
Lens: platform · Source: esbuild · Also: uv
Principle: When the result has been written and flushed, exit at once. Do not wait for background compilation, idle pools or timers that serve only future work.
Why it is faster: A runtime may keep the process alive until background optimisation finishes, although the optimised code will never run. An explicit exit removes that tail from every call.
Applies elsewhere: Web / backend: Command-line scripts can close or bypass idle connection pools. • Native / systems: Skip the teardown of large heaps at exit when no destructor has an outside effect. • Audio / DSP / graphics: An offline renderer can exit after the file is flushed without releasing every voice. • Embedded: Enter sleep directly after the last transfer instead of waiting for idle timers.
Watch out: Exiting early can cut off piped output and skip cleanup of temporary files. Flush and finish those first.
Seen in esbuild: 9ea2076401 2021-01-25 Works around the runtime staying alive while a WebAssembly module is optimised. The release notes say that runs which should take a few milliseconds could take many seconds. • 351eb5b49b 2022-03-03 Added a tiny precompiled exit helper for 64-bit ARM Linux, so the early exit works there too. • Also seen in uv (uv-090): 576ba9c522 2024-07-03 The asynchronous runtime is shut down in the background before exit. Requests that had become unnecessary, notably slow name lookups in blocking threads, could hold up the end of a command noticeably.

### esbuild-073 — Install the real program in place of its launcher script
Lens: platform · Source: esbuild
Principle: Do platform selection once at install time. The command then starts the native program directly and does not start an interpreter that starts the program.
Why it is faster: An interpreter's start-up can take longer than a small job in the native program. The hop also adds a second process and an extra copy of the output streams.
Applies elsewhere: Web / backend: Call tools by path in scripts rather than through a package runner. • Native / systems: Remove shell wrappers that only set variables, or build the settings in. • Audio / DSP / graphics: Let a render farm start the renderer directly and not through a studio script. • Embedded: Boot into the application directly when no update is pending.
Watch out: Some package managers and shared folders between systems expect a script. Keep a working fallback.
Seen in esbuild: 6589c0bca3 2020-12-19 Runs the binary directly rather than through the wrapper script; the text says this can be over 6x faster. • 9e569c40f9 2021-09-22 Installs platform packages through optional dependencies, with an install step that still puts the executable in place of the script.
