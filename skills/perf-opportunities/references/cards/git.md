# Git — technique cards (18)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### git-NNN " git.md

### git-001 — Keep chains of differences short
Lens: algorithms · Source: Git
Principle: Storing each version as a difference to another one saves space, but a read has to follow the whole chain. Beyond a modest depth the space hardly shrinks, while every read gets slower. Choose the depth from measurements of both.
Why it is faster: The space saved by one more level falls quickly; the cost of a read grows with each level. Writing happens once, reading many times.
Applies elsewhere: Web / backend: Write a full snapshot after every few dozen events in an event-sourced store. • Native / systems: Limit the number of incremental backups that a restore must read. • Audio / DSP / graphics: Set the distance of key frames so that seeking in a video or automation curve stays quick.
Watch out: The right depth depends on how reads and writes are mixed and on the cache of bases in between. In the snippet a plain number stands for a version; real differences are byte edits, and a full copy can also replace a difference that turned out larger than it. Measured for this catalogue on a Ryzen 9 7900X: a full copy every 10 versions (mesen2-103) was read 1.58-2.50x as fast as chains of at most 10, but took 6.87 against 4.90 MB
Seen in Git: 07e7dbf0db 2016-08-11 Lowers the default depth of the aggressive repack from 250 to 50. For linux.git, all with a search window of 250 and best of 3, the size grew by 1.2% (967 to 979 MB), while listing all objects took 21.6% less time and a content search 17.7% less; for git.git the numbers were +1.7%, -5.2% and -26.3%.

### git-002 — Make a choice pay for the depth it uses up
Lens: algorithms · Source: Git
Principle: When a greedy search builds chains with a depth limit, comparing sizes alone picks deep bases early and runs into the limit. Lower the allowed size in proportion to the depth that is already used, for the first candidate and for each better one.
Why it is faster: Shallow bases leave room for later items to attach, so more items end up as differences at all. Readers also follow fewer steps on average.
Applies elsewhere: Web / backend: When assigning jobs to servers, charge for the queue length already there, not only for the transfer cost. • Native / systems: In a log-structured store, prefer merges that keep the number of levels low even if they write a bit more. • Audio / DSP / graphics: When picking a reference frame, prefer one near a key frame unless the deep one is clearly smaller.
Watch out: The weight is a heuristic. Test it on real data, because the total can grow when the penalty is too strong. The snippet leaves out a small constant that the project subtracts from the first limit. Measured for this catalogue on a Ryzen 9 7900X: reads were slower than with the smallest difference and the same limit: 0.73-0.97x with 50 steps, 0.88-0.99x with 10
Seen in Git: c83f032e09 2007-07-12 Extends a bias by depth, which was applied only to the first attempt for an object, to all later attempts. The message reports slightly faster repacks, smaller packs and no more peak at the maximum depth, without numbers.

### git-004 — Extend a match to its real end before splitting it into records
Lens: algorithms · Source: Git
Principle: If the output format limits the length of one copy record, do not stop comparing at that limit. Find the full length first, then write as many records as needed.
Why it is faster: Each stop costs a new hash lookup and a new walk over the bucket. With a thinned index the lookup can even fail, although the data goes on matching.
Applies elsewhere: Web / backend: When a sync protocol has a maximum part size, find the whole unchanged range first and cut it afterwards. • Native / systems: Coalesce a run of dirty pages completely, then split it by the maximum size of a write. • Audio / DSP / graphics: Find the full length of a silent or constant region before writing it in blocks.
Watch out: Keep a stop for enormous matches if the comparison itself must stay short. The project also stops searching for better candidates once a match is long enough. Measured for this catalogue on a Ryzen 9 7900X: records of up to 65,535 bytes gained nothing in size; with 255 bytes a table of equal rows shrank from 5.92 to 5.02% but took 0.21-0.22x of the speed
Seen in Git: 843366961c 2007-05-25 Removes the 64 KB bound from the comparison of blocks and writes several copy records for one long match. A reporter's pack is expected to shrink from 92 to 75 MB, says the message; on the Linux kernel repository, packs and repack times got slightly smaller.

