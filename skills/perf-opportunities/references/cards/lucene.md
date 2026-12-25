# Lucene — technique cards (50)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### lucene-NNN " lucene.md

### lucene-001 — Find the best bit width with a histogram of widths and not with the largest values
Lens: algorithms · Source: Lucene
Principle: The question "how many values need more than `b` bits" depends only on the bit length of each value, and there are at most 33 lengths. Count the lengths once, then walk from the top until too many values would not fit.
Why it is faster: The pass over the block does one count of leading zeros and one increment per value, with no comparison whose result is hard to predict. A heap or a sort of the largest values has such branches in its inner loop.
Applies elsewhere: Web / backend: Choose a field width for a column from counts per bit length. • Native / systems: Pick a shift for fixed-point data. • Audio / DSP / graphics: Choose the block exponent of a block of samples. • Embedded: Pick a packet format from counts per value size.
Watch out: The sketch leaves out the rule that an exception must fit into one byte, which limits how far the width may drop. The count of bits for zero must be 0. Measured for this catalogue on a Ryzen 9 7900X: for one fixed number of exceptions, halving over the widths with vector counts ran at 0.92-5.05x of the histogram; the histogram suits a search for the smallest total size
Seen in Lucene: b44d64562f 2025-09-09 The encoder of blocks with exceptions fills a histogram of bit widths and accumulates it from the top. Before, it kept the largest values in a heap.

### lucene-008 — Start with all rows and remove the misses when most rows match
Lens: algorithms · Source: Lucene
Principle: If each row has exactly one value, the rows outside a range are the complement of those inside. When more than half of the rows match, start from a full set and visit only the rest.
Why it is faster: The work of the tree walk grows with the number of rows it reports. A range that covers 90 percent of the data needs one ninth of the visits this way.
Applies elsewhere: Web / backend: List active users by removing the few inactive ones. • Native / systems: Compute free blocks as the complement of used ones. • Audio / DSP / graphics: Repaint all tiles except the unchanged ones. • Embedded: Poll all channels except the masked ones.
Watch out: Rows without a value or with several values break the complement. The estimate must be cheap. Deleted rows have to be handled in the same way in both forms. Measured for this catalogue on a Ryzen 9 7900X: it ran at 0.97-1.04x of adding matches when 40% of the rows or fewer match
Seen in Lucene: 3404677e57 2017-01-18 Point range queries clear the documents that do not match if every document has one value and the estimate says that more than half match. • 5f09bb3fab 2021-12-03 If the ids of a leaf are stored as bits, removing them is an AND NOT with whole words.

### lucene-010 — Tighten inherited bounds with an exact pass every few levels
Lens: algorithms · Source: Lucene
Principle: When a tree splits a cell, the children can inherit the bounds of the parent, cut at the split. These bounds get loose in the other dimensions. Compute exact bounds from the data, but only on every fourth level.
Why it is faster: Tight bounds let the builder choose better split axes and let queries discard cells sooner. A full pass on each level would make the build slower. Every fourth level keeps most of the gain for a quarter of the passes.
Applies elsewhere: Web / backend: Refresh partition statistics after several splits. • Native / systems: Rebuild bounds in a spatial index during bulk load. • Audio / DSP / graphics: Refit a bounding tree in steps while splitting. • Embedded: Recalibrate a range now and then, not on each step.
Watch out: The gain depends on correlated or clustered dimensions; for one dimension the cut is already exact. The interval of four is a choice of the project. The leaves differ between both sides, so only the property "every point lies in its box" is the same. Measured for this catalogue on a Ryzen 9 7900X: queries on evenly spread points ran at 0.95-1.09x; exact bounds for the leaves only gained 1.03-1.32x on lines and clusters, against 1.07-1.39x
Seen in Lucene: 0295e281d0 2019-10-11 For trees with more than two dimensions, exact bounds of an inner node are computed every 4 splits to improve the quality of the tree.

### lucene-018 — After a mismatch, compute the smallest key that could match and jump to it
Lens: algorithms · Source: Lucene
Principle: A deterministic pattern knows at which character a key fails. Build the next larger string that does not run into a dead state, and seek to it in the sorted keys. Do not read all keys in between.
Why it is faster: Large groups of keys that share a failing prefix are skipped with one seek. The number of keys read depends on the pattern, not on the size of the dictionary.
Applies elsewhere: Web / backend: Filter keys of a key-value store by a pattern. • Native / systems: Search a sorted symbol table with wildcards. • Audio / DSP / graphics: Filter preset names with a pattern. • Embedded: Match topics in a sorted table.
Watch out: A seek costs more than reading the next key. Patterns that begin with a wildcard fail late, so a plain scan is better there. The states must be free of dead ends, or the target may not lead anywhere. Measured for this catalogue on a Ryzen 9 7900X: patterns that begin with a wildcard ran at 0.77-0.91x of a test of every key
Seen in Lucene: b679816a70 2010-04-06 A term enumerator for automata reads on while terms match. After a mismatch it seeks to the next string in order that does not enter a reject state. For parts of the pattern with loops it reads sequentially.

### lucene-019 — Translate the pattern into bytes once and match the encoded text directly
Lens: algorithms · Source: Lucene
Principle: Stored text is mostly UTF-8 while patterns are written in characters. Translate each character range of the pattern into sequences of byte ranges when the pattern is compiled. Then match on the bytes as they lie in memory.
Why it is faster: Each candidate would have to be decoded into characters before it could be tested, also when it fails at the first character. The translated pattern works on bytes, needs no buffer and stops at the first wrong byte.
Applies elsewhere: Web / backend: Match a filter on raw request bytes. • Native / systems: Search a file for a pattern without decoding it. • Audio / DSP / graphics: Compare tag text in its stored encoding. • Embedded: Test commands in the receive buffer.
Watch out: Large ranges become many byte sequences, so the pattern grows; the project merges them into an automaton. The sketch covers characters up to two bytes and valid text only. Case rules must be applied before the translation. Measured for this catalogue on a Ryzen 9 7900X: decoding one character at a time with an early end was often faster for one range per position (0.33-1.81x); byte ranges without a state table always lost
Seen in Lucene: 5b74a4ec61 2010-05-03 Automata for fuzzy, wildcard and regular expression queries work on whole code points and are converted to automata over UTF-8 bytes. Terms are then tested as bytes.

### lucene-020 — Turn a bounded edit distance into an automaton and remember its steps
Lens: algorithms · Source: Lucene
Principle: When one word is compared with many, a row of the distance table depends only on the row before and on where the current character occurs in the word. Clip all distances at the limit plus one. Then few different rows exist, and each can be a state of an automaton.
Why it is faster: A step becomes one lookup and not a loop over the word. A dead state ends the test early. The automaton can also be walked together with a sorted dictionary, so that words with a shared prefix share the work.
Applies elsewhere: Web / backend: Suggest corrections for a search word. • Native / systems: Compare a command with a large list of names. • Audio / DSP / graphics: Match short gesture sequences with small errors. • Embedded: Recognise noisy code words.
Watch out: The project uses tables that are computed in advance and do not depend on the word; the sketch fills a table per word on demand, which is simpler. The number of states grows fast with the distance, so this is for small limits. Measured for this catalogue on a Ryzen 9 7900X: for 100 words it ran at 0.7-1.25x of the full table, and a table near the diagonal reached 9.89-18x
Seen in Lucene: b679816a70 2010-04-06 Fuzzy queries use automata that accept all words within a distance, after an algorithm by Schulz and Mihov that is named in the source. It supports distances up to 2.

