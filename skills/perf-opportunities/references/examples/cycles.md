# Before/after examples for cycles cards (19 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## cycles-NNN /{p=1;print;next} /^## /{p=0} p' cycles.md

## cycles-002 — Collect every partial blocker in one search instead of restarting behind each one

### Generic form
Before:
```text
// share of light that passes; items carry position t and pass (0 = opaque)
fn light_through(tree, from, to) {
    let light = 1; let t = from
    loop {
        let hit = first_hit(tree, t, to)    // full search from the root, hit.t > t
        if hit == nil { return light }
        light *= hit.pass
        if light == 0 { return 0 }
        t = hit.t
    }
}
```
After:
```text
// positions t are distinct; LIMIT bounds the list, more matches count as opaque
fn light_through(tree, from, to) {
    let found = []; let blocked = false
    each_hit(tree, from, to, hit => {     // one search in any order
        if hit.pass == 0 or found.length == LIMIT { blocked = true; return false }   // ends the search
        found.push(hit); return true
    })
    if blocked { return 0 }
    found.sort((a, b) => a.t - b.t)          // only needed when order matters
    let light = 1
    for h in found { light *= h.pass }
    return light
}
```

## cycles-004 — Store a moving item several times, once per slice of time, with tight bounds

### Generic form
Before:
```text
// item moves linearly from p0 to p1 during time 0..1
fn build(items) {
    let nodes = []
    for m in items { nodes.push({lo: min(m.p0, m.p1), hi: max(m.p0, m.p1), item: m}) }
    return nodes
}
fn hits(nodes, x, time, r) {
    let n = 0
    for b in nodes {
        if x < b.lo - r or x > b.hi + r { continue }
        if exact_test(b.item, x, time, r) { n += 1 }
    }
    return n
}
```
After:
```text
fn build(items) {
    let nodes = []       // slice k: times k/S up to (k+1)/S; EPS covers rounding
    for k in 0..S {
        for m in items {
            let a = lerp(m.p0, m.p1, k / S); let b = lerp(m.p0, m.p1, (k + 1) / S)
            nodes.push({slice: k, lo: min(a, b) - EPS, hi: max(a, b) + EPS, item: m}) }
    }
    return nodes
}
fn hits(nodes, x, time, r) {
    let n = 0; let k = min(floor(time * S), S - 1)      // 0 <= time <= 1
    for b in nodes {
        let near = b.slice == k and x >= b.lo - r and x <= b.hi + r
        if near and exact_test(b.item, x, time, r) { n += 1 } }
    return n }
```

## cycles-008 — Find coinciding points by sorting on the sum of their coordinates

### Generic form
Before:
```text
// all pairs of points that differ by at most TOL on every axis
fn close_pairs(p) {
    let out = []
    for i in 0..p.length {
        for j in 0..i { if near(p[j], p[i]) { out.push([j, i]) } }
    }
    return out
}
```
After:
```text
// same pairs in another order; finite coordinates; SLACK covers the rounding of the sums
fn close_pairs(p) {
    let out = []; let order = sorted_by(p, sum)
    for a in 0..order.length {
        let i = order[a]; let b = a + 1
        while b < order.length and sum(p[order[b]]) - sum(p[i]) <= 3 * TOL + SLACK {   // three axes
            let j = order[b]
            if near(p[i], p[j]) { out.push([min(i, j), max(i, j)]) }
            b += 1
        }
    }
    return out
}
fn sum(q) { return q.x + q.y + q.z }
```

## cycles-009 — Read one filter sample chosen in proportion to its weight instead of all of them

### Generic form
Before:
```text
fn sample(tex, x, u) {
    let i = floor(x); let w = cubic_weights(x - i)      // four weights >= 0, sum 1
    let sum = 0
    for k in 0..4 { sum += w[k] * tex(i - 1 + k) }
    return sum
}
```
After:
```text
// u: uniform random number in 0..1 (1 excluded), independent for each axis and sample
fn sample(tex, x, u) {
    let i = floor(x); let w = cubic_weights(x - i)
    let k = 0
    while k < 3 and u >= w[k] { u -= w[k]; k += 1 }
    return tex(i - 1 + k)                               // equal to the filter only on average
}
```

## cycles-010 — Start and stop a march at a hull built from the occupied blocks of the data

### Generic form
Before:
```text
// data: samples along a line; f(v) = 0 for v = 0
fn integrate(data, f) {
    let sum = 0
    for i in 0..data.length { sum += f(data[i]) }
    return sum
}
```
After:
```text
fn spans(data) {                                   // once per data set
    let out = []; let open = -1; let n = ceil(data.length / BLOCK)
    for b in 0..=n {
        let full = b < n and data.slice(b * BLOCK, (b + 1) * BLOCK).some(v => v != 0)
        if full and open < 0 { open = b * BLOCK }  // face from empty to occupied
        if not full and open >= 0 { out.push([open, min(b * BLOCK, data.length)]); open = -1 }
    }
    return out }
fn integrate(data, spans, f) {
    let sum = 0
    for s in spans {
        for i in s[0]..s[1] { sum += f(data[i]) } }
    return sum }
```