### git-005 — Put likely partners next to each other, then search a small window
Lens: algorithms · Source: Git
Principle: To find good pairs among millions of items, do not compare all of them. Compute a cheap key that is close for items likely to be alike, sort by kind, key and size, and compare each item only with its neighbours in a sliding window.
Why it is faster: All pairs grow with the square of the count. A window makes the cost linear, and a good key keeps the useful partners inside it.
Applies elsewhere: Web / backend: Find duplicate customers by sorting on a phonetic key and comparing neighbours only. • Native / systems: Sort chunks by a similarity hash before a compressor with a limited window reads them. • Audio / DSP / graphics: Order textures or samples by family and size, so that shared dictionaries work.
Watch out: The key decides the quality. If unlike items get the same key, the window fills with useless partners; if alike items get distant keys, they never meet. Several passes with different keys can help. Measured for this catalogue on a Ryzen 9 7900X: a window of 10 still missed pairs: 15.3 and 7.76% of the size against 13.8 and 7.49% with all pairs tried
Seen in Git: dca924b450 2025-01-27 Adds a second function for the key made from a path. The old one weights only the last sixteen non-blank characters, so files with the same name in different folders collided; the new one mixes in each folder level. • fc62e033cd 2025-01-27 Lets the user choose between the two. On git.git both gave 127 MB, in 129 s and 112 s; repositories with many files of equal names gain more, as the message explains. • 70664d2865 2025-05-16 Adds an option that first compares only versions of the same path, given out in groups, and then makes the usual pass over the sorted list. A later message shows, for a repository with many colliding names, 439 MB with the old key, 162 MB with the new one and 143 MB with groups by path.

### git-018 — Stop a two-sided walk when one side has run dry
Lens: algorithms · Source: Git
Principle: To find common ancestors, two marks spread from two starting points through a graph. As soon as no waiting node carries only the first mark, or none only the second, no new meeting point can appear. This needs an order in which every node is visited before its ancestors.
Why it is faster: Without this test the walk goes on through the shared history, which is often almost everything. The side with fewer own nodes decides the cost.
Applies elsewhere: Web / backend: When comparing two versions of a document tree, stop when one side has no private changes left. • Native / systems: Use it for the nearest common ancestors in build or type graphs. • Audio / DSP / graphics: Find where two routes in a signal graph meet without walking to the output.
Watch out: Without a reliable order, a node can be reached again later by a longer path, and the early end gives wrong answers. The snippet recounts the queue each time for brevity. Measured for this catalogue on a Ryzen 9 7900X: only 1.00-1.10x as fast when one version was old, 1.08-1.16x for two recent ones; cheap marks gained more
Seen in Git: 02d7ba092d 2026-08-11 Ends the walk when one side is exhausted, within the part of the history that has level numbers. • 56c9056e30 2026-08-11 Shows the effect in steps for two releases of the Linux kernel: from 167,441 to 3,887 steps and from 0.29 to 0.01 s with the current kind of level numbers, and to 5,725 steps with the older kind.

### git-020 — Store level numbers and use them to cut a search
Lens: algorithms · Source: Git
Principle: Give each node of a graph without cycles a number that is larger than those of all its parents. A search for a target may then ignore every node whose number is not larger than that of the target. New nodes need only the numbers of their parents.
Why it is faster: A negative answer otherwise needs a walk to the very first node. With the numbers it ends as soon as the walk gets below the target.
Applies elsewhere: Web / backend: Store the depth of each category or comment and stop at the depth of the target. • Native / systems: Use topological ranks to answer "does A depend on B" quickly in build tools. • Audio / DSP / graphics: Sort a node graph by level and compare levels before searching for feedback loops.
Watch out: Time stamps look like a free level number, but clocks are wrong now and then; an earlier cutoff by date in the project was reverted for that reason. A node without a number must count as infinitely high. Measured for this catalogue on a Ryzen 9 7900X: with many starting points, one sweep over parents in order of age (box2d-001) was 4.5-1400x as fast as a search from each
Seen in Git: 3258c66332 2018-05-01 Computes the numbers when the history table is written; only new commits need work. • 819807b33f 2018-05-01 Uses the smallest number among the targets as a cutoff. One query for the tags that contain a commit fell from 0.81 to 0.04 s. • 80b8ada547 2020-06-17 Applies the cutoff in one more search; three cases fell from 0.459, 0.267 and 0.074 s to 0.028, 0.021 and 0.013 s.

