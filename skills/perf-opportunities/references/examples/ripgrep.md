# Before/after examples for ripgrep cards (52 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## ripgrep-NNN /{p=1;print;next} /^## /{p=0} p' ripgrep.md

## ripgrep-001 — Search the whole buffer and find record boundaries only around hits

### Generic form
Before:
```text
pos = 0
while pos < len(buf):
    end = after_next_newline(buf, pos)   # or len(buf)
    if matches(pattern, strip_newline(buf[pos..end])):
        report(pos, end)
    pos = end
```
After:
```text
# pattern is compiled so that it can never consume a newline;
# ^ and $ match at line boundaries
pos = 0
while pos < len(buf):
    hit = find(pattern, buf, pos)
    if no hit: break
    if hit.start == len(buf) and buf ends with newline: break
    start = after_previous_newline(buf, hit.start)   # or 0
    end = after_next_newline(buf, hit.end)           # or len(buf)
    report(start, end)
    pos = end
```

## ripgrep-002 — Find candidates with a cheap necessary condition, then verify only those

### Generic form
Before:
```text
pos = 0
while pos < len(buf):
    hit = find(full_pattern, buf, pos)
    if no hit: break
    (start, end) = line_around(buf, hit)
    report(start, end)
    pos = end
```
After:
```text
# every match contains one of required_strings (none empty)
pos = 0
while pos < len(buf):
    cand = find_any(required_strings, buf, pos)
    if no cand: break
    (start, end) = line_around(buf, cand)
    if matches(full_pattern, strip_newline(buf[start..end])):
        report(start, end)
    pos = end
```

## ripgrep-003 — Score the possible prefilters and refuse the poor ones

### Generic form
Before:
```text
needles = first_required_set(pattern)   # may be a lone space
scan_with(needles, then verify pattern)
```
After:
```text
best = none
for set in required_sets(pattern):        # each set alone is necessary
    if len(set) > 64: set = distinct(first 4 bytes of each member)
    if set has an empty member or a very common single byte: continue
    if best is none or min_length(set) > min_length(best): best = set
if best is not none and (len(best) > 64 or
                         (min_length(best) < 2 and len(best) > 3)):
    best = none
if best is none: scan_directly(pattern)
else: scan_with(best, then verify pattern)
```

## ripgrep-005 — Analyse the core expression before wrapping it in generic decoration

### Generic form
Before:
```text
wrapped = "word_start(" + pattern + ")word_end"
if is_plain_string(wrapped):            # never true
    result = lines_containing(wrapped)
else:
    result = lines_matching_with_general_engine(wrapped)
```
After:
```text
wrapped = "word_start(" + pattern + ")word_end"
if is_plain_string(pattern):
    result = []
    for line in lines_containing(pattern):      # string search
        if matches(wrapped, line): append line to result
else:
    result = lines_matching_with_general_engine(wrapped)
```

## ripgrep-006 — Get the overall bounds cheaply and ask for sub-parts only when ambiguous

### Generic form
Before:
```text
# text is a single line; wrapped = (start | nonword) core (nonword | end)
m = find_with_groups(wrapped, text)
if no m: return none
return m.group(core)
```
After:
```text
# text is a single line; wrapped = (start | nonword) core (nonword | end)
m = find_bounds(wrapped, text)
if no m: return none
if m.start == 0 or m.end == len(text):
    # an edge or a consumed character? cannot tell from bounds
    return find_with_groups(wrapped, text).group(core)
return (m.start + 1, m.end - 1)     # one separator on each side
```

## ripgrep-007 — Compute an inverted selection as the gaps between hits

### Generic form
Before:
```text
pos = 0
while pos < len(buf):
    end = after_next_newline(buf, pos)
    if not matches(pattern, strip_newline(buf[pos..end])):
        report_lines(pos, end)
    pos = end
```
After:
```text
pos = 0
while pos < len(buf):
    line = next_matching_line(pattern, buf, pos)   # whole-buffer search
    gap_end = line.start if line found else len(buf)
    if gap_end > pos: report_lines(pos, gap_end)
    if line not found: break
    pos = line.end
```

## ripgrep-008 — Remove duplicate rules before building the matcher