### lucene-023 — Start a merged index from the largest existing one and insert only the rest
Lens: algorithms · Source: Lucene
Principle: If an index is costly to build and allows insertions, do not build it from nothing when several parts are merged. Copy the index of the largest part, renumber its entries, and insert only the entries of the smaller parts.
Why it is faster: The cost of a build is dominated by one search per insertion. With one large part and a few small ones, which is the usual case, most insertions vanish.
Applies elsewhere: Web / backend: Combine search trees of shards by inserting the smaller one. • Native / systems: Merge hash tables into the largest. • Audio / DSP / graphics: Extend an existing bounding tree by a few objects. • Embedded: Update a stored lookup structure and do not rebuild it.
Watch out: The result differs from a fresh build, because the order of insertion differs. Quality can fall if this is repeated many times, or if many entries were removed. Copying with new numbers must keep the order rules of the structure. Measured for this catalogue on a Ryzen 9 7900X: with eight equal parts only 1.09-1.1x of the distances were saved
Seen in Lucene: 776149f0f6 2023-02-07 Merging nearest-neighbour graphs starts from the graph of one segment, whose nodes get new numbers. At this commit, the segment must have no deletions. • ef10476d98 2025-12-02 Segments with deletions can serve as the start too: deleted nodes are taken out, their links repaired, and some nodes moved to higher levels. The message says that this helps most when a single segment is merged.

### lucene-024 — Insert a small covering set first and place the other nodes next to it
Lens: algorithms · Source: Lucene
Principle: When a graph is merged into another, choose a small set of its nodes so that every other node has neighbours in the set. Insert the set with full searches. For each other node, begin the search at the places where its neighbours from the set have landed.
Why it is faster: The old graph already knows who is close to whom. A search that starts beside its goal visits few nodes. Only the small set pays for the long way from the entry point.
Applies elsewhere: Web / backend: Join two sorted trees with a finger that stays near the last position. • Native / systems: Merge two skip lists by placing tall nodes first. • Audio / DSP / graphics: Insert a mesh patch starting at known corner cells. • Embedded: Place new nodes in a routing mesh from their known neighbours.
Watch out: The choice of the covering set costs time too, so a greedy one is enough. Links in the old graph reflect the old data; if it was poor, the starts are poor. The sketch takes any covered node that is already placed as a start. Measured for this catalogue on a Ryzen 9 7900X: the covering set alone saved 1.02-1.04x; the gain of 1.48-1.59x needs a shorter result list for the nodes that start near their goal
Seen in Lucene: 3752dba9c5 2025-03-20 Smaller graphs without deletions are merged by a set of nodes that covers the rest. The set is chosen greedily by the number of neighbours it covers. • c50bc9523d 2026-10-26 Merging with several threads does the same, one graph after the other. The message says that the threaded merge did about 1.5 times the vector comparisons of the serial one before.

### lucene-025 — Ask each part for its likely share of the results, then go on where it was too little
Lens: algorithms · Source: Lucene
Principle: For the best k items over several parts, ask a part with a tenth of the data for about a tenth of k plus a safety margin. Merge the answers. If even the worst item of a part is good enough for the global result, the part may hold more: search it again, starting from what was found.
Why it is faster: The cost of a search grows with the number of results asked. With many parts, asking each for k items wastes nearly all of that work. The margin makes a second round rare.
Applies elsewhere: Web / backend: Ask shards for a share of the page and refill if needed. • Native / systems: Prefetch rows per partition in proportion to size. • Audio / DSP / graphics: Split a budget of particles over emitters by size, then correct. • Embedded: Read a share of samples per channel and top up.
Watch out: The estimate assumes that good items are spread at random. If the data is sorted by topic or time, one part holds most of them and needs the second round. The factor for the margin is a choice, 16 at this commit. Measured for this catalogue on a Ryzen 9 7900X: a margin of 16 asked for up to as many results as before with 5 parts and k 10; uneven parts gave 1.91-2.74x
Seen in Lucene: d279af1961 2025-05-05 Vector queries first collect a number per segment that follows from its share of the index and the spread of a binomial distribution. Segments whose results all compete are searched a second time, with the first results as starting points.

### lucene-026 — With a filter, score only allowed nodes and step over the others to their neighbours
Lens: algorithms · Source: Lucene
Principle: In a graph search with a filter, do not compute distances for nodes that the filter rejects. Take their neighbours in their place, up to a limit, so that the walk does not get stuck where few nodes are allowed.
Why it is faster: The distance is the costly part, and with a filter that passes 10% nine of ten results are thrown away. Reading a link list and testing a bit are cheap. The wider look keeps the allowed nodes connected.
Applies elsewhere: Web / backend: Follow links through hidden nodes in a social graph. • Native / systems: Search a route graph while skipping closed stations. • Audio / DSP / graphics: Step over culled nodes in a scene graph. • Embedded: Route through nodes that do not store the value.
Watch out: If nearly all nodes pass, the plain search is better. If almost none pass, an exact scan of the allowed ones is better. The bound on further steps is needed, or a strict filter makes each step explore much of the graph. Measured for this catalogue on a Ryzen 9 7900X: with 50% or 90% allowed it took 0.59-0.73x of the speed of scoring every node with vectors of 16 numbers; with 10% allowed it was 1.2-1.4x faster with 16 numbers and 3.0-3.3x with 768, since it reads many more links, which weigh less beside long vectors
Seen in Lucene: 0614fe9ebd 2025-02-13 A search for filtered queries follows ideas of an algorithm named Acorn. By default it is used if at most 60% of the vectors pass, and it looks at second neighbours only if enough of the direct ones were rejected.

### lucene-027 — Give an approximate search a budget and change to the exact scan when it is spent
Lens: algorithms · Source: Lucene
Principle: The exact answer costs one distance per allowed item. Give the approximate search this number as a limit on visited nodes. If it reaches the limit, stop it and scan the allowed items. If there are only k or fewer, scan at once.
Why it is faster: The walk is usually far cheaper than the scan, but with a strict filter it may visit most of the graph. The limit bounds the total at about twice the cost of the scan, without a prediction.
Applies elsewhere: Web / backend: Stop an index scan and read the table when it takes too long. • Native / systems: Change from probing to a full scan at a budget. • Audio / DSP / graphics: Stop a heuristic path search and use the exact one. • Embedded: Limit a clever decoder and fall back to a simple one.
Watch out: The work of the first attempt is lost. The limit needs a cost unit that holds for both ways. If the number of allowed items is unknown, it must be counted first, which here means to collect the filter as bits. Measured for this catalogue on a Ryzen 9 7900X: with 50% or more allowed it changed nothing; choosing the scan before the search, when the count is known, was 3.0-5.3x faster at 2% or fewer
Seen in Lucene: 8ca372573d 2022-02-17 Vector queries with a filter pass the number of matching documents as a visit limit and run an exact search if it is reached. The message bounds the visited documents at roughly twice the cost of the exact filter.

### lucene-028 — Start a search from results that another method has already found
Lens: algorithms · Source: Lucene
Principle: If a cheap method, such as a keyword search or the last query, gives items that are probably near the goal, use them as the starting points of the graph search. Skip the descent from the general entry point.
Why it is faster: The way from the entry point to the right region costs many distance computations. Good starting points also give a high bar at once, so that poor candidates are dropped from the first step.
Applies elsewhere: Web / backend: Start a similar-items search from the last clicked item. • Native / systems: Start a tree search at the last leaf. • Audio / DSP / graphics: Start motion search from the vector of the neighbour block. • Embedded: Start a tuning loop from the stored last value.
Watch out: Poor starting points in a wrong region can trap an approximate search there, so keep the normal entry point if the hints are doubtful. The results then depend on the hints, which makes tests harder. Measured for this catalogue on a Ryzen 9 7900X: with a long result list good hints gained only 0.99-1.11x
Seen in Lucene: 34f0453283 2025-01-15 New vector queries take a second query whose results serve as entry points. The message names hybrid search, where keyword and vector results are both wanted, as an example.

### lucene-029 — Store per block the few inputs that could give the best score
Lens: algorithms · Source: Lucene
Principle: The score rises with the frequency and falls with the length of a text. For each block, keep only the pairs of frequency and length that no other pair beats in both. The maximum score of the block is the maximum over these pairs.
Why it is faster: A search can skip a block if its best possible score is too low. Storing pairs and not a finished score keeps the index valid when the formula or its parameters change. Usually only a few pairs remain.
Applies elsewhere: Web / backend: Store price and rating pairs per page for any ranking. • Native / systems: Store the best cost candidates per block for a planner. • Audio / DSP / graphics: Store loudness and length extremes per clip block. • Embedded: Store the few worst cases per log block.
Watch out: The formula must be monotonic in both inputs, also after rounding. The maximum is an upper bound for a block, not a value to show. If all entries differ, many pairs remain and a limit on their number is needed. Measured for this catalogue on a Ryzen 9 7900X: a finished maximum per block is 41.5-396x faster if the formula never changes
Seen in Lucene: f410df8113 2018-01-31 An index format can store such pairs with its skip data. The collector of pairs keeps an array with the highest frequency for each of the 256 common length codes. • af680af77f 2018-05-02 The interface hands out the raw pairs instead of finished scores, so the scorer computes the maximum. • cfac486afd 2019-07-09 Exact phrases derive their pairs from those of their terms.

