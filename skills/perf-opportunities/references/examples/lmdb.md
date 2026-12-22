# Before/after examples for lmdb cards (31 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## lmdb-NNN /{p=1;print;next} /^## /{p=0} p' lmdb.md

## lmdb-002 — Search for the exact split point only when a count-based one could fail

### Generic form
Before:
```text
function split(sizes, capacity):       // at least 2 items, new one included
    total = sum(sizes)
    left = sizes[0]
    cut = 1
    while cut < sizes.length - 1 and 2 * left + sizes[cut] <= total:
        left += sizes[cut]
        cut += 1
    return cut                         // items 0..cut stay on the left page
```
After:
```text
// Any cut where both halves fit is valid, so the cut may differ by design.
// move_items fails without effect if a half overflows; it reads sizes anyway.
function split(sizes, new_size, capacity):
    many = sizes.length >= capacity / 128
    small = new_size <= capacity / 16
    if many and small:
        cut = sizes.length / 2         // integer division
        if move_items(sizes, cut, capacity):
            return cut
    return exact_cut(sizes)            // the loop from Before
```

## lmdb-004 — Merge two sorted lists in place from the back, with a sentinel

### Generic form
Before:
```text
function merge(target, extra):               // both sorted descending
    for id in extra:
        i = target.length
        target.append(id)
        while i > 0 and target[i - 1] < id:
            target[i] = target[i - 1]
            i -= 1
        target[i] = id
```
After:
```text
// target[0] is a spare slot; its values are at 1..=n, extra's at 0..m
// capacity >= n + m + 1; LARGEST is above every id
function merge(target, n, extra, m):
    target[0] = LARGEST
    write = n + m
    read = n
    for j in m - 1 down to 0:
        while target[read] < extra[j]:
            target[write] = target[read]
            write -= 1
            read -= 1
        target[write] = extra[j]
        write -= 1
    return n + m
```

## lmdb-005 — Detect a contiguous run in a sorted list with one comparison per position

### Generic form
Before:
```text
function find_run(list, n):                  // sorted ascending, no repeats
    run = 0
    for i in 0..list.length:
        if i > 0 and list[i] == list[i - 1] + 1:
            run += 1
        else:
            run = 1
        if run >= n:
            return i - n + 1
    return NOT_FOUND
```
After:
```text
// list sorted ascending without repeats, n >= 1
function find_run(list, n):
    for i in 0..list.length - n + 1:         // no pass if the list is shorter
        if list[i + n - 1] - list[i] == n - 1:
            return i
    return NOT_FOUND
```

## lmdb-006 — Delete from a sorted array by setting a spare low bit

### Generic form
Before:
```text
function remove(list, number):               // sorted, numbers unique
    i = search(list, number)
    if i == NOT_FOUND:
        return
    while i < list.length - 1:
        list[i] = list[i + 1]
        i += 1
    list.length -= 1
```
After:
```text
// entries hold number << 1; the lowest bit set means deleted
// list.length counts dead entries until purge has run
function remove(list, number):
    i = search(list, number << 1)
    if i != NOT_FOUND:
        list[i] = list[i] | 1

function purge(list):                        // before the next bulk append
    kept = 0
    for i in 0..list.length:
        if (list[i] & 1) == 0:
            list[kept] = list[i]
            kept += 1
    list.length = kept
```

## lmdb-008 — Find the position with read-only access before making pages writable

### Generic form
Before:
```text
function insert_if_absent(tree, key, value):
    path = copy_path_for_writing(tree, key)
    index = lower_bound(path.leaf.keys, key)
    if index < path.leaf.count and path.leaf.keys[index] == key:
        return EXISTS
    path.leaf.insert_at(index, key, value)
    return INSERTED
```
After:
```text
// an empty tree still has one empty leaf here
function insert_if_absent(tree, key, value):
    path = find_path(tree, key)
    index = lower_bound(path.leaf.keys, key)
    if index < path.leaf.count and path.leaf.keys[index] == key:
        return EXISTS
    make_writable(tree, path)          // replaces path.leaf by its copy
    path.leaf.insert_at(index, key, value)
    return INSERTED
```

## lmdb-009 — Use kept counters to skip the most expensive level of a tree walk