### Generic form
Before:
```text
rules = []
for text in inputs:
    append text to rules
matcher = compile_any_of(rules)
```
After:
```text
rules = []; seen = empty hash set
for text in inputs:
    if text not in seen:
        add text to seen
        append text to rules
matcher = compile_any_of(rules)
```

## ripgrep-009 — Hand trivially simple input straight to the specialised structure

### Generic form
Before:
```text
source = ""
for word in words:
    source += ("|" if source not empty) + escape(word)
tree = parse(source)
matcher = compile(tree)
```
After:
```text
if every word is free of special characters or literal mode is on,
   and no case folding is requested:
    tree = any_of(literal(word) for word in words)   # no text, no parse
    matcher = compile(tree)
else:
    parse and compile as before
```

## ripgrep-010 — Sort rules by shape and match each class with its cheapest structure

### Generic form
Before:
```text
for i in 0..len(rules):
    if general_match(rules[i], path): append i to hits
```
After:
```text
# build: exact[name] -> indices, by_ext[ext] -> indices, rest = others
if exact has path: append all exact[path] to hits
e = extension_of(path)
if e is not empty and by_ext has e:
    append all by_ext[e] to hits
for i in rest:
    if general_match(rules[i], path): append i to hits
sort hits                        # restore rule order
```

## ripgrep-011 — Use the any-match form when identity of the match is irrelevant

### Generic form
Before:
```text
hits = all_matching_rules(rules, item)
if hits is not empty:
    handle(last(hits))
```
After:
```text
if any_rule_matches(rules, item):          # single combined matcher
    hits = all_matching_rules(rules, item)
    handle(last(hits))
# where only "matches" is needed, the second call disappears
```

## ripgrep-012 — Match against the shortest field that decides the answer

### Generic form
Before:
```text
rule = compile("(anything/)?" + name_pattern, anchored)
hit = matches(rule, full_path)
```
After:
```text
# valid only if name_pattern can never match "/"
rule = compile(name_pattern, anchored)
name = part of full_path after its last "/"    # computed once per path
hit = matches(rule, name)
```

## ripgrep-013 — Scan only the window that the longest key can reach

### Generic form
Before:
```text
for hit in find_all_overlapping(suffixes, text):
    if hit.end == len(text): append hit.key to result
```
After:
```text
# longest = maximum key length, recorded at build time
window = last min(longest, len(text)) bytes of text
for hit in find_all_overlapping(suffixes, window):
    if hit.end == len(window): append hit.key to result
```

## ripgrep-014 — Produce sorted output by ordering siblings during traversal

### Generic form
Before:
```text
all = collect(walk(root))
sort all by path components
for item in all: emit(item)
```
After:
```text
if order is path ascending:
    for item in walk(root, children sorted by name): emit(item)
else:                                  # time stamps, or reversed
    all = collect(walk(root))
    sort all by requested key
    for item in all: emit(item)
```

## ripgrep-015 — Take the streaming path when the request provably does not need the whole input

### Generic form
Before:
```text
if user_enabled_multiline:
    text = read_entire_file(file)
    search_whole(pattern, text)
else:
    search_in_blocks(pattern, file)
```
After:
```text
if user_enabled_multiline and can_match_byte(pattern, newline):
    text = read_entire_file(file)
    search_whole(pattern, text)
else:
    search_in_blocks(pattern, file)     # same matches, small buffer
```

## ripgrep-016 — Defer position counters until a result needs them

### Generic form
Before:
```text
number = 1
for line in lines(buf):
    if matches(pattern, line): report(number, line)
    number += 1
```
After:
```text
number = 1
counted_to = 0
for line in matching_lines(pattern, buf):     # skips non-matching lines
    number += count_newlines(buf[counted_to .. line.start])
    counted_to = line.start
    report(number, line)
```

## ripgrep-017 — Classify input from a prefix and from the parts you touch anyway

### Generic form
Before:
```text
if contains_zero_byte(data): return "binary"
for line in matching_lines(pattern, data):
    report(line)
```
After:
```text
# differs by design: a zero byte outside the prefix and outside
# every reported line goes unnoticed
if contains_zero_byte(data[0 .. min(64 KiB, len(data))]):
    return "binary"
for line in matching_lines(pattern, data):
    if contains_zero_byte(line): return "binary"
    report(line)
```