## cycles-011 — Choose random event positions from an upper bound per region and reject the surplus

### Generic form
Before:
```text
// fixed small steps; the step size decides cost and error
fn first_event(rate, length, rand) {
    let need = -log(1 - rand()); let depth = 0
    for i in 0..STEPS {
        let t = (i + 0.5) * length / STEPS
        depth += rate(t) * length / STEPS
        if depth >= need { return t }
    }
    return INF
}
```
After:
```text
// regions: {end, bound} in order, last end = length; rate(t) <= bound inside each region
fn first_event(rate, regions, rand) {
    let t = 0
    for g in regions {
        while g.bound > 0 {
            t += -log(1 - rand()) / g.bound
            if t >= g.end { break }                      // no memory: restart in the next region
            if rand() * g.bound < rate(t) { return t }   // otherwise a null event
        }
        t = g.end
    }
    return INF
}   // same distribution as the exact process, not the same values
```

## cycles-016 — Keep a second sum of every other sample and stop where both estimates agree

### Generic form
Before:
```text
fn averages(draw, cells, n) {
    let mean = array(cells, 0)
    for c in 0..cells {
        for i in 0..n { mean[c] += draw(c, i) }     // same effort for easy and hard cells
        mean[c] /= n
    }
    return mean
}
```
After:
```text
// draw(c, i) >= 0; EVERY is even; n >= 1 is a multiple of EVERY; the result depends on where sampling stops
fn averages(draw, cells, n) {
    let sum = array(cells, 0); let half = array(cells, 0); let count = array(cells, 0)
    let on = array(cells, true); let far = array(cells, true); let busy = cells
    while busy > 0 {
        for c in 0..cells {
            if on[c] {
                for i in count[c]..count[c] + EVERY {
                    let v = draw(c, i)
                    sum[c] += v
                    if (i & 1) == 0 { half[c] += 2 * v }     // doubled: comparable with sum
                }
                count[c] += EVERY
                far[c] = abs(sum[c] - half[c]) / count[c] >= LIMIT * (0.0001 + sqrt(sum[c] / count[c]))
            }
        }
        busy = 0
        for c in 0..cells {
            on[c] = count[c] < n and (far[c] or any(neighbours(c), k => far[k]))     // a calm cell beside a noisy one goes on
            if on[c] { busy += 1 }
        }
    }
    for c in 0..cells { sum[c] /= count[c] }
    return sum
}
```

## cycles-017 — Pick one item out of thousands by walking down a tree of importance bounds

### Generic form
Before:
```text
// importance of every light for the point p; cost grows with the number of lights
fn pick(lights, p, u) {
    let total = 0
    for l in lights { total += weight(l, p) }
    let x = u * total
    for i in 0..lights.length {
        let w = weight(lights[i], p)
        if x < w or i + 1 == lights.length { return [i, w / total] }
        x -= w
    }
}
```
After:
```text
// node: {a, b, power, lo, hi} or {light, ...}; weight(node, p) > 0; 0 <= u < 1
fn pick(nodes, p, u) {
    let id = 0; let prob = 1
    while nodes[id].light == nil {
        let a = weight(nodes[nodes[id].a], p); let b = weight(nodes[nodes[id].b], p)
        let pa = a / (a + b)
        if u < pa { id = nodes[id].a; prob *= pa; u = u / pa }
        else { id = nodes[id].b; prob *= 1 - pa; u = min((u - pa) / (1 - pa), ALMOST_ONE) }
    }
    return [nodes[id].light, prob]
}   // other probabilities than the full loop, but divided out by prob
```

## cycles-022 — Replace the late, small terms of a recursion by a cheap estimate

### Generic form
Before:
```text
// each level reflects the share 'albedo' of the light it receives
fn light(level, scene) {
    if level == MAX_DEPTH { return 0 }
    let hit = trace(scene, level)
    return hit.emitted + hit.albedo * light(level + 1, scene)
}
```
After:
```text
// open: share of the surroundings that is not blocked nearby; sky: average light from outside
fn light(level, scene) {
    if level == CUT { return open_share(scene, level) * scene.sky }     // one short query
    let hit = trace(scene, level)
    return hit.emitted + hit.albedo * light(level + 1, scene)
}   // an approximation: the result differs from the full recursion
```

## cycles-031 — Mark missing blocks as requested, finish the batch, load them together and repeat the affected items