### git-024 — Raise the cutoff as targets are found
Lens: algorithms · Source: Git
Principle: A search with several targets stops below the lowest one. When that one has been found, the bound can move up to the lowest target that is still open.
Why it is faster: One very old target would otherwise force the search deep into the graph, even after it was found early.
Applies elsewhere: Web / backend: Move the lower time limit of a log search up when the oldest wanted entry was found. • Native / systems: Tighten the bound of a branch-and-bound search after each result. • Audio / DSP / graphics: Drop the oldest needed frame from the decoder as soon as it was delivered.
Watch out: The targets must be sorted once, and the pointer only moves forward. Nodes that were skipped under a low bound stay correct under a higher one, not the other way round. Measured for this catalogue on a Ryzen 9 7900X: no gain (0.96-0.99x) if one target is never reached; there one sweep in order of age (box2d-001) was 6.9-10.5x as fast
Seen in Git: 41f3c9949f 2021-02-19 Raises the bound while independent commits are searched; at one release of the Linux kernel, 37 became 9 ms. • cbfe360b14 2023-03-20 Uses the same idea in a function that tells which of many tips can be reached from a set of bases: 0.13 to 0.02 s in one test on the Linux kernel.

### git-028 — Derive the count along a chain from the previous node
Lens: algorithms · Source: Git
Principle: If a node has exactly one parent, the number of its ancestors is that of the parent plus one. Run the expensive count only at nodes where several paths meet.
Why it is faster: A count per node by a walk is quadratic in total. Real histories consist mostly of straight chains, so few nodes need the walk.
Applies elsewhere: Web / backend: Compute sizes of linear threads of replies by adding one. • Native / systems: Treat straight chains in dominator or dependency graphs as one node. • Audio / DSP / graphics: Add up latency along a chain of effects and use the general method only at mixers.
Watch out: The sum of the parents' counts plus one is wrong where paths meet again, since shared ancestors would count twice. Measured for this catalogue on a Ryzen 9 7900X: with many merges, rows of bits for all versions (box2d-001) were 7.91-142x as fast; best was both together, bits only where lines meet
Seen in Git: 1c4fea3a40 2007-03-21 Uses this when looking for the best commit to test next in a search for a fault. The measured cases fell from 3.68 to 1.26 s for Git and from 21.8 to 4.2 s for the Linux kernel.

### git-034 — Keep one bitmap per kind to list all items of a kind
Lens: algorithms · Source: Git
Principle: When items of different kinds are mixed in a file, store one bitmap per kind. To list one kind, run over the set bits and jump directly to the items.
Why it is faster: A scan has to read the head of each item to learn its kind. The bitmap skips 64 foreign items with one comparison.
Applies elsewhere: Web / backend: Keep a bitmap index on columns with few different values. • Native / systems: Track free, dirty and pinned pages in one bitmap each. • Audio / DSP / graphics: Keep a bitmap of active voices or lights and loop over its set bits.
Watch out: Pays when the wanted kind is rare. For a kind that makes up most of the file, the scan in storage order is as good. Measured for this catalogue on a Ryzen 9 7900X: only 1.05-1.19x as fast as a list of the objects of each kind, each tested in the set
Seen in Git: 8002e8ee18 2025-04-02 Uses the bitmaps per type, which the index already contained, to print only objects of one type. For commits in a large repository, 86.4 s fell to 2.1 s; packs without a bitmap still use the scan. • 9e8b448dd8 2026-01-06 Uses the bitmaps only if a type was asked for. Without such a filter they had made a sorted listing of all objects of linux.git slower, 6.39 instead of 1.48 s, because the ids then had to be sorted.

