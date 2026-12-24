# uv — technique cards (10)

Each card is exactly 7 lines. Fetch one with: grep -A 6 "^### uv-NNN " uv.md

### uv-011 — Move an item forward in a search when it keeps causing conflicts
Lens: algorithms · Source: uv
Principle: Count how often each pair of decisions conflicts. After a small number of conflicts, decide the item that is always rejected before the one that causes the rejections, and go back to that point.
Why it is faster: With a bad order the search tries all values of the later item, although the earlier decision is to blame. Changing the order lets the difficult item choose first and removes the long run of failures.
Applies elsewhere: Web / backend: Schedule the most constrained room or person first after repeated failures to place them. • Native / systems: Let a register allocator raise the priority of a value that keeps being spilled. • Audio / DSP / graphics: Place the widest elements first when a packing of atlas images keeps failing.
Watch out: If several solutions exist, a new order can find another one; decide whether that is acceptable. A small limit reacts to chance, a large one wastes time. The snippet shows only the order, and moves a pair once. Measured for this catalogue on a Ryzen 9 7900X: easy searches tried the same number of versions with and without it; the example may still swap a pair back once, so allow each pair one swap in total
Seen in uv: 431ddc1d74 2024-12-16 Conflicts are counted per package, and after 5 of them the affected package is decided before the culprit and the search goes back. The message aims at slow cases and also at cases that ended with very old versions, so the result of a resolution can change.

### uv-013 — Split a problem only where the parts would really differ
Lens: algorithms · Source: uv
Principle: Before a case is split, check whether the split changes anything. A rule that is already fulfilled in this branch, equal conditions on both sides, or a case that cannot occur need no new branch.
Why it is faster: Each needless split doubles the later work. With n rules that share one element, the number of branches grows with n and not with two to the power of n.
Applies elsewhere: Web / backend: Render a page variant per language only for texts that differ. • Native / systems: Do not generate a specialised function for a flag that has no effect on that function. • Audio / DSP / graphics: Compile one shader variant for all settings that produce the same code.
Watch out: The surviving branches must still cover every allowed case; test that against the full split for small inputs. The snippet leaves out the branch in which both items are off, since it is part of the two others. Measured for this catalogue on a Ryzen 9 7900X: rules that share no item gave no fewer cases; for five mutually exclusive items, removing equal cases (mold-015) left 6 cases against 16 but took 8-10 times as long
Seen in uv: f7e9a33d48 2026-02-20 If an earlier conflict has already excluded an item from a branch, a later conflict with that item no longer splits it. The message speaks of a number of branches in the order of 2 to the power of N before the change and starts from a report of more than 90 minutes. • 54b3a438d0 2025-01-10 Two requirements for the same package with identical conditions no longer cause a split. • 227fc7e208 2026-12-01 A combination of system and processor name that does not exist is ruled out in the condition logic, so its branch is not created.

### uv-021 — Decide the variant from the first token instead of buffering and trying each
Lens: algorithms · Source: uv
Principle: For a field that may hold a text, a list or a table, look at the kind of the next token and call the right reader. Do not copy the value into a general tree and try one reader after the other.
Why it is faster: Buffering allocates for the whole value before any reader starts. With direct dispatch each value is read once, and error messages come from the reader that applies.
Applies elsewhere: Web / backend: Use a discriminator field at the start of JSON messages. • Native / systems: Switch on the tag byte of a binary record before reading its body. • Audio / DSP / graphics: Choose the chunk reader by the four-letter code of the chunk.
Watch out: This works only if the kinds do not overlap. If a discriminator can come after other fields, some buffering is unavoidable, so write it first. Measured for this catalogue on a Ryzen 9 7900X: where the first sign only chooses a branch and a general tree is still built, it gave 0.97-1.17x; trying the form of the field before first (sqlite-086) tied
Seen in uv: 692f26d998 2026-08-03 The three possible sources of a file entry are read as plain fields and combined afterwards, which avoids the buffer of the general "merge into parent" feature. Three lock files were read 8.0%, 7.2% and 2.6% faster. • fc7f936e90 2026-10-23 A code generator produces readers that choose the variant by input type. On a settings file medians went from 20.70 µs for the buffering form to 18.12 µs, close to the 17.88 µs of hand-written code.