### Generic form
Before:
```text
// everything is loaded in advance, whether it is used or not
fn render(items, store, out) {
    let cache = []
    for t in 0..store.tiles { cache[t] = load(store, t) }
    for i in items { out[i.id] = shade(i, cache) }
}
```
After:
```text
// request flags are bytes that any number of lanes may set to the same value
fn render(items, store, out) {
    let cache = array(store.tiles, nil); let wanted = array(store.tiles, false); let todo = items
    while todo.length > 0 {
        let again = []
        for i in todo {                                  // one parallel batch
            let miss = i.tiles.filter(t => cache[t] == nil)
            if miss.length == 0 { out[i.id] = shade(i, cache) }
            else { for t in miss { wanted[t] = true }; again.push(i) }
        }
        for t in 0..store.tiles { if wanted[t] { cache[t] = load(store, t); wanted[t] = false } }
        todo = again
    }
}
```

## cycles-057 — Process the corners of an interpolation cell in parallel lanes

### Generic form
Before:
```text
// fx, fy: position inside the cell; grad(h, x, y): dot product with a gradient chosen by h
fn noise(ix, iy, fx, fy, sx, sy) {
    let a = grad(hash(ix, iy), fx, fy)
    let b = grad(hash(ix + 1, iy), fx - 1, fy)
    let c = grad(hash(ix, iy + 1), fx, fy - 1)
    let d = grad(hash(ix + 1, iy + 1), fx - 1, fy - 1)
    return lerp(lerp(a, b, sx), lerp(c, d, sx), sy)
}
```
After:
```text
fn noise(ix, iy, fx, fy, sx, sy) {
    let g = [0, 0, 0, 0]
    for k in 0..4 {                                  // one pass over four lanes
        let ox = k & 1; let oy = k >> 1              // constant vectors 0101 and 0011
        g[k] = grad(hash(ix + ox, iy + oy), fx - ox, fy - oy)
    }
    let r = [0, 0]
    for k in 0..2 { r[k] = g[2 * k] + sx * (g[2 * k + 1] - g[2 * k]) }     // two lanes
    return r[0] + sy * (r[1] - r[0])
}   // hash and grad must exist in vector form without table lookups
```

## cycles-082 — Let one owner write shared borders in a first pass and fill the insides in a second

### Generic form
Before:
```text
// patches p and p + 1 share the point p * S + S; done one after the other
fn fill(n, border, inner) {
    let out = array(n * S + 1, 0)
    for p in 0..n {
        out[p * S] = border(p); out[p * S + S] = border(p + 1)       // written twice
        for i in 1..S { out[p * S + i] = inner(out[p * S], out[p * S + S], i) }
    }
    return out
}
```
After:
```text
fn set_border(out, p, n, border) {              // border p belongs to patch p
    out[p * S] = border(p)
    if p + 1 == n { out[n * S] = border(n) }
}
fn set_inside(out, p, inner) {
    for i in 1..S { out[p * S + i] = inner(out[p * S], out[p * S + S], i) }
}
fn fill(n, border, inner) {
    let out = array(n * S + 1, 0)
    parallel_for(n, p => set_border(out, p, n, border))
    parallel_for(n, p => set_inside(out, p, inner))      // starts after all borders are done
    return out
}   // n >= 1
```

## cycles-084 — Put follow-up work into its own pool so that the main item can go on at once

### Generic form
Before:
```text
// each item makes 'steps' steps; every step starts one side task
fn run(items) {
    let rounds = 0; let busy = items.slice()
    while busy.length > 0 {
        for it in busy { main_step(it) }
        for it in busy { side_task(it.id, it.steps) }    // the item waits for its task
        rounds += 2
        busy = busy.filter(it => it.steps > 0)
    }
    return rounds
}
```
After:
```text
// CAP >= number of items; side_task only adds to a sum, so its order is free
fn run(items) {
    let rounds = 0; let busy = items.slice(); let pool = []
    while busy.length > 0 or pool.length > 0 {
        if busy.length == 0 or pool.length + busy.length > CAP {
            for t in pool { side_task(t.id, t.steps) }
            pool = []
        } else {
            for it in busy { main_step(it); pool.push({id: it.id, steps: it.steps}) }
            busy = busy.filter(it => it.steps > 0)
        }
        rounds += 1
    }
    return rounds }
```

## cycles-085 — Include the expected gain in utilisation when you predict how long a larger batch takes

### Generic form
Before:
```text
// last batch: units, seconds, occupancy 0..1; returns the size of the next batch
fn next_batch(last, limit) {
    let want = last.units
    if last.occupancy > 0 and last.occupancy < 0.5 {
        want = round(last.units * 0.7 / last.occupancy)
    }
    let per_unit = last.seconds / last.units
    if want * per_unit > limit { want = max(1, floor(limit / per_unit)) }
    return want
}
```
After:
```text
fn next_batch(last, limit) {
    let want = last.units; let gain = 1
    if last.occupancy > 0 and last.occupancy < 0.5 {
        gain = 0.7 / last.occupancy                        // target occupancy 0.7
        want = round(last.units * gain)
    }
    let per_unit = last.seconds / last.units / gain        // units get cheaper as the device fills
    if want * per_unit > limit { want = max(1, floor(limit / per_unit)) }
    return want
}
```

