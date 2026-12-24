# Before/after examples for supercollider cards (15 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## supercollider-NNN /{p=1;print;next} /^## /{p=0} p' supercollider.md

## supercollider-002 — Evaluate a sum of equally strong harmonics as one quotient of sines

### Generic form
Before:
```text
fn harmonics(x, n) {
    let sum = 0
    for k in 1..=n {
        sum += cos(k * x)
    }
    return sum
}
```
After:
```text
fn harmonics(x, n) {
    let half = x / 2
    let below = sin(half)
    if abs(below) < 0.0005 { return n }        // close to a multiple of the period
    return 0.5 * (sin((2 * n + 1) * half) / below - 1)
}
```

## supercollider-011 — Start a stepwise search from bounds that already enclose the answer

### Generic form
Before:
```text
// x > 0; a simple fraction within the tolerance
fn to_fraction(x, tolerance) {
    let a = 0; let b = 1             // lower bound a / b
    let c = 1; let d = 0             // upper bound c / d, infinite
    loop {
        let p = a + c; let q = b + d
        if abs(x - p / q) <= tolerance { return [p, q] }
        if p / q < x { a = p; b = q } else { c = p; d = q }
    }
}
```
After:
```text
// x > 0; a simple fraction within the tolerance
fn to_fraction(x, tolerance) {
    let whole = floor(x)
    let a = whole; let b = 1; let c = whole + 1; let d = 1
    if whole == 0 { let n = floor(1 / x); a = 1; b = n + 1; c = 1; d = n }
    if abs(x - c / d) <= tolerance { return [c, d] }
    if abs(x - a / b) <= tolerance { return [a, b] }
    loop {
        let p = a + c; let q = b + d
        if abs(x - p / q) <= tolerance { return [p, q] }
        if p / q < x { a = p; b = q } else { c = p; d = q }
    }
}
```

## supercollider-016 — Leave a large delay buffer uncleared and return zero for places never written

### Generic form
Before:
```text
fn create(d) {
    for i in 0..d.size { d.data[i] = 0 }      // seconds of audio, cleared at once
    d.write = 0
    d.step = step_full
}
fn step_full(d, x, delay) {                   // 1 <= delay < size, a power of two
    let y = d.data[(d.write - delay + d.size) & (d.size - 1)]
    d.data[d.write] = x
    d.write = (d.write + 1) & (d.size - 1)
    return y
}
```
After:
```text
fn create(d) { d.write = 0; d.step = step_filling }
fn step_filling(d, x, delay) {                // 1 <= delay < size, a power of two
    let y = 0
    if delay <= d.write { y = d.data[d.write - delay] }
    d.data[d.write] = x
    d.write += 1
    if d.write == d.size { d.write = 0; d.step = step_full }
    return y
}
fn step_full(d, x, delay) {
    let y = d.data[(d.write - delay + d.size) & (d.size - 1)]
    d.data[d.write] = x
    d.write = (d.write + 1) & (d.size - 1)
    return y
}
```

## supercollider-033 — Draw long signals from stored minimum and maximum values per group of samples

### Generic form
Before:
```text
fn pixel_range(x, from, to) {            // from < to
    let low = x[from]
    let high = x[from]
    for i in from..to {
        low = min(low, x[i])
        high = max(high, x[i])
    }
    return [low, high]
}
```
After:
```text
// lows[g], highs[g]: extremes of the samples g * GROUP .. (g + 1) * GROUP, full groups only
fn pixel_range(x, lows, highs, from, to) {               // from < to
    let low = x[from]; let high = x[from]; let i = from
    while i < to {
        if i % GROUP == 0 and i + GROUP <= to {
            low = min(low, lows[i / GROUP]); high = max(high, highs[i / GROUP])
            i += GROUP
        } else {
            low = min(low, x[i]); high = max(high, x[i])
            i += 1
        }
    }
    return [low, high]
}
```

## supercollider-035 — Store each table segment as a line that fits the way the fraction is produced