### lucene-030 — Skip all candidates whose best possible sum cannot reach the list of the best
Lens: algorithms · Source: Lucene
Principle: Keep the score of the k-th best result as a bar. Order the terms by their next document. Add up the maximum scores in this order until the sum reaches the bar. The document of that term is the first that can qualify, so move the terms before it there directly.
Why it is faster: Common terms have low maximum scores, so documents that contain only them are never looked at. The bar rises during the search, and more and more is skipped. This gives the exact best list; only the total number of matches is unknown.
Applies elsewhere: Web / backend: Rank products by several weak signals. • Native / systems: Find the best rows for a sum of indexed scores. • Audio / DSP / graphics: Rank clips by a sum of tag weights. • Embedded: Combine votes of several detectors for the top few.
Watch out: All scores must be positive. Ties must be handled in one way: here a sum equal to the bar loses, since the earlier document wins. With float sums the bound must be rounded up. Sorting the terms per step can cost more than it saves for many terms. Measured for this catalogue on a Ryzen 9 7900X: for frequent terms or terms alike it ran at 0.34-0.48x of adding up every document
Seen in Lucene: 4fc5a872de 2017-12-07 Disjunctions use this algorithm, named WAND, when the exact number of hits is not needed. • 4fb7e3d02c 2018-02-15 The maximum per block replaces the maximum of the whole list, which gives sharper bounds.

### lucene-031 — Let only the strong terms produce candidates and look up the weak ones
Lens: algorithms · Source: Lucene
Principle: Sort the terms by their maximum score. The weak ones at the front, whose maxima together stay below the bar, cannot lift a document into the list alone. Take candidates from the other terms only, and look up a weak term only if the candidate could still reach the bar with it.
Why it is faster: Weak terms are the frequent ones, so most of their entries are never read. Compared with a method that sorts the terms at each document, there is much less work per candidate, because the split changes only when the bar rises.
Applies elsewhere: Web / backend: Rank by strong signals first and add weak ones for finalists. • Native / systems: Drive a join by the selective index and probe the others. • Audio / DSP / graphics: Choose voices by loud parts and test quiet ones last. • Embedded: Decide by the main sensor and read others only if needed.
Watch out: The sketch tests every document for the strong terms; real code walks their lists. The order by maximum is only a rule of thumb: a strong and frequent term may be better placed among the weak ones. Measured for this catalogue on a Ryzen 9 7900X: for frequent terms or terms alike it ran at 0.67-0.89x of adding up every document; a test before each further list helps
Seen in Lucene: 503ec55973 2022-07-02 Disjunctions of two terms use this method, named MAXSCORE, with maxima per block. • 8703e449ce 2023-06-20 It becomes a scorer that works on windows of documents and is used more widely. • 611bbbd951 2023-10-24 If the strongest term is needed for any hit, the scorer intersects it with the next one.

### lucene-036 — Ask how far the current run of matches goes and take it in one step
Lens: algorithms · Source: Lucene
Principle: Give the iterator a method that returns the end of the run of consecutive matches at the current position. If the run is excluded, jump to its end. If it is included, pass it on as a range.
Why it is faster: Sorted or clustered data has long runs. Without the method, a run of a million ids costs a million steps in both lists. The method may always answer "one", so each source can implement it only where it is cheap.
Applies elsewhere: Web / backend: Skip a deleted range of keys at once. • Native / systems: Skip holes in a sparse file. • Audio / DSP / graphics: Skip transparent spans in a scan line. • Embedded: Skip a run of masked channels.
Watch out: The answer may be too short but never too long. With a condition that needs a check per entry, the approximation's run says nothing about real matches. The project tests this and uses the run only without such a check. Measured for this catalogue on a Ryzen 9 7900X: on a bitmap with 1% of the rows excluded at random it ran at 0.73-0.77x of single steps, on a sorted list with runs of 1 to 20 rows at 0.18-0.84x; with half or more of a bitmap excluded at random or in runs of about 20, whole words of the remaining rows were 1.6-3.0x faster
Seen in Lucene: a039d907c5 2025-06-06 The iterator over documents with a value answers how far its current run goes. • 182208e84b 2025-07-23 The scorer for exclusions uses the answer to jump over a run of excluded documents.

### lucene-038 — Treat an optional part as required once the rest alone cannot reach the bar
Lens: algorithms · Source: Lucene
Principle: A query has a required part and an optional one that only adds score. When the maximum of the required part falls below the bar, a result must contain the optional part too. From then on, walk through the intersection.
Why it is faster: The intersection is driven by the rarer list and skips all other documents. The rule is tested per block with maxima per block, so it takes effect in some blocks earlier than in others.
Applies elsewhere: Web / backend: Require the second tag once enough good hits are found. • Native / systems: Turn an outer join into an inner one when a limit is reached. • Audio / DSP / graphics: Require a second cue once the first alone is too weak. • Embedded: Require a second sensor once the threshold rises.
Watch out: The bar must only rise during a search. Equal scores must be treated as in the plain form; here the earlier document wins, so equality with the bar is a loss. Measured for this catalogue on a Ryzen 9 7900X: no gain (0.94-1.23x) if every fifth row has the optional part and k is large, or the bar stays low
Seen in Lucene: 49e3cca77f 2018-08-08 The scorer for required plus optional clauses does this per block and also skips blocks whose sum of maxima is too low.

### lucene-041 — Merge the short lists into a bit set and keep the few long ones as they are
Lens: algorithms · Source: Lucene
Principle: For a union of many lists, keep the 16 longest apart in a small heap of iterators. Pour all others into one set. The union of both parts supports jumps.
Why it is faster: Reading a long list in full is the costly part, and it is wasted if another condition lets the search jump over most of it. The short lists are cheap to read, but too many for a heap. List lengths usually follow a steep curve, so 16 lists hold most of the entries.
Applies elsewhere: Web / backend: Combine a few popular tags lazily and the rare ones eagerly. • Native / systems: Union index scans with a mix of sizes. • Audio / DSP / graphics: Combine a few long tracks with many short clips. • Embedded: Combine a few big event lists with many tiny ones.
Watch out: If all matches are read anyway, the plain set is faster. Finding the 16 longest needs the lengths, which should be known without reading the lists. Measured for this catalogue on a Ryzen 9 7900X: with 60 long lists and 100 jumps it ran at 0.18-0.30x of a heap over all lists, because the 44 long lists beyond the 16 were read in full; with many jumps one bitmap was faster
Seen in Lucene: c6667e709f 2023-02-28 Prefix, wildcard and range queries over terms use an iterator over the 16 most frequent terms and a set for all others. The message says that queries that read most matches can get slower.

### lucene-043 — Find a nearly largest entry through the number of leading zeros
Lens: algorithms · Source: Lucene
Principle: Keep 64 slots and a word that marks the used ones. Put an entry at the slot given by the leading zeros of its weight, or at the next free one. The first used slot then holds an entry of nearly the largest weight.
Why it is faster: Both operations are a few bit instructions and not a walk through a heap. An exact order is not needed when the goal is only to prefer large entries.
Applies elsewhere: Web / backend: Prefer the fullest batch to send. • Native / systems: Pick a page with much free space. • Audio / DSP / graphics: Choose a large free block for textures. • Embedded: Pick a high priority class through one bit word.
Watch out: The result is only roughly the largest: entries that move to a later slot because of a collision come out later. Weights must not change while an entry is inside. Measured for this catalogue on a Ryzen 9 7900X: if the entry can stay in place while it grows, a binary heap whose top is changed in place ran 1.58-1.82x faster
Seen in Lucene: 803d131fd0 2021-06-16 The pool of indexing buffers prefers large ones, so that they reach their limit first. The message reports about 4% fewer flushes on one data set and no clear change of the indexing rate.