### uv-036 — Never ask again about replies marked immutable
Lens: caching · Source: uv
Principle: If the server says a file at this address will never change, use the cached copy without a conditional request, no matter how old it is. Give files names that contain their version or hash so that this promise can be made.
Why it is faster: A conditional request saves the body but still costs a round trip, and a server may answer it with the whole body again. For an immutable file the answer is known in advance.
Applies elsewhere: Web / backend: Serve hashed script and style files with a long lifetime and `immutable`. • Native / systems: Skip the time stamp check for build outputs stored under the hash of their inputs. • Audio / DSP / graphics: Cache rendered waveforms or texture tiles under a content hash and never check them again.
Watch out: The promise belongs to the publisher: if an address is reused for new content, clients keep the old one. Leave the user a way to force a refresh. Measured for this catalogue on a Ryzen 9 7900X: counted: where all servers answer "not changed", asking again transfers as few bytes and costs only the round trips, 226 against 108 ms a run
Seen in uv: 09f5884f28 2024-01-23 The cache policy respects the `immutable` directive on top of the usual HTTP rules. According to the message a revalidation request for such a file was apparently answered with status 200, that is with the file again, and all files of the main package index carry the directive.

### uv-039 — Split a cache index by key and read only the parts that are asked for
Lens: caching · Source: uv
Principle: Instead of one flat folder whose whole listing must be read at the start, use a subfolder per key. List a subfolder the first time its key is looked up and remember the listing.
Why it is faster: Start-up no longer depends on how large the cache has grown. A run that needs ten keys lists ten small folders.
Applies elsewhere: Web / backend: Partition log or event storage by customer and day, and open only the partitions of the query. • Native / systems: Split a symbol index by first letters or by module and map each part on first use. • Audio / DSP / graphics: Index a sample library folder by folder as the browser opens them.
Watch out: The first lookup now contains the disk access, which can surprise latency-sensitive code. Many tiny folders cost metadata; choose keys that are really looked up together. Measured for this catalogue on a Ryzen 9 7900X: at 300 of 1,000 keys asked it gave 0.25-0.27x of reading one flat folder; one file with all names gave 3.5-4.3x at any number of keys
Seen in uv: a825b2db06 2023-12-07 The cache of downloaded packages is split into one folder per package name, and a folder is indexed lazily when the install plan asks for that package.

### uv-044 — Store equal expressions once and compare them by number
Lens: caching · Source: uv
Principle: Give each expression node a number through a table of all nodes: the same content always returns the same number. Represent "not" by one bit of the number. Keep the results of combinations in a cache whose key does not depend on the order of the operands.
Why it is faster: Equal expressions have equal numbers, so comparison and hashing are integer operations. Negation flips a bit. Repeated combinations are found in the cache instead of being computed.
Applies elsewhere: Web / backend: Normalise and number filter expressions so that equal ones share one cached result. • Native / systems: Use hash-consing for types or expressions in a compiler. • Audio / DSP / graphics: Share equal nodes of a shader or effect graph.
Watch out: The table only grows and is shared, so think of its lock and lifetime. Canonical forms need one fixed order of variables; the snippet expects its callers to keep it and to avoid nodes with two equal children. Measured for this catalogue on a Ryzen 9 7900X: without the cache of results it was faster (4.67-7.89x against 3.48-5.18x); with 8 variables, one bit for each input (dolphin-173) gave 14.5-16.3x
Seen in uv: ffd18cc75d 2024-08-09 Conditions became decision diagrams with nodes that are stored once: equal functions share one number, negation takes constant time, and combinations are cached. • 7220bfa7bb 2026-08-28 The table is searched before a node is copied for insertion, and simple cases are answered without taking its lock. • 08c394201d 2026-10-17 Each node is stored once, with only hash and number in the search table, and "A and B" shares its cache entry with "B and A". An export of a large project was 15.0% faster with 191 in place of 299 MiB peak memory; parsing repeated single conditions became 8.8% slower and one restriction case 16.3% slower.

### uv-092 — Move decoding off the event loop only when the input is large
Lens: scheduling · Source: uv
Principle: Decode small inputs directly on the event loop. Send large ones to a few worker threads, with a limit on jobs and on bytes in flight. If the limit is reached, decode in place instead of waiting.
Why it is faster: A long decode blocks every other request on the loop, while a hand-over costs more than a short decode. A size limit separates the two cases.
Applies elsewhere: Web / backend: Send only large JSON bodies or images to a worker thread. • Native / systems: Use the graphics or helper processor only from the size on where the transfer pays. • Audio / DSP / graphics: Decode short samples at once and long ones in the loader thread. • Embedded: Compute short checksums directly and give long blocks to the DMA or crypto unit.
Watch out: The right limit depends on hand-over cost and decoder speed; measure it. Bytes in flight are memory in use, so both limits are needed. Measured for this catalogue on a Ryzen 9 7900X: with 16 small files under way it gave 0.92-1.10x of handing over every step; whole files in one hand-over (tokio-096) gave 1.49-1.64x there
Seen in uv: b6598f7317 2026-07-16 Decoding of cached entries moved to the small pool for cache reads. In five warm workloads wall time changed between 7.2% less and 0.8% more, while CPU time rose by 4.2% to 5.5%; the message calls this an intended exchange. • f635b4a2b0 2026-09-11 New index replies are parsed by workers from 512 KiB on, with at most four jobs, or fewer on machines with fewer processors, and 8 MiB in flight; otherwise they are parsed in place. Cold runs of two sets of requirements were 2.9% to 17.1% shorter, and peak memory was higher in all four rows.

