# Before/after examples for csound cards (11 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## csound-NNN /{p=1;print;next} /^## /{p=0} p' csound.md

## csound-008 — Use an adaptive sort for data that arrives almost in order

### Generic form
Before:
```text
fn sort_events(head) {
    return merge_sort_list(head)        // full number of merge passes
}
```
After:
```text
// less() must decide every tie: smoothsort does not keep equal items in order
fn sort_events(head) {
    let items = []
    let n = head
    while n != nil { items.push(n); n = n.next }
    if len(items) == 0 { return nil }
    smooth_sort(items, less)
    for i in 0..len(items) - 1 { items[i].next = items[i + 1] }
    items[len(items) - 1].next = nil
    return items[0]
}
```

## csound-011 — Unwrap phases with one correction per step

### Generic form
Before:
```text
fn unwrap(p, n) {
    for i in 1..n {
        while p[i] - p[i - 1] > PI { p[i] -= 2 * PI }
        while p[i] - p[i - 1] < 0 - PI { p[i] += 2 * PI }
    }
}
```
After:
```text
// every input lies in -PI ..= PI; results agree up to rounding
fn unwrap(p, n) {
    if n == 0 { return }
    let wrapped = p[0]; let total = p[0]
    for i in 1..n {
        let now = p[i]
        let d = now - wrapped
        if d > PI { d -= 2 * PI } else if d < 0 - PI { d += 2 * PI }
        total += d
        p[i] = total
        wrapped = now
    }
}
```

## csound-016 — Count the nonzero values in a moving window and skip the work when there are none

### Generic form
Before:
```text
fn push_value(w, x) {                   // sums[k] weights the window by gain[k]
    let old = w.ring[w.pos]
    w.ring[w.pos] = x
    w.pos += 1; if w.pos == len(w.ring) { w.pos = 0 }
    for k in 0..len(w.sums) { w.sums[k] += (x - old) * w.gain[k] }
}
```
After:
```text
// differs on purpose: after a silent window the sums are exactly zero
fn push_value(w, x) {
    let old = w.ring[w.pos]
    w.ring[w.pos] = x
    w.pos += 1; if w.pos == len(w.ring) { w.pos = 0 }
    let before = w.nonzero
    if x != 0 { w.nonzero += 1 }
    if old != 0 { w.nonzero -= 1 }
    if w.nonzero == 0 {
        if before != 0 { for k in 0..len(w.sums) { w.sums[k] = 0 } }
        return
    }
    if x == old { return }
    for k in 0..len(w.sums) { w.sums[k] += (x - old) * w.gain[k] }
}
```

## csound-044 — Bind call parameters to the caller's storage once instead of copying them every call

### Generic form
Before:
```text
fn setup_call(call) { }
fn run_call(call) {
    for i in 0..len(call.inputs) {
        copy_block(call.locals[i], call.inputs[i])
    }
    for op in call.body { op.run(op) }
}
```
After:
```text
// inputs are only read by the body and do not change identity
fn setup_call(call) {
    for op in call.body {
        for k in 0..len(op.args) {
            let i = call.locals.indexOf(op.args[k])
            if i >= 0 { op.args[k] = call.inputs[i] }
        }
    }
}
fn run_call(call) {
    for op in call.body { op.run(op) }
}
```

## csound-053 — Turn a one-pole recursion into a weighted sum when only its last value is needed

### Generic form
Before:
```text
fn mean_square(state, x, n, a, b) {
    for i in 0..n {
        state = a * state + b * x[i] * x[i]
    }
    return state
}
```
After:
```text
fn mean_square(state, x, n, a, b) {
    let w = [a * a * a, a * a, a, 1]; let step = a * a * a * a
    let sum = [0, 0, 0, 0]; let k = n
    while k >= 4 {                      // newest samples first
        k -= 4
        for j in 0..4 {                 // four independent lanes
            sum[j] += w[j] * x[k + j] * x[k + j]
            w[j] *= step
        }
    }
    let total = sum[0] + sum[1] + sum[2] + sum[3]; let decay = w[3]
    while k > 0 { k -= 1; total += decay * x[k] * x[k]; decay *= a }
    return decay * state + b * total
}
```

## csound-072 — Hand over the latest value through three slots and one atomic index