## ripgrep-019 — Decide once whether fine-grained results are needed, and skip that pass otherwise

### Generic form
Before:
```text
for line in matching_lines:
    spans = find_all(pattern, line)
    print_line(line, spans)      # spans ignored unless highlighting
```
After:
```text
need_spans = highlighting or show_column or replacing
             or only_matching or detailed_statistics
for line in matching_lines:
    spans = find_all(pattern, line) if need_spans else empty
    print_line(line, spans)
```

## ripgrep-022 — Retain just the history that later output can still ask for

### Generic form
Before:
```text
keep_lines = max(context_before, context_after)
start = start_of_nth_line_from_end(buf, keep_lines)
drop buf[0 .. start]
refill(buf)
```
After:
```text
# lines after a match are printed as they arrive, using a counter
keep_lines = context_before
start = start_of_nth_line_from_end(buf, keep_lines)
drop buf[0 .. start]
refill(buf)
```

## ripgrep-023 — Build expensive immutable state once and clone handles to workers

### Generic form
Before:
```text
parallel for worker in workers:
    for file in files_of(worker):
        matcher = compile(pattern)
        buffer = allocate(64 KiB)
        search(matcher, buffer, file)
```
After:
```text
matcher = compile(pattern)                 # once
parallel for worker in workers:
    local = share(matcher)                 # reference to immutable part
    buffer = allocate(64 KiB)              # once per worker
    for file in files_of(worker):
        search(local, buffer, file)        # resets buffer before use
```

## ripgrep-024 — Derive an item's key parts once and hand the bundle to every matcher

### Generic form
Before:
```text
for matcher in matchers:
    name = base_name(normalize(path))
    ext = extension(name)
    if matcher.test(normalize(path), name, ext): append matcher to hits
```
After:
```text
full = normalize(path)
name = base_name(full)
ext = extension(name)
for matcher in matchers:
    if matcher.test(full, name, ext): append matcher to hits
```

## ripgrep-025 — Spend a larger, bounded budget on full tables for hot automata

### Generic form
Before:
```text
engine = compile(pattern,
    full_table_limit = small default,
    lazy_cache_limit = small default)
```
After:
```text
engine = compile(pattern,
    full_table_limit = larger, still bounded,
    max_states_for_full_table = bounded,
    lazy_cache_limit = large, allocated only as needed)
# above the limits the engine falls back; results are unchanged
```

## ripgrep-026 — Keep the attributes that enumeration already returned

### Generic form
Before:
```text
for item in enumerate(dir):
    names.append(item.name)            # attributes dropped
for name in names:
    if attributes(dir + "/" + name).is_hidden: skip   # one call each
```
After:
```text
for item in enumerate(dir):
    kept.append(item.name, item.attributes)
for (name, attrs) in kept:
    if attrs.is_hidden: skip
```

## ripgrep-027 — Summarise a chain of ancestors in one inherited flag

### Generic form
Before:
```text
function query(node, path):
    absolute = join(node.base, path)           # allocates
    for a in ancestors(node):
        r = a.rules.match(absolute)
        if r is not none: return r
    return none
```
After:
```text
# at creation:
#   node.any_rules = parent.any_rules or parent.rules is not empty
function query(node, path):
    if not node.any_rules: return none
    absolute = join(node.base, path)
    for a in ancestors(node):
        r = a.rules.match(absolute)
        if r is not none: return r
    return none
```

## ripgrep-028 — Key a cache on raw bytes and look up the immediate parent first

### Generic form
Before:
```text
node = root
for part in components(parent_of(path)):    # normalises each part
    key = join(key, part)
    node = cache.get_by_components(key) or load(node, key)
return node
```
After:
```text
if path has no "/": return root
parent = path[0 .. index of last "/"]       # plain bytes
node = cache_bytes.get(parent)              # keys are canonical
if node is found: return node
# miss, or a non-canonical spelling such as "a/./b"
return component_walk(path)
```

## ripgrep-029 — Hold cache entries weakly when they can point back to the cache