### git-036 — Ask the filter for every implied fact
Lens: algorithms · Source: Git
Principle: If "x is in the set" implies that other keys are in it as well, test those keys too. A single "no" is enough. Start with the key that is least likely to be present.
Why it is faster: Each test multiplies the chance of a false "maybe" by a small factor. The extra tests cost a few bit reads and avoid many exact comparisons.
Applies elsewhere: Web / backend: Test user, group and tenant keys of a request in the same filter. • Native / systems: Test several prefixes of a key in a filter per block. • Audio / DSP / graphics: Test the parent cell and the cell in a hashed grid.
Watch out: The implied keys must really be stored when the filter is built, here all folders above a changed file. A path that starts with a slash must be normalized first. Measured for this catalogue on a Ryzen 9 7900X: smallest gain for folders near the top: 1.16-1.19x, and 1.02-1.05x with filters of one block
Seen in Git: c525ce95b4 2020-07-01 Tests all leading folders as well. The average rate of false alarms fell from 3.22% to 0.79% (git), 2.45% to 0.03% (linux) and 2.54% to 0.70% (tensorflow), and the average run time by 27% to 31%. If folders must first be fetched over the network, the difference is far larger.

### git-045 — Cut off common ends before an expensive comparison
Lens: algorithms · Source: Git · Also: V8
Principle: Two versions of a text usually share a long start and end. Compare both ends with a plain byte comparison first, and give only the middle to the difference algorithm.
Why it is faster: A byte comparison handles many bytes per instruction. The difference algorithm splits lines, hashes them and builds tables, so its cost per byte is far higher.
Applies elsewhere: Web / backend: Cut the equal start and end before comparing two long lists in a user interface. • Native / systems: Use a wide memory comparison for the prefix, then the slow path. • Audio / DSP / graphics: Skip identical blocks at both ends when comparing two takes.
Watch out: The result is a correct difference, but it can be another one than without the cut. If output must stay stable or needs context, keep some lines or leave the step out. Measured for this catalogue on a Ryzen 9 7900X: no gain with changes all over (1.00-1.03x) or if lines are numbered first (0.98-1.02x); comparing bytes in words (zstd-084) was 1.01-37x as fast
Seen in Git: 913b45f51b 2007-12-13 Cuts common trailing lines before the difference algorithm runs, for all users of the function. • d2f82950a9 2007-12-20 Limits this to callers that need no lines of context. Otherwise the output lacked context at its end, since the algorithm may choose an equally good but different result. • Also seen in V8 (v8-009): 3fa681db7a 2021-05-03 The comparison of two script versions for live editing filled a table of quadratic size with deep recursion. It now computes the common beginning first and fills in the table for the common end, and stores the table sparsely. The message calls this a stopgap against crashes; it gives no timing.

### git-050 — Sort linked lists with a stack of runs
Lens: algorithms · Source: Git · Also: DPDK
Principle: For a merge sort of a list, take one item after the other and merge it like a carry in a binary counter: two runs of equal size become one of double size. A small array holds one run per power of two.
Why it is faster: Every item is touched only when it is merged. There is no walking to find the middle or the start of the next part, and runs that were just made are still in the cache.
Applies elsewhere: Web / backend: Copy a linked structure into an array and use the built-in sort. • Native / systems: Use the binary counter for any merging of runs that arrive one by one. • Audio / DSP / graphics: Merge event lists of tracks pairwise by size, not one after the other into one.
Watch out: For stability, the older run must come first in each merge. 32 slots are enough for four billion items. One tool replaced insertion into a sorted list this way: 31 s became 10 ms for 100,000 rules. Measured for this catalogue on a Ryzen 9 7900X: for 300,000 random items, key and place in one integer, sorted and linked again (highway-006), was 3.03-5.94x as fast for numbers and times, and 1.28-1.67x with the first 8 bytes of a name
Seen in Git: 43fe901b71 2008-02-05 Ships an own merge sort for systems whose library sort can need quadratic time, which came close to happening quite often when folders were sorted; one status call had made 238 million comparisons for 30,842 entries. • afc72b5d3a 2021-10-01 Uses the stack of runs for linked lists: 0.36 to 0.24 s for random, 0.15 to 0.12 s for sorted and 0.16 to 0.12 s for reversed input. • 848afebe56 2022-07-16 Merges two inner loops into one with less code and unchanged speed. • Also seen in DPDK (dpdk-008): fd4b6f78ad 2015-08-26 Replaced the quadratic list sort of the classifier build. The message gives 31,382 ms before and 10 ms after for 100,000 rules, and 133,753 ms and 22 ms for 259,000 rules.