### uv-093 — Put the small changing part at the end of a cache file and rewrite only that
Lens: io · Source: uv
Principle: A cached reply consists of a large body that stays and a small record that changes at each check, such as its expiry time. Store the body first and the record after it. When the server says "not changed", write only the record.
Why it is faster: The write is as large as the record and no longer as large as the body. With many entries refreshed at once this removes most of the disk traffic of a warm run.
Applies elsewhere: Web / backend: Keep "last seen" and expiry fields of a cached document in a separate small column or key. • Native / systems: Update the trailer of a data file instead of rewriting the file. • Audio / DSP / graphics: Rewrite the tag block of an audio file when the samples are unchanged. • Embedded: Keep a counter in its own flash page so that the large record is not erased with it.
Watch out: Overwriting in place is not atomic. uv puts a random entry id between body and policy so that a late refresh cannot touch a newer reply, and a checksum lets readers reject a half-written policy. Entries with new bodies are still written to a new file and renamed. Measured for this catalogue on a Ryzen 9 7900X: at 4 KB it gave only 1.00-1.21x in time, although it writes 0.27 instead of 4.27 KB; a fixed slot in front of the body tied
Seen in uv: 269bd41c90 2026-10-01 On an HTTP 304 only the policy, checksum and length behind the payload are overwritten. Refreshing 96 entries, 16 at a time, on Linux with ext4 went from 80.39 to 9.84 ms for 256 KiB payloads and from 323.20 to 17.59 ms for 1 MiB; reading fresh entries stayed about the same. The commit applies an earlier, withdrawn change again.

### uv-095 — Leave tiny items out of deduplication
Lens: io · Source: uv
Principle: Look at the size distribution before sharing equal items. A separate copy of a very small item costs less than the lookup, the link and the bookkeeping, so handle only items beyond a limit.
Why it is faster: Most of the saved bytes sit in the larger files, while most of the operations are spent on the small ones. A size limit keeps nearly all of the gain and drops a large share of the system calls.
Applies elsewhere: Web / backend: Do not compress replies of a few hundred bytes. • Native / systems: Copy short strings directly and use reference counting only for long ones. • Audio / DSP / graphics: Mix a handful of samples with a plain loop and start worker threads only for long blocks. • Embedded: Write small records directly and start a DMA transfer only for longer blocks.
Watch out: Choose the limit from measured data, since it depends on the distribution and on the file system block size. Keep the small items in any checksum over the whole. Measured for this catalogue on a Ryzen 9 7900X: in memory it gave 0.84-1.41x of handling every file; the gain is 40% fewer links, which count when each link is a call to the system
Seen in uv: efd532420a 2026-12-17 Files under 1 KiB are no longer shared between cache entries. In the analysis quoted in the message this kept 98.6% of the savings, 537.4 of 545.2 MiB, with 29% fewer hard links. It also avoids running into the file system's limit of links to one file, which empty files had caused.

### uv-111 — Clone a whole folder with one call instead of handling each file
Lens: platform · Source: uv
Principle: Some file systems can copy a folder tree as a copy-on-write clone in one system call. Try that at the top of the tree. Only where the target folder exists already, go down one level and clone its children.
Why it is faster: One call replaces a create, a copy and a close for each file, and no file contents are moved. The new tree shares its blocks with the source until one side changes.
Applies elsewhere: Web / backend: Create test databases or preview environments from a storage snapshot instead of a dump. • Native / systems: Use reflinks for build folders and check-outs on file systems that support them. • Audio / DSP / graphics: Duplicate a project with gigabytes of audio through a file system clone.
Watch out: The support depends on operating system, file system and both paths being on the same volume, so a copy remains as the fallback. The snippet assumes that existing files may be replaced and that nobody else writes to the target. Measured for this catalogue on a Ryzen 9 7900X: counted: where a copy is already there it needs 1.78 calls a file against 1.55 for cloning each file
Seen in uv: adbee4fb32 2023-10-08 On macOS a package folder is cloned with one call of `clonefile`, which copies folders recursively; the message reports installation about 3 times as fast. • 5f1f207628 2023-11-30 If the target folder exists, for example because two packages share it, its children are merged recursively and complete subfolders are still cloned.