### lucene-046 — Give similar records neighbouring numbers by repeated halving
Lens: algorithms · Source: Lucene
Principle: Split the records into two halves. For each record, estimate how many bits its terms would save in the other half. Exchange the records with the largest gains until nothing improves. Repeat this inside each half.
Why it is faster: Lists of ids are stored as gaps. If records with common terms are neighbours, the gaps get small and whole blocks get dense or empty. Queries then also skip more blocks.
Applies elsewhere: Web / backend: Order products so that similar ones share a page. • Native / systems: Cluster rows before writing a column file. • Audio / DSP / graphics: Order meshes so that common materials are neighbours. • Embedded: Order log records so that they compress well.
Watch out: The work is large, so it fits data that is rarely rewritten. It destroys any other order, such as by time. Rare terms can be left out to save memory. The gain is an estimate from logarithms, not the real size. Measured for this catalogue on a Ryzen 9 7900X: with one width per block, or records that already arrive by topic, the size did not fall (0.89-1x)
Seen in Lucene: 39f3777886 2023-09-14 A tool renumbers documents by recursive graph bisection, with at most 20 rounds per level and no partitions below 32 documents. The message says that this improves size and query speed at a higher indexing cost.

### lucene-047 — Find the best completions by following the cheapest path first
Lens: algorithms · Source: Lucene
Principle: Store in each node of a prefix tree the lowest cost below it. For a prefix, keep a queue of open nodes ordered by this cost. Always continue at the cheapest one. The first k complete words are the answer.
Why it is faster: A short prefix can have a million completions, of which ten are shown. The stored cost is exact for the best word below a node, so no node is opened that cannot lead to a result.
Applies elsewhere: Web / backend: Suggest search terms while typing. • Native / systems: List the top entries below a tree node. • Audio / DSP / graphics: Find the closest colours in a tree. • Embedded: Choose the most likely word on a small keyboard.
Watch out: A changed cost must be carried up to the root, so the tree suits data that is rebuilt as a whole. Filters on the results can force the search to look at many more words. Break ties by a fixed rule. Measured for this catalogue on a Ryzen 9 7900X: filters that pass few words made it slower than a scan (0-0.54x); following each cheapest path straight down was 1.64-2.68x faster
Seen in Lucene: a519b630ee 2012-02-19 A suggester stores costs in an automaton and searches the cheapest paths first; its queue is limited to the number of wanted results.

### lucene-052 — Stop an approximate search when its best list has not improved for a while
Lens: laziness · Source: Lucene · Also: Caffeine
Principle: Count how many rounds in a row added almost nothing new to the list of the best results. If the count passes a limit, stop.
Why it is faster: The usual end condition continues until no candidate can beat the worst result, which spends most of the time at the end for few or no improvements. Easy queries stop early while hard ones go on.
Applies elsewhere: Web / backend: Stop loading suggestions when the list stays the same. • Native / systems: Stop a random search when the best cost is stable. • Audio / DSP / graphics: Stop adding light paths when the pixel is stable. • Embedded: Stop calibrating when the estimate has settled.
Watch out: This may miss results that need a long way through a poor region, so test the loss of accuracy. The project counts the accepted results per node; the sketch compares the lists. Both settings depend on k. A rare long run can go on from its saved state instead of starting again.
Seen in Lucene: 525bf34bfd 2025-04-02 A collector for graph searches ends the search when the share of unchanged results stays above a threshold for more than a number of nodes in a row. It is used by a query class of its own. • Also seen in Caffeine (caffeine-083): f4265b5112 2026-12-07 Shortens the fuzz tests on each push from five to two minutes. The message says that edge coverage was complete within 92 s on the JDK 11 machines and that two minutes reached 93 to 99% of the features of five. A weekly run of an hour continues from saved inputs.

### lucene-053 — Do not build an index for a part so small that a scan costs the same
Lens: laziness · Source: Lucene
Principle: Compute how many items a search through the index would visit. As long as this is about as many as the part holds, store the items only and scan them. When the part grows past the limit, build the index from the stored items.
Why it is faster: Many small parts are written and soon merged into larger ones, so their index is thrown away. Skipping it speeds up writing, and searching loses nothing.
Applies elsewhere: Web / backend: Search short lists without an index. • Native / systems: Keep small tables in memory without a tree. • Audio / DSP / graphics: Test few objects directly, without a bounding tree. • Embedded: Scan a short table and sort it only when it grows.
Watch out: Many small parts that each need a scan add up. The build after the limit makes one insertion slow. The threshold is a setting; the project's default compares against 100 results at this commit. Measured for this catalogue on a Ryzen 9 7900X: the expected number of visits is a low limit: a scan still answered 1.04-2.24x as fast as the graph at 1,000 to 3,000 vectors
Seen in Lucene: 4a7c9c2780 2025-10-22 A segment gets a graph only if it has more vectors than a search is expected to visit. While documents are added, vectors are buffered and replayed into the graph builder once the limit is passed.

### lucene-063 — Widen the window until the cost of setting it up is spread over enough work
Lens: amortization · Source: Lucene
Principle: If each window needs some setup, count the windows and the useful items. If the average falls below a target, double the minimum window size. If it is reached, go back to the smallest size.
Why it is faster: The best window size depends on the data. Small windows give sharp bounds, but with few items the setup dominates. The counter finds the balance at run time without a model of the data.
Applies elsewhere: Web / backend: Grow the batch size of requests while batches are nearly empty. • Native / systems: Join small extents before issuing reads. • Audio / DSP / graphics: Grow the block size of a mixer while setup dominates. • Embedded: Lengthen a polling interval while few events arrive.
Watch out: Larger windows have looser bounds, so an upper limit on the size is needed. A single dense stretch resets the size, and this can alternate. The last border must be the end of the data. Measured for this catalogue on a Ryzen 9 7900X: little change (0.92-1.28x) if all terms are frequent or mixed
Seen in Lucene: bb3f182251 2024-10-22 The scorer for disjunctions asks for at least 32 candidates per term and window on average, and doubles the minimum size up to its inner window size if there are fewer.

### lucene-067 — Remember the bucket of each entry between counting and moving
Lens: caching · Source: Lucene
Principle: A distribution sort needs the bucket of an entry twice: once to count and once to move it. If computing the bucket means following a pointer, write the bucket number to a spare array in the first pass.
Why it is faster: The counting pass already misses the cache to fetch the byte. The moving pass jumps around in the array; with the stored number it touches only two dense arrays and does not fetch the keys again.
Applies elsewhere: Web / backend: Partition rows by a computed key and keep the partition number. • Native / systems: Sort pointers to records by a field. • Audio / DSP / graphics: Bin triangles into tiles in two passes. • Embedded: Sort log records in flash by a field read once.
Watch out: The project moves entries in place, so there the stored numbers are swapped together with the ids; the sketch moves to a new array. If the bucket is a cheap function of the entry itself, the extra array does not pay. Measured for this catalogue on a Ryzen 9 7900X: it ran at 0.69-0.99x if the bucket is cheap to compute; copying the bytes in number order first was 1.34-1.66x faster at 8 million
Seen in Lucene: d4583567e9 2023-11-10 The sort of the term hash uses the free half of its own table as space for the bucket of each entry. The table is at most half full, so no memory is allocated.

### lucene-077 — Classify the cells of a grid once and test points through a table
Lens: lookup-tables · Source: Lucene
Principle: Lay a grid over the bounding box of a shape. For each cell, store whether it lies inside, outside or on the border. For a point, look up its cell and run the exact test only for border cells.
Why it is faster: The exact test grows with the number of edges. Most points fall into cells that are completely inside or outside, so one table access answers them. The grid is computed once per query.
Applies elsewhere: Web / backend: Test map markers against a region. • Native / systems: Filter rows by a geographic area. • Audio / DSP / graphics: Test the mouse against a complex shape. • Embedded: Check a position against a zone on a tracker.
Watch out: For few points, the grid costs more than it saves. The answer for a cell must never be wrong, so in doubt a cell counts as border. Coordinates that wrap around need care. The shape must lie inside the box. Measured for this catalogue on a Ryzen 9 7900X: 100 points ran at 0.14-0.58x, points near the border gained nothing; edges listed per strip were often faster
Seen in Lucene: 74240be0f5 2017-01-30 Queries for points in a polygon compute the relation of the polygon to a grid of cells first. Distance queries already had such a grid of up to 64 cells per side.