### git-051 — Start from the smallest set that proves the point
Lens: algorithms · Source: Git
Principle: To show that new data connects to old data, the search needs old entries as a border. Take those that are likely to touch the new part, and leave out internal or foreign ones that only make the start more expensive.
Why it is faster: Loading and sorting all known names can take longer than the actual walk, which often has a handful of steps.
Applies elsewhere: Web / backend: Check a new entry against the neighbours it refers to, not against the whole table. • Native / systems: Prove invariants for the changed part of a structure only. • Audio / DSP / graphics: Check only connections of the edited node for loops.
Watch out: A smaller border is still correct, but the walk goes deeper where the left-out entries would have stopped it. In a bad case it is slower than before. Measured for this catalogue on a Ryzen 9 7900X: with 500 versions between, 0.64% was sent without need; if the receiver has nothing, stored bitmaps (git-103) were 21-22x as fast
Seen in Git: c6807a40dc 2013-05-26 Uses a different proof for a fresh copy: all links inside the only pack are resolved, and all names point into it. The time of one clone fell from 11m27s to 10m04s. • f45022dc2f 2021-08-09 Does not sort the border by date for this check: 7.64 to 5.00 s in one repository. • a7df4f52af 2021-11-11 Takes this back three months later, because without the order the walk can stop too early and report wrong results. • bcec6780b2 2022-11-17 Leaves out names that are hidden from users when a push is checked: about 4.6 times faster with many hidden names, unchanged without them. • c6ce27ab08 2023-02-12 Allows the same for fetching by a setting: with about 800 remotes on a machine with little memory, around 20 minutes became around 30 seconds. • 43157175b5 2026-10-23 Adds a check of new commits against their parents, which looks only at the changed parts. It is an additional mode, and some cases in the message get slower.

### git-057 — Walk several sorted trees together
Lens: algorithms · Source: Git
Principle: To find what differs from all of several older versions, do not compute each difference in full and then intersect them. Step through all versions side by side, and drop an entry as soon as one older version has the same content.
Why it is faster: Each single difference can be huge although the intersection is almost empty. Side by side, equal parts are skipped before anything is stored.
Applies elsewhere: Web / backend: Join several sorted result streams by position and not through intermediate arrays. • Native / systems: Use a merge join for differences against several replicas. • Audio / DSP / graphics: Compare a take with several older takes block by block in one pass.
Watch out: All inputs need the same order. The snippet ignores entries that exist only in old versions, on both sides. With trees, the step also skips whole folders with equal hashes. Measured for this catalogue on a Ryzen 9 7900X: with only two trees it tied with skipping equal folders pair by pair: 0.98-1.03x with changes
Seen in Git: 8518ff8fab 2014-01-20 Intersects the sorted lists by walking them together and not by comparing all pairs: 20.4 to 16.6 s on part of linux.git and 15.6 to 2.1 s on a private one. • 7195fbfaf5 2014-02-24 Uses a new walk over all parents at once for combined differences. • 72441af7c4 2014-04-07 Turns the comparison of two trees into one of a tree with any number of parents.

### git-068 — Produce a topological order step by step
Lens: laziness · Source: Git
Principle: An order in which children come before parents normally needs the number of children of every node, so a walk over everything. With stored level numbers, a node can be printed when all waiting nodes with a higher level have been explored.
Why it is faster: Often only the first screen of the output is read. The work then depends on what is printed, not on the size of the whole graph.
Applies elsewhere: Web / backend: Show the first page of a dependency tree without loading all of it. • Native / systems: Make a sort incremental if consumers usually stop early. • Audio / DSP / graphics: Schedule only the nodes that the next block needs.
Watch out: Without level numbers for all nodes, the old way is needed. The total work for the full output can be a bit larger. In the snippet, `count_down_to` counts the children of every reachable node down to the given level. Measured for this catalogue on a Ryzen 9 7900X: slower if all lines are wanted (0.86-0.89x); counts with the number of the question were 1.41-2.21x as fast
Seen in Git: b45424181e 2018-11-01 Splits the walk into three connected steps: explore, count children, print. Each goes only as deep as the next one needs, guided by level numbers. • 1d8e31a3f6 2019-05-21 Stops the first step from spreading through commits that will not be shown.