### Generic form
Before:
```text
function free_tree(tree):
    for branch in tree.branches:
        for number in branch.children:
            free_block(number)
            if branch.children_are_leaves:
                leaf = read_page(number)
                for item in leaf.items_with_external_block():
                    free_block(item.block)
        free_block(branch.number)
```
After:
```text
// a tree of a single leaf has no branch and is handled before this
function free_tree(tree):
    left = tree.external_block_count
    for branch in tree.branches:
        for number in branch.children:
            free_block(number)
            if branch.children_are_leaves and left > 0:
                leaf = read_page(number)
                for item in leaf.items_with_external_block():
                    free_block(item.block)
                    left -= 1
        free_block(branch.number)
```

## lmdb-012 — Merge sparse pages only far below the split point, and inner pages only when they must

### Generic form
Before:
```text
function after_delete(page, sibling):
    if page.used < CAPACITY / 2:
        if page.used + sibling.used <= CAPACITY:
            merge(page, sibling)
        else:
            move_one_item(sibling, page)
```
After:
```text
// same items in both forms; the pages may be emptier in After by design
function after_delete(page, sibling):
    if page.is_leaf:
        too_small = page.used < CAPACITY / 4
    else:
        too_small = page.count < 2
    if too_small:
        if page.used + sibling.used <= CAPACITY:
            merge(page, sibling)
        else:
            move_one_item(sibling, page)
```

## lmdb-013 — When a buffer is full, evict a fraction of it and keep what is in use

### Generic form
Before:
```text
function make_room(dirty):
    for entry in dirty:
        write_out(entry)
    dirty.clear()
```
After:
```text
// dirty is sorted by number; written blocks can be read back from the file
// After keeps more in memory by design; it may free nothing if all are in use
function make_room(dirty):
    quota = max(needed, CAPACITY / 8)
    kept = []
    while dirty.length > 0 and quota > 0:
        entry = dirty.pop_last()
        if entry.in_use:
            kept.append(entry)
        else:
            write_out(entry)
            quota -= 1
    dirty.append_all(reversed(kept))
```

## lmdb-015 — Keep the last known oldest reader and rescan only when it blocks progress

### Generic form
Before:
```text
function may_reuse(version):
    return version < scan_oldest_reader()
```
After:
```text
// cached_oldest starts at 0, which allows nothing until the first scan
// readers may only start at the newest version, so the true value never drops
// both forms give the same answer
function may_reuse(version):
    if version < cached_oldest:
        return true
    cached_oldest = scan_oldest_reader()
    return version < cached_oldest
```

## lmdb-018 — Adjust other open iterators after a change instead of making them search again

### Generic form
Before:
```text
function insert(it, item):
    it.page.insert_at(it.index, item)
    for other in open_iterators:
        if other != it:
            other.valid = false        // searches from the root next time
```
After:
```text
// other iterators keep pointing at the same item as before
// with only one open iterator the loop does nothing
function insert(it, item):
    it.page.insert_at(it.index, item)
    for other in open_iterators:
        if other != it and other.page == it.page:
            if other.index >= it.index:
                other.index += 1
```

## lmdb-019 — Read a block's state from its own version stamp instead of searching lists

### Generic form
Before:
```text
function writable_state(t, block):
    if t.dirty.contains(block.number):
        return WRITABLE
    if t.spilled.contains(block.number):
        return WRITTEN_BY_ME
    return OLD
```
After:
```text
// t.version is above every committed version; t.work > t.version
// making a block writable sets block.stamp = t.work
// writing it out sets block.stamp = t.version
function writable_state(t, block):
    if block.stamp >= t.work:
        return WRITABLE
    if block.stamp == t.version:
        return WRITTEN_BY_ME
    return OLD
```

## lmdb-020 — Map aligned groups of pages on demand when the address space is small

### Generic form
Before:
```text
function get_page(number):
    m = mapped.find(number)
    if m is none:
        m = map_range(file, number * PAGE, PAGE)
        mapped.insert(number, m)
    return m.address
```
After:
```text
// groups start at multiples of 16; count = pages of the item, at least 1
// in Before, an item longer than one page would need another mapping
function get_page(number, count):
    offset = number & 15
    group = number - offset
    m = mapped.find(group)
    if m is none or m.pages < offset + count:
        pages = max(16, offset + count)
        m = map_range(file, group * PAGE, pages * PAGE)
        mapped.insert_or_grow(group, m)      // an old range may still be in use
    return m.address + offset * PAGE
```