### lucene-080 — Fill the queue with placeholders so that it is always full
Lens: branching-fast-paths · Source: Lucene
Principle: A queue for the k best results starts with k entries that lose against everything. Each candidate is then compared with the top entry only. Remove the placeholders that remain at the end.
Why it is faster: The test whether the queue is full runs for every hit although it is false only k times. Without it, the loop has one comparison. Entries are overwritten in place, so no object is created per hit.
Applies elsewhere: Web / backend: Keep the ten best suggestions while typing. • Native / systems: Track the k largest rows of a scan. • Audio / DSP / graphics: Keep the loudest partials of a frame. • Embedded: Keep the five highest readings in a fixed array.
Watch out: A real score equal to the placeholder is lost. For large k and few hits, filling and draining costs more than it saves. The count of real entries must be tracked or derived, as in the last line. Measured for this catalogue on a Ryzen 9 7900X: if hits hardly fill the queue it ran at 0.25-0.86x
Seen in Lucene: d4f9809520 2009-05-09 The queue for hits can be filled with sentinel objects of negative infinite score, and the collectors for documents in order overwrite the top entry.

### lucene-086 — Process one list for a whole window before you go to the next list
Lens: cpu-microopt · Source: Lucene
Principle: Take a window of candidates into arrays of ids and scores. Then go through the lists one after the other, and for each apply its contribution to all candidates in the array.
Why it is faster: Switching between lists for each document means a virtual call, another state and unpredictable branches every time. A loop over one list has a steady pattern, its data stay in the cache, and the score formula runs over an array and can be vectorised.
Applies elsewhere: Web / backend: Compute features column by column for a page of results. • Native / systems: Evaluate a predicate for a batch before the next one. • Audio / DSP / graphics: Run each effect over a whole audio block. • Embedded: Filter one channel fully before the next.
Watch out: If a candidate could be dropped early, this does work that the other order avoids, so remove hopeless candidates between two lists. The window must fit into the cache. The order of float additions must stay the same if results are compared.
Seen in Lucene: 3dad852c1c 2025-05-22 Scorers return a batch of documents and frequencies, and the scores are computed over arrays. • b5e79a345f 2025-05-25 The two scorers for the best hits evaluate each clause for the window before the next one. The message says that another scorer has done so for exhaustive queries before.

### lucene-090 — Store vectors as small integers and correct the product with one stored sum
Lens: cpu-microopt · Source: Lucene · Also: ggml Vulkan
Principle: Map the range of the values to 0..=127 or 0..=255. The product of two such vectors differs from the real product by terms that depend on one vector each. Compute the term per vector when it is stored, and add it to the integer result.
Why it is faster: One byte per value needs a quarter of the memory of a float, so four times as many vectors fit into the cache or RAM. Integer products of bytes run in wide vector instructions. The correction costs one addition per comparison.
Applies elsewhere: Web / backend: Shrink embeddings in a browser index. • Native / systems: Store feature columns in bytes for a first filter. • Audio / DSP / graphics: Store impulse responses in small integers. • Embedded: Run a small model with integer weights.
Watch out: Outliers stretch the range and make the steps coarse, so clip at a quantile. Results are approximate; compare the best candidates again with full values if the order matters. All vectors that are compared must use the same range or a formula that handles different ones. On a graphics processor, packed dot instructions, one scale per block of 32, ran 1.94-4.97x faster than floats (RX 6800 XT). Measured for this catalogue on a Ryzen 9 7900X: the whole-number product ran at 0.72-3.23x of floats; its sure gain is a quarter of the memory
Seen in Lucene: f2bf5339e5 2023-10-24 A format stores vectors in 7 bits per value with a common range from quantiles, and an offset per vector that corrects the product. It is used for searching and building the graph. • 1e8a146876 2025-03-25 The conversion from floats is vectorised. The message shows 235.0 operations per millisecond before and 3,153.4 after, about 13 times as many. • Also seen in ggml Vulkan (ggmlvk-030): a8a1f33567 2025-03-31 Adds matrix products with the packed integer dot product and a shader that quantizes the second matrix to 8 bits. • 02c1813517 2025-09-01 Does the same for matrix-vector products, tuned by vendor; one 8-bit format was left out on newer NVIDIA GPUs. • 0b06dcc03d 2026-12-16 Extends it to five formats with one and two bits. On an Intel A770M one model processed prompts at 619 instead of 444 t/s, single-format 8B models gained 138 to 165%, decoding speed did not change. Perplexity stayed within 1% of the CPU reference. • ee3a81919c 2026-12-08 Turns the integer way off for matrix-vector products on Mali, where it is slower than the float way.

### lucene-091 — Unpack the query once and leave the stored values packed during the product
Lens: cpu-microopt · Source: Lucene
Principle: If two 4-bit values share a byte, unpack the query once before the search. Write the product so that it takes the low and the high half of each stored byte directly. Lay out the unpacked query so that both halves are read in order.
Why it is faster: Unpacking each stored vector into a buffer means an extra pass with writes and reads. A mask and a shift inside the loop work on registers only.
Applies elsewhere: Web / backend: Filter on a packed column without decoding it. • Native / systems: Compare packed flags in place. • Audio / DSP / graphics: Mix 12-bit packed samples directly. • Embedded: Compute checksums on packed sensor values.
Watch out: This couples the arithmetic to the storage format, so a new format needs a new function. Values with an odd count need a padded last byte. Measured for this catalogue on a Ryzen 9 7900X: over unpacking into an array on the stack it gained 0.99-2.74x; the packed form is fastest with bytes multiplied in pairs
Seen in Lucene: e40e1086f5 2024-05-01 The product of 4-bit vectors gets a form for one packed side, tied to the way they are stored. The message says that packed search is now faster than unpacked search on ARM, and still a bit slower with AVX2 and AVX-512.

### lucene-101 — Collect ids in a list first and change to a bit set at a threshold
Lens: memory-layout · Source: Lucene
Principle: The number of matches is unknown when collecting starts. Append ids to a plain array. If the array grows past a small share of the id space, pour it into a bit set and go on there. At the end, sort the array and remove duplicates.
Why it is faster: A bit set must be cleared and later scanned over its full size, which is a waste for ten matches in millions. The array costs in proportion to the matches. The threshold keeps its memory below that of the bits.
Applies elsewhere: Web / backend: Collect matching user ids from several filters. • Native / systems: Gather dirty pages before a flush. • Audio / DSP / graphics: Collect touched tiles of a brush stroke. • Embedded: Record changed cells until a full map is cheaper.
Watch out: The array may hold duplicates, so its length overstates the result and may cause an early change. Reserve space per batch, not per id, to keep the test out of the inner loop. Measured for this catalogue on a Ryzen 9 7900X: with more than one id in 200 it ran at 0.8-1.35x of bits from the start; for sets passed along a graph, with more than one id in 1,000, at 0.44-0.90x
Seen in Lucene: ac8c26c8e0 2015-07-09 A builder starts with an integer buffer and upgrades to a bit set when the number of entries passes 1/128 of the id space. This is meant for many short lists. • 4fa2b29b20 2016-05-02 The builder reads index statistics. If each document has only one value, there can be no duplicates and it skips their removal; else it corrects its size estimate.

### lucene-102 — Fill leaves completely so that child positions need no pointers
Lens: memory-layout · Source: Lucene
Principle: If a static tree is built with full leaves and a fixed split rule, the number of leaves in each subtree follows from arithmetic. Then a node needs no child pointers. Write the nodes in the order of a walk and store only the split value and the size of the left subtree in bytes.
Why it is faster: The index gets smaller and is read front to back while descending to the left. A small index stays in the cache or can be read from the file directly.
Applies elsewhere: Web / backend: Ship a static lookup tree in one buffer. • Native / systems: Build a read-only sorted index in a file. • Audio / DSP / graphics: Store a bounding tree in depth-first order. • Embedded: Put a decision tree into flash without pointers.
Watch out: An insertion would shift everything, so this fits data that is written once. The sketch keeps the split values in leaf order; the project writes them in the order of a depth-first walk. With equal values across a border, the search must look at both sides. Measured for this catalogue on a Ryzen 9 7900X: no gain at 10,000 points (0.92-1.01x); children at 2i+1 and 2i+2 were 0.96-1.2x as fast but need more memory
Seen in Lucene: 5e8db2e068 2016-12-04 The index of the point tree in memory becomes one packed byte array, in which a node stores its split value as a difference to the parent and the size of its left half. • 96c47bc850 2020-05-02 All leaves but one are now full, and the default leaf size drops from 1,024 to 512 points.