## cycles-086 — Let a fast idle worker take back a unit that a slow worker has begun

### Generic form
Before:
```text
// slow worker needs cost_slow per step, fast one cost_fast; both start at time 0
fn finish_time(steps, cost_slow, cost_fast, fast_free_at) {
    return max(fast_free_at, steps * cost_slow)      // fast worker idles at the end
}
```
After:
```text
// the slow worker tests the flag after each step; MOVE is the cost of the hand-over
fn finish_time(steps, cost_slow, cost_fast, fast_free_at) {
    let slow_alone = max(fast_free_at, steps * cost_slow)
    let done = min(steps, ceil(fast_free_at / cost_slow))       // steps done when it stops
    let start = max(fast_free_at, done * cost_slow) + MOVE
    let taken = start + (steps - done) * cost_fast
    return min(slow_alone, taken)                               // steal only if it helps
}
```

## cycles-087 — Hand the branches of a splitting item to idle slots instead of running them in sequence

### Generic form
Before:
```text
// slots: remaining work per slot, 0 = idle; one item must run 'branches' units
fn rounds(slots, item, branches) {
    slots[item] = branches                         // all in sequence in its own slot
    let t = 0
    while max(...slots) > 0 { for i in 0..slots.length { if slots[i] > 0 { slots[i] -= 1 } }; t += 1 }
    return t
}
```
After:
```text
// claiming a slot must be atomic when several items fork at the same time
fn rounds(slots, item, branches) {
    let left = branches
    for i in 0..slots.length {
        if i != item and slots[i] == 0 and left > 1 { slots[i] = 1; left -= 1 }   // copy the state here
    }
    slots[item] = left
    let t = 0
    while max(...slots) > 0 { for i in 0..slots.length { if slots[i] > 0 { slots[i] -= 1 } }; t += 1 }
    return t
}
```

## cycles-091 — Sort by program only inside chunks so that neighbours stay close in memory as well

### Generic form
Before:
```text
fn order_all(program, n) {
    let start = array(P + 1, 0); let out = array(n, 0)
    for i in 0..n { start[program[i] + 1] += 1 }
    for p in 0..P { start[p + 1] += start[p] }
    for i in 0..n { out[start[program[i]]] = i; start[program[i]] += 1 }
    return out                       // neighbours in out may be n items apart
}
```
After:
```text
// every index stays inside its own chunk of size CHUNK
fn order_chunks(program, n) {
    let out = array(n, 0); let lo = 0
    while lo < n {
        let hi = min(lo + CHUNK, n)
        let start = array(P + 1, 0)                     // may live in local memory
        for i in lo..hi { start[program[i] + 1] += 1 }
        for p in 0..P { start[p + 1] += start[p] }
        for i in lo..hi { out[lo + start[program[i]]] = i; start[program[i]] += 1 }
        lo = hi
    }
    return out
}
```

## cycles-094 — Scramble a bit-tree sequence with a hash on the reversed index instead of stored tables

### Generic form
Before:
```text
// flips bit b by a hash of the seed and all higher bits
fn scramble(x, seed) {
    let out = 0
    for b in 0..32 {
        let higher = b == 31 ? 0 : x >> (b + 1)
        let flip = hash(higher, b, seed) & 1
        out = out | ((((x >> b) ^ flip) & 1) << b)
    }
    return u32(out)
}
```
After:
```text
// every step lets a bit depend only on lower bits, so blocks of 2^k values stay blocks
fn scramble(x, seed) {
    let v = reverse_bits(x)
    v = u32(v ^ mul32(v, 0x3d20adea))
    v = u32(v + seed)
    v = mul32(v, u32((seed >> 16) | 1))
    v = u32(v ^ mul32(v, 0x05526c56))
    v = u32(v ^ mul32(v, 0x53a22864))
    return reverse_bits(v)
}   // another scramble than the slow form, with the same block structure
```

## cycles-097 — Profile by storing the current activity in a variable and sampling it from another thread

### Generic form
Before:
```text
// clock() costs time itself and is called twice per section
fn section(stats, id, body) {
    let t = clock()
    body()
    stats[id] += clock() - t
}
```
After:
```text
// state.now is one atomic word per worker; relaxed order is enough
fn section(state, id, body) {
    let previous = state.now
    state.now = id
    body()
    state.now = previous
}
fn sampler(states, counts, start, period, running) {
    let k = 0
    while running() {
        for s in states { counts[s.now] += 1 }
        k += 1; sleep_until(start + k * period)       // absolute time: errors do not add up
    }
}
```