## lmdb-021 — Mark idle entries with the value that can never win the comparison

### Generic form
Before:
```text
function oldest_in_use(slots, newest):
    oldest = newest
    for slot in slots:
        if slot.owner != 0:
            if slot.version != 0:          // 0 = not reading
                if slot.version < oldest:
                    oldest = slot.version
    return oldest
```
After:
```text
// idle and unclaimed slots hold NONE, the largest integer; newest < NONE
// an empty table returns newest in both forms
function oldest_in_use(slots, newest):
    oldest = newest
    for slot in slots:
        if slot.version < oldest:
            oldest = slot.version
    return oldest
```

## lmdb-025 — Compare unaligned integers from the most significant unit, in the largest guaranteed unit

### Generic form
Before:
```text
function compare_integers(a, b, size):       // little-endian byte arrays
    for i in size - 1 down to 0:
        if a[i] != b[i]:
            if a[i] < b[i]:
                return -1
            return 1
    return 0
```
After:
```text
// size is even, a and b are 2-byte aligned; size 0 gives 0
// load16 reads a little-endian pair of bytes
function compare_integers(a, b, size):
    i = size
    while i > 0:
        i -= 2
        x = load16(a + i)
        y = load16(b + i)
        if x != y:
            if x < y:
                return -1
            return 1
    return 0
```

## lmdb-026 — Copy the used ends of a page and skip the gap

### Generic form
Before:
```text
function copy_page(target, source):
    copy(target, source, PAGE)
```
After:
```text
// free gap = [lower, upper), lower <= upper; all reads avoid the gap
// target's gap keeps old bytes there, Before would copy the source's
function copy_page(target, source):
    front = round_up(source.lower, WORD)
    back = round_down(source.upper, WORD)
    if front < back:
        copy(target, source, front)
        copy(target + back, source + back, PAGE - back)
    else:
        copy(target, source, PAGE)
```

## lmdb-028 — Place rarely used functions in a separate code section

### Generic form
Before:
```text
function open_store(path): ...               // once per process
function search_page(page, key): ...         // every operation
function set_limits(store, n): ...           // once per process
function insert_item(page, item): ...        // every operation
```
After:
```text
@section("cold")
function open_store(path): ...
function search_page(page, key): ...
@section("cold")
function set_limits(store, n): ...
function insert_item(page, item): ...
```

## lmdb-029 — Write a length-prefixed slice from the middle of an array without copying

### Generic form
Before:
```text
function store_chunks(list, chunk):          // values at list[1..=count]
    count = list[0]
    pos = 1
    while pos <= count:
        n = min(chunk, count - pos + 1)
        scratch[0] = n
        copy(scratch + 1, list + pos, n)
        store(scratch, n + 1)
        pos += n
```
After:
```text
// list[0] exists, so there is always a word before the first slice
// store must finish reading before it returns; no other reader of list
function store_chunks(list, chunk):          // values at list[1..=count]
    count = list[0]
    pos = 1
    while pos <= count:
        n = min(chunk, count - pos + 1)
        saved = list[pos - 1]
        list[pos - 1] = n
        store(list + pos - 1, n + 1)
        list[pos - 1] = saved
        pos += n
```

## lmdb-032 — Keep small offsets in key order and let the items lie in any order

### Generic form
Before:
```text
function insert(page, index, item):          // items lie back to back in order
    if page.used + item.size > page.capacity:
        return FULL
    start = page.start_of(index)             // walks the sizes before it
    move(page + start + item.size, page + start, page.used - start)
    copy(page + start, item)
    page.used += item.size
    page.count += 1
    return OK
```
After:
```text
// empty page: count = 0, upper = page size, offsets start after the header
function insert(page, index, item):
    lower = HEADER + page.count * 2
    if lower + 2 + item.size > page.upper:
        return FULL
    for i in page.count - 1 down to index:
        page.offset[i + 1] = page.offset[i]
    page.upper -= item.size
    copy(page + page.upper, item)
    page.offset[index] = page.upper
    page.count += 1
    return OK
```