### lucene-104 — Fill a large bit filter first and fold it to the right size afterwards
Lens: memory-layout · Source: Lucene · Also: Apache Arrow
Principle: If the number of keys is not known in advance, start with a large bit array whose size is a power of two and take positions with a mask. When all keys are in, fold the array: position `i` moves to `i` modulo the smaller power of two. The result equals a filter built with the small size.
Why it is faster: The keys need not be stored or hashed again. Folding is one OR per word. The memory that is written to disk fits the real number of keys.
Applies elsewhere: Web / backend: Build a filter for a stream of unknown length. • Native / systems: Build a filter during a file write and shrink it at the end. • Audio / DSP / graphics: Reduce a hashed presence map before upload. • Embedded: Merge filters of different sizes from several nodes.
Watch out: The project picks the size from the number of set bits and a wanted share of them; the sketch counts keys, which is simpler. It works only if the position is the hash under a mask, not a modulo by an arbitrary size. Folding cannot make a filter larger. Measured for this catalogue on a Ryzen 9 7900X: a first filter 64 times too large ran at 0.1-0.77x of keeping all hashes, 20 million keys at 0.64-0.81x. When the block comes from the high hash bits, filters of neighbouring sizes can be merged by OR-ing neighbouring blocks.
Seen in Lucene: ad2cefee00 2012-08-02 The filter has sizes whose masks are all ones and can be reduced after filling: every set bit is projected with the smaller mask. • Also seen in Apache Arrow (arrow-004): 108240fd60 2026-06-11 Added folding to the Parquet writer. It estimates the fill after each fold as one minus the square of the empty share, takes the eighth power as the error rate and stops before the target would be exceeded. Blocks are chosen from the high part of the hash, so equal shares of the hash range land in adjacent blocks. An empty filter shrinks to the minimum of 32 bytes.

### lucene-105 — Group sorted keys into blocks by shared prefix and index only the prefixes
Lens: memory-layout · Source: Lucene
Principle: Cut the sorted keys into blocks of some dozens of keys that share a prefix. The index in memory holds one short prefix per block. The block holds only the parts of the keys behind the prefix.
Why it is faster: The index has one entry for dozens of keys, and the entry is short, so it stays in fast memory. A lookup reads one block. A key whose prefix is not in the index is rejected without reading a block.
Applies elsewhere: Web / backend: Store a large translation table as pages with prefixes. • Native / systems: Build a string index with a small top level. • Audio / DSP / graphics: Group samples of a library by path prefix. • Embedded: Search a sorted name table in flash through a small index.
Watch out: The sketch always makes one block per small group; the project joins small groups in the block of the parent and cuts large ones. Scanning in the block needs a decoder for the parts, whose cost grows with the block size. Measured for this catalogue on a Ryzen 9 7900X: blocks found through separators were smaller and, for paths, faster (1.15-1.43x); 3,000 paths gained nothing
Seen in Lucene: b7846ffaa1 2011-08-20 The new term dictionary makes blocks of 25 to 48 entries that share a prefix. The prefixes form a transducer in memory, and small groups stay as nested blocks.

### lucene-108 — Pad a file so that large arrays start at a page or cache-line border
Lens: memory-layout · Source: Lucene
Principle: Before writing a large block of vectors, move the file position up to the next multiple of the alignment. Store the real start position in the header.
Why it is faster: A mapped file has the alignment of its offsets. If vectors start at an odd place, wide loads cross cache lines more often than needed. A start at a page border also keeps a block from sharing its first page with other data.
Applies elsewhere: Web / backend: Align sections of a binary asset for typed arrays. • Native / systems: Align pages of a database file with those of the disk. • Audio / DSP / graphics: Align vertex data to the needs of the driver. • Embedded: Align tables in flash with erase or cache blocks.
Watch out: If the size of a vector is not a multiple of the line, only the first one is aligned. Many small blocks waste much space at large alignments. Container files that embed the file must keep the alignment too. Measured for this catalogue on a Ryzen 9 7900X: it gained 1.08-1.14x for 768 floats in cache with 4 lanes; with AVX-512, in memory, and for bytes or 100 floats the middle was 1.0x
Seen in Lucene: 8a8ef48821 2026-10-16 Vector data of all encodings starts at a multiple of 4,096 bytes. Before, it was 64 bytes for floats, which a comment called optimal for certain ARM machines, and 4 bytes for the other encodings.

### lucene-110 — Give each heap node three children to make the heap flatter
Lens: memory-layout · Source: Lucene · Also: Go, .NET, OpenCV
Principle: Store a heap in an array with three or four children per node. The children of a node lie next to each other. When an element sinks, find the smallest child in a short loop and go one level down.
Why it is faster: The heap has fewer levels, so fewer cache lines are read and fewer moves are done per operation. The additional comparisons happen inside one cache line and are cheap for plain numbers.
Applies elsewhere: Web / backend: Speed up a priority queue of timers. • Native / systems: Merge many sorted runs. • Audio / DSP / graphics: Order open nodes in a path search. • Embedded: Keep timers in a flat heap on a small processor.
Watch out: With costly comparisons, two children are better, because the total number of comparisons rises. The parent formula must fit: (i - 1) divided by the number of children for a heap that starts at 0. Place the array so that the four children of a node lie in one cache line. Measured for this catalogue on a Ryzen 9 7900X: with rising scores and k 10 four children ran at 0.22-1x of two; three children changed little
Seen in Lucene: ac90517c17 2025-09-02 The collectors for the best hits change from a binary heap of integers to one with three children per node. • Also seen in Go (golang-006): fcf6a7e5ce 2013-08-21 Gives the timer heap four children per node. In the table of the message the changes run from 36.51% faster (stopping timers, 4 processors) to 0.68% slower. • Also seen in .NET (dotnet-174): 826aa4f784 2021-02-15 Added the priority queue with four children per node. The array layout is documented in its comments. • Also seen in OpenCV (opencv-097): e700fa430a 2026-11-16 The inpainting queue uses the parent index (pos - 1) / 4 and 16-byte nodes. It allocates three spare nodes in front of the first one, which puts each group of four children at a multiple of 64 bytes from the start of the block.

### lucene-111 — Count in a hash map when hits are few, and in an array when they are many
Lens: memory-layout · Source: Lucene
Principle: Before counting by category, compare the number of matching rows with the size of the data. If only a small share matches, use a hash map from category to count. If not, use an array with one counter per category.
Why it is faster: With millions of categories, the array costs its allocation, its clearing and a scan for the top entries, even for ten hits. For many hits, the array is faster per update because it needs no hashing.
Applies elsewhere: Web / backend: Count tags of a small search result. • Native / systems: Choose hash or array grouping from the estimate. • Audio / DSP / graphics: Count colours of a small region sparsely. • Embedded: Count event types of a short log with a small table.
Watch out: The test uses the number of hits because the number of different categories is not known. Rows with several categories shift the balance. A map that stores plain integers without boxing is needed for the gain. Measured for this catalogue on a Ryzen 9 7900X: counters that stay, with a list of the used ones, were faster for few hits (1.78-4.27x) but need memory for all categories
Seen in Lucene: 77e6e291bf 2017-11-01 Facet counts use a hash map from integer to integer if fewer than 10% of the documents match.