### Generic form
Before:
```text
// phase: 16 fraction bits; table has size + 1 entries, size is a power of two
fn read_wave(table, size, phase) {
    let i = (phase >> 16) & (size - 1)
    let f = bits_to_float(0x3F800000 | ((phase & 0xFFFF) << 7)) - 1
    return table[i] + f * (table[i + 1] - table[i])
}
```
After:
```text
fn make_lines(table, size) {
    let lines = []
    for i in 0..size {
        let slope = table[i + 1] - table[i]
        lines.push(table[i] - slope)      // offset for a fraction that starts at 1
        lines.push(slope)
    }
    return lines
}
// phase: 16 fraction bits; size is a power of two
fn read_wave(lines, size, phase) {
    let k = 2 * ((phase >> 16) & (size - 1))
    let g = bits_to_float(0x3F800000 | ((phase & 0xFFFF) << 7))   // 1 + fraction
    return lines[k] + g * lines[k + 1]
}
```

## supercollider-038 — Overlay sparse dispatch rows in one array by giving each row an offset

### Generic form
Before:
```text
fn find_method(cls, name) {
    let c = cls
    while c != nil {
        if c.methods.has(name) { return c.methods.get(name) }     // one hash lookup per level
        c = c.parent
    }
    return nil
}
```
After:
```text
// rows: for each name a list of { class_index, method }, inherited methods included, densest first
fn build(rows, table) {
    for row in rows {
        let at = 0
        while row.cells.some(c => table[at + c.class_index] != nil) { at += 1 }
        for c in row.cells { table[at + c.class_index] = { name: row.name, method: c.method } }
        row.name.offset = at
    }
}
fn find_method(table, cls, name) {       // name.offset is 0 for names without a row
    let e = table[name.offset + cls.index]
    if e != nil and e.name == name { return e.method }
    return nil
}
```

## supercollider-049 — Clear tiny, huge and invalid filter memory once at the end of each block

### Generic form
Before:
```text
fn decay_block(s, input, out, b) {
    for i in 0..len(input) {
        s.y = input[i] + b * s.y
        if abs(s.y) < 1e-15 { s.y = 0 }     // test for every sample
        out[i] = s.y
    }
}
```
After:
```text
fn sane(y) {
    let a = abs(y)
    if a > 1e-15 and a < 1e15 { return y }
    return 0                                // too small, too large, or not a number
}
fn decay_block(s, input, out, b) {
    let y = s.y
    for i in 0..len(input) {
        y = input[i] + b * y
        out[i] = y
    }
    s.y = sane(y)
}
```

## supercollider-058 — Use one random draw for both the decision and the amount

### Generic form
Before:
```text
fn dust(out, n, density) {          // density: expected events per sample
    for i in 0..n {
        if random() < density {
            out[i] = random()
        } else {
            out[i] = 0
        }
    }
}
```
After:
```text
fn dust(out, n, density) {          // density: expected events per sample
    let scale = 0
    if density > 0 { scale = 1 / density }
    for i in 0..n {
        let r = random()
        if r < density {
            out[i] = r * scale      // uniform again, given that r < density
        } else {
            out[i] = 0
        }
    }
}
```

## supercollider-061 — Compile literal blocks of control messages as jumps in the same function

### Generic form
Before:
```text
fn compile_if(c, test, yes, no) {
    compile(c, test)
    emit(c, "make_function", yes)
    emit(c, "make_function", no)
    emit(c, "send_if", 0)           // picks one of them and calls it
}
```
After:
```text
fn compile_if(c, test, yes, no) {
    if has_variables(yes) or has_variables(no) {
        compile_general_if(c, test, yes, no)
        return
    }
    compile(c, test)
    let skip = emit(c, "jump_if_false", 0)     // returns the position of the instruction
    compile(c, yes)
    let end = emit(c, "jump", 0)
    c.code[skip].arg = len(c.code)
    compile(c, no)
    c.code[end].arg = len(c.code)
}
```

## supercollider-063 — Reuse the frame of the caller for a call in tail position

### Generic form
Before:
```text
// tail: set by the compiler when the result of the call is returned unchanged
fn enter(vm, target, args, tail) {
    vm.frame = { code: target, args: args, back: vm.frame }
}
fn leave(vm) {
    vm.frame = vm.frame.back
}
```
After:
```text
// tail: set by the compiler when the result of the call is returned unchanged
fn enter(vm, target, args, tail) {
    let back = vm.frame
    if tail and not vm.frame.has_open_block { back = vm.frame.back }
    vm.frame = { code: target, args: args, back: back }
}
fn leave(vm) {
    vm.frame = vm.frame.back
}
```

## supercollider-068 — Assign temporary buffers by reference count so that few of them serve a long chain