## lmdb-033 — Drop offsets and headers when all entries have the same size

### Generic form
Before:
```text
function key_at(page, i):
    item = page + page.offset[i]
    return view(item + ITEM_HEADER, item.key_size)

function fits(page, key_size):
    needed = OFFSET + ITEM_HEADER + key_size
    return page.count * needed + needed <= PAGE - HEADER
```
After:
```text
// every key in the table has exactly table.key_size bytes and no value
function key_at(table, page, i):
    return view(page + HEADER + i * table.key_size, table.key_size)

// more keys fit than in Before, by design
function fits(table, page):
    return (page.count + 1) * table.key_size <= PAGE - HEADER
```

## lmdb-040 — Reuse a block at once if it was created and dropped in the same transaction

### Generic form
Before:
```text
function drop_block(b):
    freed_by_this_version.append(b.number)

function new_block():
    number = take_from_free_list_or_extend()
    b = allocate_buffer(number)
    dirty.add(b)
    return b
```
After:
```text
// loose starts as none in each transaction; the link lives in the block
function drop_block(b):
    if b.dirtied_by_this_transaction:
        b.next = loose
        loose = b
    else:
        freed_by_this_version.append(b.number)

function new_block():
    if loose is not none:
        b = loose
        loose = b.next
        return b                       // keeps its number, is dirty already
    return take_new_dirty_block()      // the body of new_block in Before
```

## lmdb-041 — Store a growing list as block-sized records, not as one big one

### Generic form
Before:
```text
function save_list(list):
    store(first_key, list.length, list)      // may need many adjacent blocks
```
After:
```text
// keys count down from first_key and stay unique; an empty list stores nothing
// PER_BLOCK = (BLOCK - HEADER) / ID_SIZE - 1, one word is for the count
function save_list(list):
    key = first_key
    pos = 0
    while pos < list.length:
        n = min(PER_BLOCK, list.length - pos)
        store(key, n, list[pos..pos + n])
        pos += n
        key -= 1
```

## lmdb-044 — Give each reader thread its own cache-line-sized slot and keep it

### Generic form
Before:
```text
function begin_read():
    lock(table)
    active[current_version] += 1
    seen = current_version
    unlock(table)
    return seen

function end_read(seen):
    lock(table)
    active[seen] -= 1
    unlock(table)
```
After:
```text
// slots[] is padded to one cache line per entry; NONE is the largest integer
// claim_slot() locks once per thread: reset the slot, publish the count, set owner
function begin_read():
    if thread_slot is none:
        thread_slot = claim_slot()
    repeat:
        seen = current_version
        thread_slot.version = seen
    until seen == current_version
    return seen

function end_read():
    thread_slot.version = NONE
```

## lmdb-048 — Limit the search for a perfect fit, in proportion to the request

### Generic form
Before:
```text
function allocate_run(n):
    while free_batches.has_next():
        pool.merge(free_batches.next())
        start = find_run(pool, n)
        if start != NOT_FOUND:
            return take(pool, start, n)
    return extend_file(n)
```
After:
```text
// may extend the file although a run exists further on, by design
function allocate_run(n):
    retries = n * 60
    while retries > 0 and free_batches.has_next():
        pool.merge(free_batches.next())
        start = find_run(pool, n)
        if start != NOT_FOUND:
            return take(pool, start, n)
        retries -= 1
    return extend_file(n)
```

## lmdb-049 — Move the cleanup trigger away when a sweep finds nothing

### Generic form
Before:
```text
function before_insert(table):
    if table.length >= MAX / 2:
        removed = sweep_unused(table)
    if table.length >= MAX:
        return FULL
    return OK
```
After:
```text
// margin starts at MAX / 2
function before_insert(table):
    if table.length >= MAX - margin:
        removed = sweep_unused(table)
        if removed == 0:
            margin = margin / 2              // integer division, may reach 0
        else:
            margin = max(margin, 1)
            while margin < table.length and margin < MAX / 2:
                margin *= 2
    if table.length >= MAX:
        return FULL
    return OK
```

## lmdb-051 — Commit by overwriting the older of two fixed root slots