### lucene-112 — Store children directly before their parent and join by position
Lens: memory-layout · Source: Lucene
Principle: Write a parent and its children as one block of neighbouring rows, with the parent last. Mark parents in a bit set. The parent of a row is the next set bit, and its children begin after the previous one.
Why it is faster: The join needs no key, no hash table and no lookup. Both sides are read in the same order, so the search for matching children can also jump over whole families.
Applies elsewhere: Web / backend: Store comments together with their post. • Native / systems: Cluster order lines with their order. • Audio / DSP / graphics: Store sub-meshes next to their object. • Embedded: Store samples directly before their record header.
Watch out: A change of one child means that the whole block is written again. The block must stay together when data is merged or sorted. Only one such hierarchy is possible per table. Measured for this catalogue on a Ryzen 9 7900X: against a stored parent number for each child the marks ran at 0.88-1.82x and took 21-30 times less memory
Seen in Lucene: 4a3b510739 2011-06-28 A new module joins parents and children that were indexed as one block of documents.

### lucene-114 — Store the few exceptions and not the many normal rows
Lens: memory-layout · Source: Lucene
Principle: If less than about one percent of the rows are deleted, keep a sparse set of deleted rows. Otherwise use one bit per row. For a block of matches, clear the bits of the deleted rows and touch nothing else.
Why it is faster: The sparse set is smaller by the share of empty blocks. Work on it follows the number of deletions and not the number of rows, so words without deletions are not even read.
Applies elsewhere: Web / backend: Send only the unselected rows of a large selection. • Native / systems: Store null rows as a short list. • Audio / DSP / graphics: Store muted voices as exceptions. • Embedded: Keep a list of bad blocks in place of a full map.
Watch out: Two forms need twice the tests. If the share of exceptions grows, change the form. The meaning of the bits is reversed between the two, which is easy to confuse. Measured for this catalogue on a Ryzen 9 7900X: with 1% or more deleted at random it ran at 0.21-0.82x of one bit per row
Seen in Lucene: 0117034991 2025-11-25 Live documents are held as a sparse set of deleted ones if at most 1% are deleted. The title gives up to 8 times less memory. • 25c489a9ba 2026-09-10 Both forms apply their mask to a window in words. The message says that since the change before, each set bit had needed a call.

### lucene-116 — Use a plain array during the busy phase and pack it afterwards
Lens: memory-layout · Source: Lucene · Also: astc-encoder
Principle: If a table is read at random very often during one phase and then kept for a long time, build it as a plain array of integers. Pack it to the smallest width when the phase ends.
Why it is faster: Each access to a packed table needs shifts, masks and often a second load. During the phase this is paid for every row. Afterwards, size matters more than speed, because the table stays in memory.
Applies elsewhere: Web / backend: Compress session data only when it becomes idle. • Native / systems: Build a block in plain form and encode it at the end. • Audio / DSP / graphics: Pack a mesh after editing. • Embedded: Pack a calibration table after the calculation.
Watch out: For a short time, more memory is in use, in the very phase that is often short of memory. If the table is dropped right after the phase, packing is not needed at all. Measured for this catalogue on a Ryzen 9 7900X: with 16 million entries or 0.1 reads per entry it ran at 0.97-1.22x
Seen in Lucene: de92f115a3 2026-05-15 The map from old to new document numbers stays an array of integers during a flush and is packed before it is stored with the segment. • Also seen in astc-encoder (astcenc-094): 64f16638f0 2022-05-09 Moves packing and scrambling of the weights to the step that writes the block; the encoder keeps all weights as plain numbers from 0 to 64. • 0a3269f9de 2022-11-11 Does the same for the colours. The message gives about 1% better speed at the cost of an extra set of tables. • 226a641861 2020-10-06 Returns both the plain and the packed block from one pass, so that a block is not packed and unpacked again on its way out.

### lucene-128 — Put several small parts into one task and give large parts their own
Lens: scheduling · Source: Lucene · Also: Bevy
Principle: Sort the parts by size. A part above a limit becomes a task of its own. Collect smaller ones into a group until the group reaches the limit or a maximum number of parts.
Why it is faster: A task has a fixed cost for queueing, waking a thread and merging its result. With one task per tiny part this dominates. Large parts still run in parallel.
Applies elsewhere: Web / backend: Batch small uploads into one job. • Native / systems: Group small files into one compaction task. • Audio / DSP / graphics: Group small meshes into one job. • Embedded: Group short jobs for one wake-up of a core.
Watch out: One very large part still decides the total time, so split it if the format allows this. The limits depend on the cost per row, which differs between queries. Measured for this catalogue on a Ryzen 9 7900X: for parts of 200,000 rows the last task ended at 0.75-1x the speed; cutting parts into equal shares balances better (counted). Housekeeping jobs for each type can be one job that walks a table of functions, so overhead stops growing with the types.
Seen in Lucene: 87e936f1bb 2019-04-22 Segments are assigned to threads in groups with at most 250,000 documents, give or take the last one, and at most 5 segments. Before, each segment had a thread. • Also seen in Bevy (bevy-126): ae9775c83b 2024-04-13 Updates all event types from one system through a registry of function pointers. The message reports that the cost of the first schedule of a frame fell by over 80% in many_foxes and many_cubes, measured with system spans on. • Also seen in Bevy (bevy-132): 4ca8cf5d66 2024-04-04 Queues small tables and archetypes during parallel iteration and gives each group to one task.

### lucene-131 — Merge tiny new parts before readers open them, with a time limit
Lens: scheduling · Source: Lucene
Principle: When a new view of the data is opened, choose very small parts and merge them at once. Wait for this up to a time limit. If it takes longer, open the view with the unmerged parts and let the merge go on.
Why it is faster: Each search has a fixed cost per part. Many threads produce many tiny parts at each refresh, and every query pays for them until a later merge. A merge of tiny parts is done in little time.
Applies elsewhere: Web / backend: Combine small cache fragments before publishing. • Native / systems: Compact small delta files before a snapshot. • Audio / DSP / graphics: Combine small meshes when a level is opened. • Embedded: Merge small records when a log is mounted.
Watch out: Opening takes longer, up to the limit. Deletions that arrive during the merge must be applied to its result. A merge that finishes late must not change a view that is already open. Measured for this catalogue on a Ryzen 9 7900X: one buffer for all threads gives as few parts without a second write; with one thread nothing changes, and large flushes delay the view (counted)
Seen in Lucene: 8294e1ae20 2020-08-24 Opening a reader can merge small segments first, with a configurable time limit.

### lucene-132 — Put the entry that allows a skip directly in front of the block it describes
Lens: io · Source: Lucene
Principle: A skip structure over a long list tells the last key and the length of each block. If two levels are enough, write each entry in front of its block, and an entry for a group of blocks in front of the group, not in a table at another place.
Why it is faster: A reader that moves by small steps reads forward through one stream. It touches no other memory region, needs no second cursor and no lookup of where the table starts. The price is that very long jumps take one step per group.
Applies elsewhere: Web / backend: Write a small header with the length before each chunk of an export file. • Native / systems: Prefix each record group with its last key and size. • Audio / DSP / graphics: Write seek data between the frames of an audio file. • Embedded: Store the last time stamp before each page of a log.
Watch out: Readers that need everything must step over the entries. Jumps over most of a huge list are slower than with a tree of many levels. The writer must buffer a group to know its size. Measured for this catalogue on a Ryzen 9 7900X: jumps of 1,000 ids ran at 0.4-0.87x of a table apart, of 100,000 at 0.07-0.1x without a second level
Seen in Lucene: 87ba4a1258 2007-05-31 Skip data gets several levels, stored apart from the postings. • b4a8810b7a 2024-07-31 Skip data moves into the postings, with two levels: one entry per block of 128 documents and one per 32 blocks. The message reports that advancing by small steps gets a bit faster, and that queries which need no skip data and long jumps get slower.

### lucene-135 — Write merged data once and build the index from the finished file
Lens: io · Source: Lucene
Principle: Split a merge into two steps. First write the merged data for all fields and close the file. Then open that file and build the index by reading from it. Do not write a temporary copy for the build.
Why it is faster: The build needs random access to the merged data, which is why a temporary file was written before. The final file has the same content, so half of the writes and of the disk space go away.
Applies elsewhere: Web / backend: Build a search index from the uploaded file and not from a copy. • Native / systems: Build filters from the finished table file. • Audio / DSP / graphics: Compute peak data from the rendered file. • Embedded: Verify and index a log block after writing it once.
Watch out: The writer must be able to finish the data part before the index part, so formats that mix both in one file need another layout. A failure in the second step must remove the finished first file as well. Measured for this catalogue on a Ryzen 9 7900X: reading rows from the old parts writes as little, but each read must first find its part (counted)
Seen in Lucene: 733141ec45 2026-04-28 Merging vectors now has two phases: the flat vectors of all fields are written first, and the graphs are built from the written file afterwards. The title says it prevents writing vectors twice.