### git-103 — Store the set of reachable items for chosen nodes as a bitmap
Lens: lookup-tables · Source: Git
Principle: Number all items of a file and store, for some nodes, one bit per item that can be reached from there. A question such as "all from A, but not from B" is then a few operations on whole words. Walk the graph only from nodes without a bitmap, until the walk meets one that has it.
Why it is faster: A walk reads and parses each item. A bitmap handles 64 items with one instruction and touches none of them.
Applies elsewhere: Web / backend: Store the documents a role can see as a bitmap and combine roles with OR. • Native / systems: Answer "which files does this target need" in a build tool from stored closures. • Audio / DSP / graphics: Keep a bitmap of nodes behind each group for quick mute and solo.
Watch out: The bitmaps belong to one numbering and must be rebuilt when it changes. Questions about paths or order need the walk. Old bitmaps far from the new nodes help little, so choose nodes near the newest ones. Measured for this catalogue on a Ryzen 9 7900X: take the highest level first: in any order only 0.004-1.71x of one shared walk; no sure gain for branches left lately among 400,000 versions (0.90-1.30x)
Seen in Git: fff42755ef 2013-12-21 Adds an index with compressed bitmaps for selected commits next to a pack file and the functions that answer questions with it. • 6b8fda2db1 2013-12-21 Uses it when a server collects the objects for a clone. For the Linux kernel, collecting and writing fell from 44.1 to 5.4 s, and to 1.6 s together with copying the stored pack directly. • 3ab3185f99 2020-02-14 Lets it work together with filters by type and size: a simulated partial clone of linux.git fell from 38.9 to 11.1 s.

### git-165 — Skip ahead in growing steps when searching for common ground
Lens: networking · Source: Git
Principle: To find out over a network what both sides have, do not name every version from the newest back. Leave growing gaps on the way. Overlooking the exact border costs some extra data but saves many round trips.
Why it is faster: Each batch of questions costs a round trip. With growing gaps, their number depends on the logarithm of the distance and no longer on the distance itself.
Applies elsewhere: Web / backend: Find the last common message of a chat history with growing steps, then sync from there. • Native / systems: Use exponential search to find a common log position between replicas. • Audio / DSP / graphics: Look for the last equal block of two recordings with growing jumps.
Watch out: Works only if knowing one version means knowing all before it. When traffic is expensive and round trips are cheap, small steps are better. The growth in the snippet is one possible choice. Measured for this catalogue on a Ryzen 9 7900X: with 20,000 own versions, doubling and 16 spread versions (nginx-017) sent 4,239 fewer versions without need, for 5 against 2 round trips
Seen in Git: da470981de 2016-07-18 Lets the number of versions per request grow exponentially for longer when each request stands alone. • 42cc7485a2 2018-07-16 Adds a search for common versions that skips more and more commits with growing distance, as an option. The message says that the pack may contain unnecessary commits, but the talk usually ends sooner.

### git-168 — Let a watcher name what changed
Lens: platform · Source: Git
Principle: Instead of asking for each file whether it changed, ask a service that has been listening to the events of the file system since a given point. Only the names it returns are checked; the others keep their "unchanged" mark.
Why it is faster: The cost follows the number of changes, not the number of files.
Applies elsewhere: Web / backend: Subscribe to change events and keep polling only as a fallback. • Native / systems: Use the change journal or notification interface of the system for backup and build tools. • Audio / DSP / graphics: Reload only the assets named by a file watcher.
Watch out: Events can be lost or arrive late, so "I do not know, check all" must be a valid answer. Take the token before the check, not after it. The snippet assumes that the token is part of the answer. Measured for this catalogue on a Ryzen 9 7900X: no gain if events were lost (0.93-1.05x); with 120 files 23.2-27.4x against 17.2-18.3x for listing each folder
Seen in Git: 883e248b8a 2017-09-22 Lets a hook program report the files changed since the last time and marks the other entries as valid. It is optional. • 679f2f9fdd 2019-11-20 Uses the marks in one more place: commands such as stash went from 8 s or more to about 2 s with 250,000 files on a Mac. • c9052a8392 2020-10-20 Uses the marks in the command that compares files, which also speeds up the shell prompt. • 95a4e78a74 2022-05-26 Finds the entries below a reported folder by binary search, not by a scan over all entries.
