# Problems: laziness (54)

Format: `page | problem | search words`. The page is ../<page>.md.

- bodies-that-may-not-shrink | A server packs response bodies before it sends them, and some of them (pictures, packed files) do not get smaller. | gzip, compress, content type, incompressible, deflate
- changes-wanted-by-two-scans | A short task that comes often and a long scan both need the parts that changed since their own last look; every write marks the part. | change detection, dirty bit, ecs
- cheapest-of-several-strategies | Try several strategies on the whole input and take the one with the lowest cost. | heuristics, cost model
- columns-copied-for-one-expression | Evaluate an expression that reads two columns on the selected rows of a batch with many columns. | projection, selection vector, column pruning
- constant-block-found-from-the-sums | Find out whether a block of sound samples holds a single value, before the best of the simple predictors is taken. | silence, rle, flac
- coordinate-nobody-reads-in-doublings | Multiply a point of a curve by a number: four doublings, then an addition from a table, again and again. | elliptic curve, scalar multiplication, projective
- copy-of-changed-image | Keep a second copy of a large two-dimensional buffer up to date after each round of writes. | shadow copy, dirty rectangle, tile, upload, texture
- coverage-along-a-slanted-edge | Find how much of each pixel of a row lies to the right of a slanted border. | anti-aliasing, rasterizer, signed area, glyph
- factor-for-each-coefficient | Multiply each coefficient of a block with a factor from a table by its position, when many coefficients are zero. | nonzero, dequantize, quantization, sparse
- few-items-of-a-matrix-product | Read some items of the product of two square matrices. | matrix multiply, dot product
- few-pages-of-a-file | Open a file and read about one page in a hundred, at known places. | mmap, pread, random access, page fault, madvise
- filter-settings-asked-at-each-block | A resonator needs two factors that are worked out from its settings; the settings seldom change, but could before each block. | coefficient, sincos, biquad, dirty
- filter-several-conditions | Keep the rows that pass three tests on three columns. | conjunction, selection vector, predicate, short circuit
- first-rows-when-the-first-column-is-sorted | Give the first 100 rows by day and time of a million rows that already arrive in the order of their days. | partial sort, prefix sort, top-k, incremental sort
- flat-guess-against-a-block | Add up the absolute or the squared differences between a block of 16 x 16 to 64 x 64 bytes and one single value. | sad, sum of absolute differences, dc prediction
- folders-above-sorted-names | For each of many names test whether every folder above it is a real folder. | symlink, stat, lstat, prefix cache
- format-shared-by-many-calls | Write many numbers with a parsed format that is kept, when the width may come from the call. | format string, printf
- functions-checked-now-and-built-later | Load a program text with many functions and translate those that are called. | lazy compilation, lazy initialization
- index-or-scan-for-a-small-part | Find the nearest vectors to a query in a part of a collection, when the parts have very different sizes. | brute force, ivf, knn
- inputs-that-mostly-fail-a-test | Decide for many inputs whether they show a pattern: six groups of 4 to 160 small tests each give a sum, and every sum must reach its limit. | cascade, classifier, early exit, object detection
- keep-the-last-rows | Keep the last n rows of a stream of batches, where each row must be converted. | ring buffer
- kernel-for-this-processor | Call the version of a function or kernel that suits the processor the program runs on. | cpuid, function pointer, runtime dispatch, ifunc
- last-matching-rows | Find the last few rows that pass a test. | zone map, late materialization
- last-matching-rows-stored-as-differences | Find the last few rows that pass a test, in a column that stores each value as the difference to the one before. | delta, checkpoint, scan
- lookups-rebuilt-between-passes | Run many passes over a list; each pass asks one or both of two lookups (uses of a value, entries of a block), and some passes change the list. | dirty flag, invalidation, use list
- metric-kept-under-a-name | Count events in a metric that has a name in a report. | handle, registry
- number-of-threads-for-a-job | Decide in each call of a routine whether one thread or all processors do the job. | startup, cpu count
- one-of-two-models-that-is-read | A function fits two models to the same items (a scale, and two end points), and its caller reads only one of them. | dead code, specialization
- one-small-file-of-a-remote-archive | A program needs one small file out of an archive that lies on a server; the directory of the archive stands at its end. | zip, range request, http, central directory, partial read
- operand-computed-again-or-stored | An operand such as sqrt(a) / b is read several times in a larger expression; work it out at each read, or once into memory. It has no side effects. | cost model, temporary, expression template
- pairs-shared-by-rows-of-signs | Search rows of signed inputs for pairs of inputs that occur in several rows, so that each pair is added only once. | hadamard, common subexpression, greedy
- parent-for-each-nearly-equal-row | Choose for each row of a table a full row that it differs from in a few entries only, and store the differences. | memcmp, prototype, clustering
- parts-of-a-picture-known-to-be-unchanged | Work on every tile of a picture that is mostly the same as the one before, and say which results changed. | dirty rectangle, damage, memcmp, tile hash
- pick-from-two-images-by-mask | A mask chooses between two pictures that must be computed first; the output takes each pixel from one of them. | blend, compositing, layer, bounding box, tile
- positions-indexed-after-a-match | After a match a compressor enters positions that the match covered into its hash table, so that later searches find them. | rolling hash, lz77, match finder
- ranking-of-ways-that-are-all-tried | Rank candidates by a cheap estimate, keep a fixed number of them and give each one a full trial. | scoring, pruning
- records-a-short-jump-apart | Read small records from a file; between two records some bytes are skipped. | seek, buffered read, pread
- rows-that-match-any-condition | Find the rows of a column store that meet at least one of several conditions; one of them, a search in a text, costs far more than the others. | late materialization, selectivity, predicate ordering
- rows-with-any-partner | Find the rows of a table that match at least one row of another one, under a condition that no index or hash table serves. | exists, semi-join, block nested loop
- rules-over-all-nodes | Run dozens or hundreds of checks over all nodes of a file; each check wants a few kinds of nodes only. | linter, visitor, bitmask, single pass
- slot-states-at-every-position | Write down the values of all slots at every position of a program, so that the state at any position can be read later. | snapshot, persistent, debug info
- smallest-and-largest-of-a-sorted-column | Find the smallest and the largest time among the rows that pass a filter, in a table that is stored in the order of the times. | zone map, min/max, metadata
- some-members-of-a-large-structure | A loop needs some or all members of structures of 32 to 512 bytes that lie in a buffer. | soa, aos, partial load, cache line
- state-of-a-paused-stream | Store the state of a search over a stream between two pieces of data, and load it when the next piece comes. | resumable, checkpoint, regex
- strings-reported-once | A filter gives candidates (place, string); report the first real place of each string. | prefilter, literal
- texts-that-share-a-beginning | Unpack a list of texts that is stored as "this many bytes of the text before, then this rest", and give the place and length of each text. | prefix compression, front coding, parquet
- tools-made-at-the-start | A program has 50 tools, each with a table of 256 numbers, and a run uses some of them. | binary size, startup, rodata, constexpr
- updates-that-only-one-column-needs | Apply a row of updates to a symmetric matrix, each of which is made from the current state of one column. | rank update, cholesky, blas, blocking
- values-counted-in-a-shared-scan | Several callers use one scan for the ends of records, but only one of them also wants the number of values in them. | optional, side result, specialization, callback, popcount
- voices-that-fade-after-their-release | Voices that were released fade out, and all places of the pool are worked out and added for every block. | polyphony, silence, active list, swap remove, envelope
- waiting-requests-that-are-cancelled | Take cancelled requests out of a queue and hand out the rest in order. | lazy deletion, tombstone, intrusive, linked list, semaphore
- weighted-sums-over-a-window-that-is-often-silent | Some weighted sums over the last W samples follow each new sample by its difference to the oldest one, also while the whole window is silent. | silence, running sum, sliding window, drift, audio
- words-that-end-in-a-zero | Cut words and numbers out of a text in a buffer, each for a function that wants a zero byte at its end. | tokenizer, null-terminated, c string, in-situ parsing, csv
- work-memory-filled-in-several-passes | Fill a large work area in one or more passes, as the hash of a password does, and leave no secret in it. | argon2, memory hard, page fault, huge page, zeroing

Pages in other lists that use a technique of this lens: 192. The lines of ../../index/laziness.md name them.