### Generic form
Before:
```text
function get(cache, key):
    if cache has key: return cache[key]
    node = build(key, cache)          # node holds the cache
    cache[key] = node                 # cache holds node: cycle
    return node
```
After:
```text
function get(cache, key):
    if cache has key:
        node = upgrade(cache[key])    # none if already freed
        if node is not none: return node
    node = build(key, cache)
    cache[key] = weak_reference(node)
    return node
```

## ripgrep-030 — Use the bulk search for distant hits and a plain loop inside a run

### Generic form
Before:
```text
i = find(data, target, from 0)
while i found:
    data[i] = replacement
    i = find(data, target, from i + 1)
```
After:
```text
# replacement differs from target
i = find(data, target, from 0)
while i found:
    while i < n and data[i] == target:
        data[i] = replacement
        i += 1
    i = find(data, target, from i)
```

## ripgrep-031 — Reject impossible lengths with a bitmask before hashing

### Generic form
Before:
```text
function lookup(key):
    return table.get(key)          # hashes every byte
```
After:
```text
# build: for each stored key: lengths |= 1 << (len(key) mod 64)
function lookup(key):
    if (lengths >> (len(key) mod 64)) and 1 == 0: return none
    return table.get(key)
```

## ripgrep-033 — Format integers backwards into a fixed stack buffer

### Generic form
Before:
```text
text = generic_format("{}", number)      # dispatch and maybe heap
write(output, text)
```
After:
```text
buf = 20 bytes on the stack              # max digits of 64-bit unsigned
i = 20
loop:
    i -= 1
    buf[i] = '0' + number mod 10
    number = number div 10
    if number == 0: break
write(output, buf[i .. 20])
```

## ripgrep-034 — Compile out result details nobody reads

### Generic form
Before:
```text
pattern = ""
for alt in alternatives:
    pattern += ("|" if pattern not empty) + "(" + alt + ")"
is_match(compile(pattern), text)
```
After:
```text
pattern = ""
for alt in alternatives:
    pattern += ("|" if pattern not empty) + "(?:" + alt + ")"
is_match(compile(pattern), text)
```

## ripgrep-035 — Use dynamic dispatch where calls are already batched

### Generic form
Before:
```text
function search<Matcher, Output, Reader>(matcher, output, reader):
    # whole loop is compiled again for every Reader type
    while fill(buffer, reader):
        search_block(matcher, output, buffer)
```
After:
```text
function search<Matcher, Output, Reader>(matcher, output, reader):
    search_core(matcher, output, reader as abstract Reader)

function search_core<Matcher, Output>(matcher, output, abstract reader):
    while fill(buffer, reader):          # one indirect call per block
        search_block(matcher, output, buffer)
```

## ripgrep-036 — Keep cold set-up code out of the hot function and inline only tiny accessors

### Generic form
Before:
```text
always_inline function detect_encoding(file): ...large...
function next_line(state): ...three instructions...   # other module
function search(file):
    enc = detect_encoding(file)
    while line = next_line(state): process(line, enc)
```
After:
```text
never_inline function detect_encoding(file): ...large...
inlinable function next_line(state): ...three instructions...
function search(file):
    enc = detect_encoding(file)
    while line = next_line(state): process(line, enc)
```

## ripgrep-037 — Give shipped binaries a separate whole-program build profile

### Generic form
Before:
```text
profile release:
    optimization = high
    debug_info = line tables
```
After:
```text
profile release_lto inherits release:
    link_time_optimization = full
    codegen_units = 1
    on_panic = abort
    strip = symbols
# used only by the packaging job
```

## ripgrep-038 — Count matching bytes in a whole word with exact zero-byte arithmetic

### Generic form
Before:
```text
count = 0
for i in 0..n:
    if data[i] == target: count += 1
```
After:
```text
repeated = target * 0x0101010101010101
count = 0; i = 0
while i + 8 <= n:
    x = load_8_bytes(data, i) xor repeated
    # high bit set in each byte that is non-zero
    nonzero = ((x and 0x7F7F7F7F7F7F7F7F) + 0x7F7F7F7F7F7F7F7F) or x
    count += 8 - popcount(nonzero and 0x8080808080808080)
    i += 8
while i < n:
    if data[i] == target: count += 1
    i += 1
```

## ripgrep-040 — Reuse the parent node when a child contributes nothing