### lucene-137 — Keep small new files in memory until they must be durable
Lens: io · Source: Lucene
Principle: Decide at the creation of a file, from its expected size, whether it stays in memory. Limit the total. Write the files to disk only when durability is asked for or the file system is closed.
Why it is faster: Frequent refreshes create many tiny files that are merged and deleted soon after. If they live only in memory, they are never written at all. Large merges go directly to disk.
Applies elsewhere: Web / backend: Hold short drafts in memory before the store. • Native / systems: Keep small runs in memory before the first level on disk. • Audio / DSP / graphics: Keep preview renders in memory. • Embedded: Collect small records in RAM before a flash write.
Watch out: After a crash, all files that were not synced are lost, so the calling code must rely on sync only. Files must be looked up in both places. The size at creation is an estimate and can be wrong. Measured for this catalogue on a Ryzen 9 7900X: with a sync after every flush it saved only 1.05x of the bytes (counted)
Seen in Lucene: 3525ba940f 2011-05-17 A new directory class caches flushed segments and small merges in memory and writes them out when they are synced.

### lucene-141 — Ask for prefetching less often when the data was in memory each time
Lens: io · Source: Lucene · Also: Mesa
Principle: Count consecutive hits: calls that found the data already loaded. After many, call only every 256th time. A miss sets the counter back. All users of the file share the counter.
Why it is faster: A system call for each read is wasted if the file is in memory. The counter turns this cost off for warm files. The occasional call notices when the data has been evicted.
Applies elsewhere: Web / backend: Ask for updates less often when nothing changed. • Native / systems: Leave out cache hints on warm tables. • Audio / DSP / graphics: Check loaded assets less often. • Embedded: Poll a sensor less often after equal values.
Watch out: After an eviction, up to 255 reads per reader are not announced. The shared counter is changed without a lock, so an increment can be lost, which does no harm here. Give readers different start values so that they do not check at the same time. Measured for this catalogue on a Ryzen 9 7900X: if pages are often missing it makes as many calls as a test before every announcement (counted) If one answer is always safe to assume, assume it after a few equal answers and ask again only after a relevant event.
Seen in Lucene: dd32676954 2026-01-27 Clones of an input share one counter of consecutive hits; before, each had its own. • 781025d6fe 2026-11-13 After a miss, calls are left out again only after 1,024 hits in a row, and then every 256th call still checks. A comment gives the reason: a missed prefetch costs far more than a check. • Also seen in Mesa (mesa-029): 32658eec43 2026-10-12 The threaded context stops asking the driver about busy buffers after 8 busy replies until the next flush. For three tests the message gives 366.2 / 1962.0 / 496.1 to 396.1 / 2009.9 / 548.0 frames per second with zink and smaller gains with radeonsi. • 5475a6fe18 2021-09-08 Zink stops looking for cached descriptor sets of a kind for a shader program after 50 misses in a row and builds them directly. The caching code was deleted in 2022.

### lucene-142 — Order the sections of a file by size, smallest first
Lens: io · Source: Lucene
Principle: When several files are packed into one, sort them by length and write the small ones first.
Why it is faster: Small sections usually hold metadata that every use needs. Next to each other they share a few pages, so the first page loaded brings the next sections along. Between large sections, each would need a page of its own.
Applies elsewhere: Web / backend: Put small critical styles first in a bundle. • Native / systems: Put page directories next to each other. • Audio / DSP / graphics: Put all headers at the start of an asset pack. • Embedded: Place small settings in one flash page.
Watch out: Size is only a rough sign of how often a section is used. If the real use is known, order by that. Sections with alignment rules leave gaps between them. Measured for this catalogue on a Ryzen 9 7900X: if use does not follow size it saved only 1.01-1.31x; putting the used sections first saves more (counted)
Seen in Lucene: f45e096304 2023-04-26 Files inside a compound file are ordered by size. The message says that this can help when parts of the small, often used files are held in the cache.

### lucene-145 — Pack a block for its common values and patch the few large ones afterwards
Lens: compression · Source: Lucene
Principle: A few outliers should not set the width of a whole block. Choose a smaller width, pack only the low bits of every value, and add a short list with position and high bits for the values that did not fit.
Why it is faster: Most of the size of a block comes from the width times the number of values. The list costs two bytes for each exception. Decoding stays a plain loop without decisions, followed by a very short loop over the exceptions.
Applies elsewhere: Web / backend: Compress response sizes where a few are huge. • Native / systems: Pack column values with rare outliers. • Audio / DSP / graphics: Store residuals of a predictor with a few large errors. • Embedded: Send readings with rare spikes in short frames.
Watch out: Prefix sums over patched gaps need the patch step first, which stops some combined loops. Data without outliers gains nothing. The number of exceptions must fit its field, and positions must fit a byte. Measured for this catalogue on a Ryzen 9 7900X: blocks without outliers kept their size within 4%, and reading ran at 0.92-1.29x of plain packed gaps, in one of two runs up to 1.98x
Seen in Lucene: 7755cdf03f 2019-11-18 The new postings format packs 128 values per block with at most 3 exceptions, whose high bits go into a byte each. • fd79f9737a 2021-03-30 The limit rises from 3 to 7 exceptions per block. • fbbdc62913 2021-04-14 The gaps between document ids also use the format with exceptions. In the current format, document ids are packed without exceptions again; frequencies and positions keep them.

### lucene-152 — Write numbers with the high bits first where a later step shares prefixes
Lens: compression · Source: Lucene
Principle: Neighbouring entries often have similar numbers, such as offsets in a file. If the numbers become byte strings in a structure that shares common prefixes, write the most significant group of bits first.
Why it is faster: With the low bits first, similar numbers differ in the first byte and share nothing. With the high bits first, they agree in their first bytes, which are then stored once near the root.
Applies elsewhere: Web / backend: Build sort keys for a key-value store. • Native / systems: Store addresses in a prefix tree. • Audio / DSP / graphics: Encode time stamps before a byte-wise compressor. • Embedded: Encode counters in keys of a flash store.
Watch out: Reading needs the same number of steps. Numbers of different length share little. This form is not ordered as bytes for numbers of different length, so it is no sort key by itself. Measured for this catalogue on a Ryzen 9 7900X: with 3,000 entries only 1.04-1.09x was saved
Seen in Lucene: 4f01de2a2d 2023-10-10 File positions in the index of the term dictionary are written with the high bits first, so that outputs share more bytes. The change log gives about 14% less size for the index file.

### lucene-153 — Pack text with a small alphabet into six bits per character with plain loops
Lens: compression · Source: Lucene
Principle: Lower-case letters, digits and a few signs fit into 64 codes. If a block contains almost only these, store each character in six bits, and list the rare others with their position. Try this simple packing before a general compressor.
Why it is faster: The size falls by a quarter for sure on such data. Packing and unpacking are short loops with shifts and masks on fixed positions, which compilers vectorise. A general compressor must find repeats, which short strings do not have.
Applies elsewhere: Web / backend: Pack ids or slugs in a cache. • Native / systems: Pack symbol names in a sorted table. • Audio / DSP / graphics: Pack note names or tags in a project file. • Embedded: Pack display texts in flash.
Watch out: The mapping from characters to codes is a separate step, which the sketch leaves out. Too many exceptions make the packing useless, so give up early. In the project the change also cost index time, which a later change reduced. Measured for this catalogue on a Ryzen 9 7900X: against plain bytes storing ran at 0.17-0.99x and reading at 0.23-0.92x; the gain is a quarter of the size
Seen in Lucene: b283b8df62 2020-01-24 Blocks of term suffixes use such a packing if all bytes lie in two ranges of 32 codes each. It stores 4 characters in 3 bytes, and the message says it decompresses very quickly because the JVM vectorises it.