### Generic form
Before:
```text
fn publish(x, record) {
    lock(x.guard)
    x.value = record
    unlock(x.guard)
}
fn latest(x) {
    lock(x.guard)
    let r = x.value
    unlock(x.guard)
    return r
}
```
After:
```text
// write = 0, read = 1, shared = 2 at the start; all slots hold a valid record
fn publish(x, record) {                 // writer thread only
    x.slot[x.write] = record
    let old = exchange(x, x.write | 4)          // acquire-release; 4 = new data
    x.write = old & 3
}
fn latest(x) {                          // reader thread only
    if (load(x) & 4) != 0 {
        let old = exchange(x, x.read)           // acquire-release
        x.read = old & 3
    }
    return x.slot[x.read]
}
```

## csound-079 — Let a blocked task watch one unfinished predecessor at a time

### Generic form
Before:
```text
fn finish(g, i) { g.done[i] = true }
fn find_ready(g) {                      // polled by every idle worker
    for j in 0..len(g.deps) {
        let ready = not g.taken[j]
        for k in g.deps[j] { if not g.done[k] { ready = false } }
        if ready and cas(g.taken, j, false, true) { return j }
    }
    return -1
}
```
After:
```text
fn finish(g, i) {                       // exchange and cas: acquire-release
    let w = exchange(g.watch, i, CLOSED)
    while w != nil {
        let next = w.next               // read first: w may move
        let moved = watch_one(g, w)
        if not moved { make_ready(g, w.id) }
        w = next } }
fn watch_one(g, w) {                    // w is the only node of its task
    for k in g.deps[w.id] {
        w.next = load(g.watch, k)
        while w.next != CLOSED {
            if cas(g.watch, k, w.next, w) { return true }
            w.next = load(g.watch, k) } }
    return false }
```

## csound-092 — Let GPU threads add straight into the output instead of storing every part

### Generic form
Before:
```text
fn render(out, parts, samples, all) {
    for t in 0..parts * samples {       // one GPU thread per t
        all[t] = part_sample(floor(t / samples), t % samples)
    }
    for i in 0..samples {               // second kernel
        out[i] = 0
        for p in 0..parts { out[i] += all[p * samples + i] }
    }
}
```
After:
```text
fn render(out, parts, samples) {
    for i in 0..samples { out[i] = 0 }  // cleared on the device
    for t in 0..parts * samples {       // one GPU thread per t
        let i = t % samples
        atomic_add(out, i, part_sample(floor(t / samples), i))
    }
}
```

## csound-095 — Update a sliding Fourier transform from the entering and leaving sample

### Generic form
Before:
```text
// c[k] and s[k] are cos and sin of 2*PI*k/n; h holds the last n samples
fn push_sample(t, x) {
    t.h.shift(); t.h.push(x)            // oldest first
    for k in 0..t.bins {
        t.re[k] = 0; t.im[k] = 0
        for m in 0..t.n {
            let p = (k * m) % t.n
            t.re[k] += t.h[m] * t.c[p]
            t.im[k] -= t.h[m] * t.s[p]
        }
    }
}
```
After:
```text
// starts from silence: h, re and im are all zero
fn push_sample(t, x) {
    let d = x - t.h[t.pos]              // new minus oldest
    t.h[t.pos] = x
    t.pos += 1
    if t.pos == t.n { t.pos = 0 }
    for k in 0..t.bins {
        let re = t.re[k] + d; let im = t.im[k]
        t.re[k] = re * t.c[k] - im * t.s[k]
        t.im[k] = re * t.s[k] + im * t.c[k]
    }
}
```

## csound-098 — Solve a least-squares fit once and apply it as fixed weights

### Generic form
Before:
```text
fn smooth(x, w, order, out) {           // w: window length
    for i in 0..len(x) - w + 1 {
        let part = x.slice(i, i + w)
        out.push(fit_value_at_centre(part, order))
    }
}
```
After:
```text
fn prepare(w, order) {
    let weights = []
    for j in 0..w {
        let unit = array(w, 0); unit[j] = 1
        weights.push(fit_value_at_centre(unit, order))
    }
    return weights
}
fn smooth(x, w, order, out) {
    let weights = prepare(w, order)     // once, during set-up
    for i in 0..len(x) - w + 1 {
        let sum = 0
        for j in 0..w { sum += weights[j] * x[i + j] }
        out.push(sum) } }
```

## csound-101 — Reuse the enclosing error handler instead of setting one up per block

### Generic form
Before:
```text
fn run_block(e, block) {
    let landing = save_context()        // every block
    try {
        e.depth += 1
        perform(block)
    } catch (error) {
        e.depth = landing.depth
        throw error
    }
    e.depth -= 1
}
```
After:
```text
// an outer landing exists; it restores e.depth from e.landing_depth
fn run_block(e, block) {
    e.landing_depth = e.depth
    e.depth += 1
    perform(block)
    e.depth -= 1
}
```