### Generic form
Before:
```text
function enter(parent, dir):
    rules = load_rules(dir)
    return Node(parent, rules)
```
After:
```text
function enter(parent, dir):
    rules = load_rules(dir)
    if rules is empty and dir is not a boundary:
        return parent
    return Node(parent, rules)
# lookup result is the same; empty nodes never matched anything
```

## ripgrep-041 — Reserve the final size, plus one, before reading a file of known length

### Generic form
Before:
```text
buf = empty
loop:
    if buf is full: grow buf to twice its capacity (at least 1)
    n = read(file, free part of buf)
    if n == 0: break
    buf.length += n
```
After:
```text
buf = empty with capacity file_size(file) + 1
loop:
    if buf is full: grow buf to twice its capacity (at least 1)
    n = read(file, free part of buf)
    if n == 0: break
    buf.length += n
```

## ripgrep-042 — Append into the destination and copy only the slice you keep

### Generic form
Before:
```text
out = ""
for ch in text:
    piece = escape(ch)            # new string per character
    out = out + piece
owned = copy(path)
remove first (len(owned) - keep) bytes of owned    # keep <= len(path)
```
After:
```text
out = "" with capacity len(text)
for ch in text:
    append_escaped(out, ch)       # writes straight into out
owned = copy(path[len(path) - keep .. len(path)])
```

## ripgrep-043 — Make the empty instance free to build and free to query

### Generic form
Before:
```text
function build(rules):
    return Matcher(compile(rules), create_scratch_pool())
function match(matcher, item):
    scratch = matcher.pool.take()
    return run(matcher.program, item, scratch)
```
After:
```text
EMPTY = Matcher(no program, no pool)       # no heap memory
function build(rules):
    if rules is empty: return EMPTY
    return Matcher(compile(rules), create_scratch_pool())
function match(matcher, item):
    if matcher is EMPTY: return none
    scratch = matcher.pool.take()
    return run(matcher.program, item, scratch)
```

## ripgrep-044 — Swap the allocator only on platforms where the default is slow

### Generic form
Before:
```text
allocator = system default on every target
```
After:
```text
if target uses the small static C library and is 64-bit:
    allocator = thread-caching allocator
else:
    allocator = system default
```

## ripgrep-045 — Format results privately and publish each unit under one short lock

### Generic form
Before:
```text
parallel for file in files:
    lock(output)
    for match in search(file):
        write(output, format(match))
    unlock(output)
```
After:
```text
parallel for file in files:
    clear(local_buffer)                  # one per worker, reused
    for match in search(file):
        append(local_buffer, format(match))
    if local_buffer is not empty:
        lock(output); write(output, local_buffer); unlock(output)
# unit order depends on scheduling in both versions
```

## ripgrep-046 — Pool scratch space and give the pool a slot for every running thread

### Generic form
Before:
```text
pool = create_pool(stripes = 8)
function match(item):                 # called by up to T threads
    scratch = pool.take()             # threads collide when T > 8
    result = run(item, scratch)
    pool.give_back(scratch)
    return result
```
After:
```text
pool = create_pool(stripes = available_threads())
function match(item):
    scratch = pool.take()             # normally an uncontended stripe
    result = run(item, scratch)
    pool.give_back(scratch)
    return result
```

## ripgrep-047 — Give each worker its own stack and steal only when it runs dry

### Generic form
Before:
```text
shared_stack = locked stack with initial tasks
worker:
    while task = shared_stack.pop():       # lock every time
        for child in run(task): shared_stack.push(child)
# (termination handling omitted)
```
After:
```text
stacks = one lock-free deque per worker, initial tasks dealt round
worker w:
    loop:
        task = stacks[w].pop_newest()
        if none: task = steal_batch_from_others(w)   # start at w + 1
        if none: break                  # (termination omitted)
        for child in run(task): stacks[w].push(child)
```

## ripgrep-048 — Detect completion by counting active workers, not pending items