### Generic form
Before:
```text
// roots are appended after the data; open walks back to the last good one
function commit(blocks, root):
    write_blocks(blocks)
    flush()
    append(ROOT_TAG, root, checksum(root))
    flush()

function open_root():
    for pos in block_count() - 1 down to 0:
        if tag(pos) == ROOT_TAG and checksum_ok(pos):
            return root_at(pos)
    return EMPTY
```
After:
```text
// slots 0 and 1 start as version 0 and 1 with an empty root
// blocks never overwrite anything reachable from either slot
function commit(blocks, root, version):   // version = last version + 1
    write_blocks(blocks)
    flush()
    write_slot(version & 1, {root, version})
    flush()

function open_root():
    a = read_slot(0)
    b = read_slot(1)
    if a.version > b.version:
        return a.root
    return b.root
```

## lmdb-052 — Write the tiny commit record through a synchronous handle, or let the next commit flush it

### Generic form
Before:
```text
function commit(blocks, root, version):
    write_blocks(blocks)
    flush(file)
    write(file, slot_offset(version & 1), {root, version})
    flush(file)
```
After:
```text
// sync_file is a second handle on the same file, opened write-through
// lazy = true: a crash may lose the last commit, never more than that
function commit(blocks, root, version, lazy):
    write_blocks(blocks)
    flush(file)
    record = {root, version}
    if lazy:
        write(file, slot_offset(version & 1), record)
    else:
        write(sync_file, slot_offset(version & 1), record)
```

## lmdb-053 — Use the data-only sync, and the full one only when the file has grown

### Generic form
Before:
```text
function sync_commit(end_of_data):
    full_sync(file)
```
After:
```text
// known_size: the file size at open, then the largest size synced so far
// before and after leave the same data durable; only the timestamp may differ
function sync_commit(end_of_data):
    if end_of_data > known_size:
        full_sync(file)
        known_size = end_of_data
    else:
        data_sync(file)
```

## lmdb-054 — Join neighbouring dirty blocks into one gathered, positioned write

### Generic form
Before:
```text
function write_dirty(blocks):          // sorted by number, no repeats
    for b in blocks:
        seek(file, b.number * PAGE)
        write(file, b.bytes, PAGE)
```
After:
```text
function write_dirty(blocks):          // sorted by number, no repeats
    group = []
    start = 0
    for b in blocks:
        if group.length == MAX_VECTOR or b.number != start + group.length:
            if group.length > 0:
                write_gather_at(file, group, start * PAGE)
            group = []
            start = b.number
        group.append(b.bytes)
    if group.length > 0:
        write_gather_at(file, group, start * PAGE)
```

## lmdb-055 — Let trusted writers modify the mapping itself and drop private copies

### Generic form
Before:
```text
function new_page(number):
    buffer = heap_allocate(PAGE)
    dirty.insert_sorted(number, buffer)
    return buffer

function commit():
    for (number, buffer) in dirty:
        write_at(file, buffer, number * PAGE)
        heap_free(buffer)
    dirty.clear()
    sync(file)
```
After:
```text
// number is an unused page: no reader and no durable root refers to it
function new_page(number):
    return base + number * PAGE

function commit():
    flush_range(base, next_free_page * PAGE)
```

## lmdb-059 — Stamp each block with its version and back up only the newer ones

### Generic form
Before:
```text
function backup(blocks, out):
    for number in 0..blocks.length:
        write(out, number, blocks[number])
```
After:
```text
// since = version of the snapshot saved by the previous backup, 0 for none
// loading this on top of that backup gives the same state as a full copy
function backup_since(blocks, since, out):
    for number in 0..blocks.length:
        if blocks[number].version > since:
            write(out, number, blocks[number])
```

## lmdb-062 — Let an operating system lock tell whether a process is still alive

### Generic form
Before:
```text
function heartbeat():                  // every second, in each process
    beat[my_id] = now()

function is_alive(id):
    return now() - beat[id] < TIMEOUT
```
After:
```text
// after: exact at once; before: right only after TIMEOUT has passed
function at_start():
    lock_byte(lock_file, my_id)        // held until the process ends

function is_alive(id):                 // ask only about other processes
    return is_locked_by_other(lock_file, id)
```