### Generic form
Before:
```text
// op: { inputs: list of op numbers, slot }
fn assign(ops) {
    for i in 0..len(ops) {
        ops[i].slot = i               // one buffer per operation
    }
    return len(ops)
}
```
After:
```text
// op: { inputs: list of op numbers, slot }; an op may write over an input it reads
fn assign(ops) {
    let readers = array(len(ops), 0)
    for op in ops { for j in op.inputs { readers[j] += 1 } }
    let free = []; let count = 0
    for i in 0..len(ops) {
        for j in ops[i].inputs {
            readers[j] -= 1
            if readers[j] == 0 { free.push(ops[j].slot) }
        }
        if len(free) > 0 { ops[i].slot = free.pop() } else { ops[i].slot = count; count += 1 }
        if readers[i] == 0 { free.push(ops[i].slot) }     // result that nobody reads
    }
    return count
}
```

## supercollider-076 — Free all dead objects of a collection by splicing one list onto another

### Generic form
Before:
```text
fn finish_cycle(h) {
    for o in h.objects {             // visits every object, dead or alive
        if o.marked {
            o.marked = false
        } else if not o.free {
            o.free = true
            h.free_list.push(o)
        }
    }
}
```
After:
```text
// white and black: linked lists with first and last; one pair and one free list per size
// marking has moved every reachable object from white to black
fn finish_cycle(h) {
    if h.white.first != nil {
        h.white.last.next = h.free
        h.free = h.white.first
    }
    h.white = h.black                // the survivors are unproven again
    h.black = { first: nil, last: nil }
}
```

## supercollider-077 — Recycle a call frame at return unless something has captured it

### Generic form
Before:
```text
fn call(vm, f, args) {
    let frame = gc_alloc(vm)
    frame.args = args
    return f(vm, frame)              // the collector finds the frame later
}
fn capture(vm, frame) { return frame }
```
After:
```text
fn call(vm, f, args) {
    let frame = nil
    if len(vm.spare) > 0 { frame = vm.spare.pop() } else { frame = gc_alloc(vm) }
    frame.captured = false
    frame.args = args
    let result = f(vm, frame)
    if not frame.captured {
        frame.args = nil
        vm.spare.push(frame)
    }
    return result
}
fn capture(vm, frame) { frame.captured = true; return frame }   // closure or debugger
```

## supercollider-080 — Give a message ring a third cursor so that the sender frees what the receiver has used

### Generic form
Before:
```text
fn write(q, msg) {
    lock(q)
    q.items.push(msg)
    unlock(q)
}
fn perform(q) {                    // real-time thread
    lock(q)                        // may wait for the sender
    for m in q.items {
        run(m)
        release(m)                 // may enter the system allocator
    }
    q.items = []
    unlock(q)
}
```
After:
```text
// size is a power of two; cursors start equal; each store to a cursor is a release,
// each load of the other side's cursor an acquire
fn write(q, msg) {                 // sender
    let next = (q.write + 1) & (q.size - 1)
    if next == q.free { return false }
    q.items[next] = msg; q.write = next
    return true
}
fn perform(q) {                    // real-time receiver
    while q.read != q.write { let k = (q.read + 1) & (q.size - 1); run(q.items[k]); q.read = k }
}
fn collect(q) {                    // sender, from time to time
    while q.free != q.read { let k = (q.free + 1) & (q.size - 1); release(q.items[k]); q.free = k }
}
```

## supercollider-082 — Serialise the producers with a lock so that the critical consumer reads a simple ring

### Generic form
Before:
```text
// ring for many consumers; the add function claims cells by the same compare-and-swap
fn take(q) {
    loop {
        let r = q.read
        let cell = q.cells[r & (q.size - 1)]
        if cell.turn != r + 1 { return nil }         // nothing published here yet
        if compare_and_swap(q, r, r + 1) {           // can fail and retry
            let item = cell.item
            cell.turn = r + q.size
            return item
        }
    }
}
```
After:
```text
// stores to write and read are releases, loads of the other side's index acquires
fn add(q, item) {                     // any thread but the consumer
    lock(q); let w = q.write
    let full = w - q.read == q.size
    if not full { q.items[w & (q.size - 1)] = item; q.write = w + 1 }
    unlock(q)
    return not full
}
fn take(q) {                          // the one consumer, never waits
    let r = q.read
    if r == q.write { return nil }
    let item = q.items[r & (q.size - 1)]
    q.read = r + 1
    return item
}
```