### Generic form
Before:
```text
push(task):  pending += 1 atomically; enqueue(task)
worker:
    loop:
        task = dequeue()
        if task: run(task); pending -= 1 atomically
        else if pending == 0: exit
```
After:
```text
active = worker_count
worker:
    loop:
        task = dequeue_or_steal()
        if task: run(task); continue        # no shared counter touched
        if (active -= 1 atomically) == 0: tell all to quit; exit
        wait until task = dequeue_or_steal() or quit is set
        if no task: exit
        active += 1 atomically
        run(task)
```

## ripgrep-052 — Traverse depth first when each open node holds state

### Generic form
Before:
```text
queue = [root]
while queue is not empty:
    node = queue.remove_first()
    state = open(node)
    for child in children(node): queue.append(child with state)
```
After:
```text
stack = [root]
while stack is not empty:
    node = stack.remove_last()
    state = open(node)
    for child in children(node): stack.append(child with state)
# same set of nodes, visited in a different order
```

## ripgrep-053 — Queue the smallest independent item, not its container

### Generic form
Before:
```text
push(root)
worker takes directory:
    for entry in list(directory):
        if entry is directory: push(entry)
        else: process(entry)            # serial within a directory
```
After:
```text
push(root)
worker takes item:
    if item is directory:
        for entry in list(item): push(entry)
    else:
        process(item)                   # any worker may take it
```

## ripgrep-055 — Let idle workers sleep briefly rather than spin on an empty queue

### Generic form
Before:
```text
while not finished:
    task = try_take()
    if task: run(task)
```
After:
```text
while not finished:
    task = try_take()
    if task: run(task)
    else: sleep(1 ms)
```

## ripgrep-056 — Enlarge the read buffer until refill overhead stops mattering

### Generic form
Before:
```text
buffer = allocate(8 KiB)
while n = read(file, buffer) and n > 0:
    process(buffer[0..n])
```
After:
```text
buffer = allocate(64 KiB)        # one per worker, reused for every file
while n = read(file, buffer) and n > 0:
    process(buffer[0..n])
```

## ripgrep-057 — Buffer output in blocks unless a person is watching

### Generic form
Before:
```text
for line in results:
    write(output, line)
    flush(output)
```
After:
```text
flush_each_line = override if given else is_terminal(output)
for line in results:
    append(buffer, line)
    if flush_each_line or buffer is full:
        write(output, buffer); clear(buffer)
write(output, buffer)        # remainder
```

## ripgrep-058 — Drop the staging buffer when there is only one producer

### Generic form
Before:
```text
for file in files:
    clear(unit_buffer)
    for match in search(file): append(unit_buffer, format(match))
    write(output, unit_buffer)
```
After:
```text
if worker_count == 1:
    for file in files:
        for match in search(file): write(output, format(match))
else:
    use per-worker unit buffers
```

## ripgrep-059 — Resolve names lexically, once, and only if something consumes them

### Generic form
Before:
```text
for match in matches_of(file):
    link = make_link(canonicalize(file.path))     # file-system calls
    print(match, link)
```
After:
```text
link = none
for match in matches_of(file):
    if links_enabled and link is none:
        link = make_link(join(current_dir, file.path))   # string work
    print(match, link)
# differs by design where the path contains symbolic links
```

## ripgrep-060 — Read the directory once and answer existence checks from the listing

### Generic form
Before:
```text
for name in special_names:
    if exists(dir + "/" + name): load_rules(dir + "/" + name)
for entry in list_directory(dir):
    visit(entry)
```
After:
```text
entries = collect(list_directory(dir))
present = set of names in entries that are in special_names
for name in special_names:               # keep precedence order
    if name in present: load_rules(dir + "/" + name)
for entry in entries:
    visit(entry)
```

## ripgrep-062 — Choose memory mapping or buffered reads from the shape of the workload

### Generic form
Before:
```text
for file in files:
    view = map(file)
    search(view)
    unmap(view)
```
After:
```text
use_map = count(inputs) <= 10 and every input is a regular file
          and platform maps cheaply
for file in files:
    if use_map and view = try_map(file):
        search(view); unmap(view)
    else:
        search_in_blocks(file, reused_buffer)
```

## ripgrep-063 — Delay-load libraries that only a rare path calls

### Generic form
Before:
```text
link options:
    import user_environment_library       # loaded at every start
```
After:
```text
link options:
    import user_environment_library, load = on first call
    include delay_load_helper
```
