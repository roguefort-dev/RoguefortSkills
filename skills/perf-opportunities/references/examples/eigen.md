# Before/after examples for eigen cards (49 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## eigen-NNN /{p=1;print;next} /^## /{p=0} p' eigen.md

## eigen-002 — Skip the preparation step when the data already sits in the nearest cache

### Generic form
Before:
```text
// c = a * b
pack_left(a)
pack_right(b)
multiply_packed(c)
```
After:
```text
// c = a * b; the span counts the gaps between columns
fn span(rows, cols, stride) { return cols == 0 ? 0 : (cols - 1) * abs(stride) + rows }
let small = span(rows, depth, stride_a) <= L1 && span(depth, cols, stride_b) <= L1
if small && span(rows, cols, stride_c) <= L1 {
    multiply_in_place(c, a, b)               // no copy, no buffer
} else {
    pack_left(a)
    pack_right(b)
    multiply_packed(c)
}
```

## eigen-003 — Use each stored entry of a symmetric matrix for two results at once

### Generic form
Before:
```text
// y += s * x, only s[i, j] with i >= j is stored
for i in 0..n {
    for j in 0..n {
        y[i] += (i >= j ? s[i, j] : s[j, i]) * x[j]
    }
}
```
After:
```text
// y += s * x, only s[i, j] with i >= j is stored
for j in 0..n {
    let xj = x[j], t = 0
    y[j] += s[j, j] * xj
    for i in j + 1..n {                      // one load of s serves two results
        y[i] += s[i, j] * xj
        t += s[i, j] * x[i]
    }
    y[j] += t
}
```

## eigen-004 — Compute one half of a symmetric result with rectangles and small diagonal squares

### Generic form
Before:
```text
// c += a * transpose(a); only the lower half of c is wanted
for i in 0..n {
    for j in 0..n { c[i, j] += row_dot(i, j) }
}
```
After:
```text
// the upper half of c is not touched, by design
for j0 in 0..n step B {
    let j1 = min(j0 + B, n)
    let tile = zeros(B, B)
    for i in j0..j1 {                        // the full kernel writes a small square
        for j in j0..j1 { tile[i - j0, j - j0] = row_dot(i, j) }
    }
    for i in j0..j1 {
        for j in j0..=i { c[i, j] += tile[i - j0, j - j0] }
    }
    for i in j1..n {                         // plain rectangle under the square
        for j in j0..j1 { c[i, j] += row_dot(i, j) }
    }
}
```

## eigen-005 — Add long inputs as a tree of blocks to gain accuracy without slowing down

### Generic form
Before:
```text
fn total(x, from, to) {
    let s = 0
    for i in from..to { s += x[i] }          // error grows with the length
    return s
}
```
After:
```text
// other order of additions: rounding differs, usually for the better
fn total(x, from, to) {
    if to - from <= LEAF {                   // long enough to hide the calls
        let s = 0
        for i in from..to { s += x[i] }
        return s
    }
    let mid = from + floor((to - from) / 2)
    return total(x, from, mid) + total(x, mid, to)
}
```

## eigen-006 — Simplify a permutation of axes before choosing a loop

### Generic form
Before:
```text
// order[k] = input axis that becomes output axis k; the last axis is contiguous
let runs = []
for axis in order { runs.push([dims[axis], axis]) }
```
After:
```text
// same data order from fewer loops
let rank = [], kept = 0, runs = [], last = -2
for d in dims { rank.push(kept); kept += d != 1 }         // axes of size 1 do not count
for axis in order {
    if dims[axis] == 1 { continue }
    if rank[axis] == last + 1 {
        runs[len(runs) - 1][0] *= dims[axis]              // follows its neighbour: one axis
    } else {
        runs.push([dims[axis], rank[axis]])
    }
    last = rank[axis]
}
```

## eigen-007 — Combine several reflections into one block update

### Generic form
Before:
```text
// each step: a = a - tau * v * (v^T * a), two slow passes over a
for k in 0..b {
    let w = row_times_matrix(v[k], a)
    subtract_outer(a, v[k], w, tau[k])
}
```
After:
```text
// the same in three products, for b >= 1; rounding differs
let t = zeros(b, b)                          // lower triangle, small
for k in 0..b {
    let d = products_with(v, k, v[k])        // v[0..k] times v[k]
    for j in 0..k {
        for i in j..k { t[k, j] -= tau[k] * d[i] * t[i, j] }
    }
    t[k, k] = tau[k]
}
let w = multiply(v, a)                       // b rows, one pass over a
subtract_product(a, v, multiply(t, w))       // a -= v^T * (t * w)
```

## eigen-008 — Merge several updates of one matrix into a single pass

### Generic form
Before:
```text
for j in 0..n { for i in j..n { a[i, j] -= c00 * u[i] * u[j] } }
for j in 0..n { for i in j..n { a[i, j] -= c11 * v[i] * v[j] } }
for j in 0..n {
    for i in j..n { a[i, j] -= c01 * (u[i] * v[j] + v[i] * u[j]) }
}
```
After:
```text
// one pass; rounding differs
for j in 0..n {
    let p = c00 * u[j] + c01 * v[j]          // combine the factors per column
    let q = c01 * u[j] + c11 * v[j]
    for i in j..n { a[i, j] -= u[i] * p + v[i] * q }
}
```

## eigen-009 — Accumulate many small rotations and apply them as one product

### Generic form
Before:
```text
// a is stored by columns; each rotation mixes two rows, one cache line per item
for r in rotations {                         // r.i and r.j lie in first..first + b
    for col in 0..n { rotate(a, col, r) }
}
```
After:
```text
// a is stored by columns; rounding differs
let q = identity(b)
for r in rotations {                         // r.i and r.j lie in first..first + b
    rotate_small(q, r.i - first, r.j - first, r.c, r.s)
}
for col in 0..n {                            // one matrix product, column by column
    let x = a[col].slice(first, first + b)
    for i in 0..b {
        let sum = 0
        for k in 0..b { sum += q[i, k] * x[k] }
        a[col, first + i] = sum
    }
}
```

## eigen-010 — Solve small diagonal triangles and leave the rest to products

### Generic form
Before:
```text
for i in 0..n {                              // l is lower triangular, x starts as b
    for k in 0..i { x[i] -= l[i, k] * x[k] }
    x[i] /= l[i, i]                          // every row waits for the one before
}
```
After:
```text
// l is lower triangular, x starts as b
for i0 in 0..n step B {
    let i1 = min(i0 + B, n)
    for i in i0..i1 {                        // small triangle on the diagonal
        for k in i0..i { x[i] -= l[i, k] * x[k] }
        x[i] /= l[i, i]
    }
    subtract_product(x, l, i0, i1, n)        // x[i1..n] -= l[i1..n, i0..i1] * x[i0..i1]
}
```

## eigen-011 — Cut a chain where the connection is too small to matter

### Generic form
Before:
```text
solve_chain(d, e, 0, n)                      // cost grows faster than n
```
After:
```text
// e[i] links i and i + 1; error at most EPS * largest entry, by design
let limit = EPS * largest_abs(d, e), from = 0
for i in 0..n {
    if i == n - 1 || abs(e[i]) <= limit {
        solve_chain(d, e, from, i + 1)       // independent parts, often tiny
        from = i + 1
    }
}
```

## eigen-013 — Reduce a tall matrix to a small square one before iterating

### Generic form
Before:
```text
// a has many more rows than columns
let r = iterate(a)                           // every sweep touches all rows
```
After:
```text
// a has many more rows than columns; rounding differs
let f = split_tall(a)                        // a = f.q * f.r, one pass; f.r is cols by cols
let r = iterate(f.r)                         // every sweep touches the small square
r.u = multiply(f.q, r.u)                     // apply the long factor once, at the end
```

## eigen-014 — Decide on a random projection, then work on the full data

### Generic form
Before:
```text
let pick = choose_columns(a, b)              // each choice updates the whole of a
```
After:
```text
// usually other columns, by design; g is random, with b rows
let y = multiply(g, a)                       // b rows instead of many
let pick = choose_columns(y, b)              // all b choices on the small matrix
```

## eigen-015 — Reorder a chain of products so that the slow step stays small

### Generic form
Before:
```text
// y = s * inverse(r) * w; s and r are b by b, w is b by many
let t = solve_upper(r, w)                    // a slow solve on the wide matrix
let y = multiply(s, t)
```
After:
```text
// y = s * inverse(r) * w; s and r are b by b, w is b by many; rounding differs
let t = solve_upper_right(s, r)              // t * r = s, only b by b
let y = multiply(t, w)                       // the wide part is one fast product
```

## eigen-017 — Exploit a diagonal plus low-rank structure in products and solves

### Generic form
Before:
```text
// (diag(d) + u * v^T) * x = b; u and v are n by k
let m = add_diagonal(multiply(u, transpose(v)), d)
let x = solve(m, b)                          // n * n memory, n^3 steps
```
After:
```text
// (diag(d) + u * v^T) * x = b; u and v are n by k; no d is 0; other rounding
let y = divide_items(b, d)                   // solution without the extra columns
let z = divide_rows(u, d)
let small = add_ones(multiply(transpose(v), z))       // k by k
let c = solve(small, multiply_vector(transpose(v), y))
let x = subtract(y, multiply_vector(z, c))
```

## eigen-018 — Apply a Kronecker product one factor at a time

### Generic form
Before:
```text
// y = (A kron B) * x; A is m by m, B is n by n
for i in 0..m * n {
    for j in 0..m * n {
        y[i] += a[floor(i / n), floor(j / n)] * b[i % n, j % n] * x[j]
    }
}
```
After:
```text
// y = (A kron B) * x; A is m by m, B is n by n; rounding differs
let t = zeros(m, n)
for i in 0..m {                              // t = X * transpose(B); X holds x by rows
    for j in 0..n { for k in 0..n { t[i, j] += x[i * n + k] * b[j, k] } }
}
for i in 0..m {                              // Y = A * t
    for k in 0..m { for j in 0..n { y[i * n + j] += a[i, k] * t[k, j] } }
}
```

## eigen-019 — Compute common sub-determinants once

### Generic form
Before:
```text
// determinant of a 4 by 4 matrix: expand along column 3
let d = 0
for i in 0..4 {
    let sign = i % 2 == 0 ? -1 : 1
    d += sign * m[i, 3] * det3_without_row(m, i)      // 9 products or more each time
}
```
After:
```text
// determinant of a 4 by 4 matrix; rounding may differ
let s01 = det2(m, 0, 1), s02 = det2(m, 0, 2), s03 = det2(m, 0, 3)
let s12 = det2(m, 1, 2), s13 = det2(m, 1, 3), s23 = det2(m, 2, 3)     // columns 0 and 1
let t0 = m[1, 2] * s23 - m[2, 2] * s13 + m[3, 2] * s12
let t1 = m[0, 2] * s23 - m[2, 2] * s03 + m[3, 2] * s02
let t2 = m[0, 2] * s13 - m[1, 2] * s03 + m[3, 2] * s01
let t3 = m[0, 2] * s12 - m[1, 2] * s02 + m[2, 2] * s01
let d = m[1, 3] * t1 - m[0, 3] * t0 + m[3, 3] * t3 - m[2, 3] * t2
```

## eigen-020 — Sum sparse rows in a dense scratch row with a list of touched places

### Generic form
Before:
```text
// sum of scaled sparse rows; x.at, x.value: sorted places and values
let at = [], value = []
for t in terms {
    let m = merge_rows(at, value, t.row, t.factor)    // walks the whole result again
    at = m.at; value = m.value
}
```
After:
```text
// sum of scaled sparse rows; seen starts as all false and is left that way
let at = []
for t in terms {
    for k in 0..len(t.row.at) {
        let j = t.row.at[k], v = t.row.value[k] * t.factor
        if seen[j] { sum[j] += v } else { seen[j] = true; sum[j] = v; at.push(j) }
    }
}
sort_numbers(at)
let value = []
for j in at { value.push(sum[j]); seen[j] = false }   // clears only what was used
```

## eigen-021 — Sort the touched places or scan all flags, whichever is cheaper

### Generic form
Before:
```text
sort_numbers(touched)                        // always sorts the touched places
let out = touched
```
After:
```text
// same list, from the cheaper way; seen[j] is set for every touched place
let m = len(touched), out = touched
if m * log2(m + 1) * SORT_COST < rows {
    sort_numbers(out)
} else {
    out = []
    for j in 0..rows {                       // reads one flag for each row
        if seen[j] { out.push(j) }
    }
}
```

## eigen-022 — Order the unknowns so that elimination creates few new entries

### Generic form
Before:
```text
let order = []
for v in 0..n { order.push(v) }              // natural order
let fill = eliminate_all(graph, order)
```
After:
```text
// usually far fewer new links; the answer of the solver is the same
let order = [], work = copy_graph(graph)
for step in 0..n {
    let v = node_with_fewest_links(work)
    order.push(v)
    connect_neighbours_and_remove(work, v)   // what elimination will do to the graph
}
let fill = eliminate_all(graph, order)
```

## eigen-023 — Shorten paths in a tree while you walk them

### Generic form
Before:
```text
// lower[i] = columns j < i with an entry in row i; parent of each column
for i in 0..n {
    parent[i] = -1
    for start in lower[i] {
        let j = start
        while parent[j] != -1 && parent[j] != i { j = parent[j] }     // long walks
        if j != i { parent[j] = i }
    }
}
```
After:
```text
// lower[i] = columns j < i with an entry in row i; parent of each column
for i in 0..n {
    parent[i] = -1; jump[i] = -1
    for start in lower[i] {
        let j = start
        while j != -1 && j != i {
            let next = jump[j]
            jump[j] = i                      // next time straight to i
            if next == -1 { parent[j] = i }
            j = next
        }
    }
}
```

## eigen-024 — Find the affected columns first, then compute only with them

### Generic form
Before:
```text
// l is lower triangular, by columns, ones on the diagonal; x starts as b, mostly zero
for j in 0..n {
    if x[j] != 0 { subtract_column(x, l, j) }        // looks at all n columns
}
```
After:
```text
// l is lower triangular, by columns, ones on the diagonal; x starts as b, mostly zero
let order = []
for j in places_of_b {                       // follow the links j -> rows of column j
    if !seen[j] { depth_first(l, j, seen, order) }    // appends j after its successors
}
for k in reversed(0..len(order)) {           // every column before those it changes
    subtract_column(x, l, order[k])
}
for j in order { seen[j] = false }
```

## eigen-025 — Rewrite an expression into the forms that the best kernel supports

### Generic form
Before:
```text
let t = multiply(b, c)                       // d = a - b * c
for i in 0..n {
    for j in 0..m { d[i, j] = a[i, j] - t[i, j] }
}
```
After:
```text
// d = a - b * c; d shares no memory with b or c; rounding may differ
for i in 0..n {
    for j in 0..m { d[i, j] = a[i, j] }
}
subtract_product(d, b, c)                    // the kernel that updates in place
```

## eigen-027 — Compute just the diagonal when only the diagonal of a product is read

### Generic form
Before:
```text
let full = multiply(a, b)                    // n * n * depth steps
for i in 0..n { d[i] = full[i, i] }
```
After:
```text
for i in 0..n {                              // n * depth steps
    let s = 0
    for k in 0..depth { s += a[i, k] * b[k, i] }
    d[i] = s
}
```

## eigen-028 — Postpone wide updates and refresh only the column that is needed next

### Generic form
Before:
```text
for k in 0..b {
    let p = make_pair(column(a, k), k)       // two vectors v and w
    for i in 0..n {
        for j in 0..n { a[i, j] -= p.v[i] * p.w[j] + p.w[i] * p.v[j] }
    }
}
```
After:
```text
// other order of subtraction, so rounding may differ
let v = [], w = []
for k in 0..b {
    let c = column(a, k)
    for q in 0..k {                          // catch up on this column alone
        for i in 0..n { c[i] -= v[q][i] * w[q][k] + w[q][i] * v[q][k] }
    }
    let p = make_pair(c, k)
    v.push(p.v); w.push(p.w)
}
subtract_products(a, v, w)                   // all b updates in one tiled pass
```

## eigen-030 — Decide by cost whether to store an operand or compute it again

### Generic form
Before:
```text
for j in 0..cols {                           // y = column * transpose(w)
    for i in 0..rows { y[i, j] = column(i) * w[j] }   // column(i) computed cols times
}
```
After:
```text
// column(i) has no side effects
let stored = null
if cols * COST > COST + (1 + cols) * LOAD {  // compute once, write, then read
    stored = zeros(rows)
    for i in 0..rows { stored[i] = column(i) }
}
for j in 0..cols {                           // y = column * transpose(w)
    for i in 0..rows { y[i, j] = (stored == null ? column(i) : stored[i]) * w[j] }
}
```

## eigen-031 — Update a norm by the part that was removed, and recompute when precision is lost

### Generic form
Before:
```text
// norm of each column without its first k items
for j in k..n { norm[j] = norm_from(a[j], k) }        // reads the rest again
```
After:
```text
// norm of each column without its first k items, up to rounding; direct starts as norm
for j in k..n {
    if norm[j] == 0 { continue }
    let t = abs(a[j, k - 1]) / norm[j]
    t = max(0, (1 + t) * (1 - t))            // share of the square that is left
    let drift = norm[j] / direct[j]
    if t * drift * drift <= SMALL {          // too many digits lost: start afresh
        norm[j] = norm_from(a[j], k)
        direct[j] = norm[j]
    } else {
        norm[j] *= sqrt(t)
    }
}
```

## eigen-032 — Notice when the prepared inner block never changes and keep it

### Generic form
Before:
```text
for k0 in 0..depth step KC {
    for i0 in 0..rows step MC {
        pack_left(i0, k0)
        for j0 in 0..cols step NC {
            pack_right(k0, j0)               // again for each block of rows
            multiply(i0, k0, j0)
        }
    }
}
```
After:
```text
let once = KC >= depth && NC >= cols         // a single right block, still in the buffer
for k0 in 0..depth step KC {
    for i0 in 0..rows step MC {
        pack_left(i0, k0)
        for j0 in 0..cols step NC {
            if !once || i0 == 0 { pack_right(k0, j0) }
            multiply(i0, k0, j0)
        }
    }
}
```

## eigen-035 — Separate the analysis of the structure from the work on the values

### Generic form
Before:
```text
for m in steps {                             // same places, new values each time
    let plan = analyse(m)                    // ordering, sizes, memory
    results.push(factor(plan, m))
}
```
After:
```text
let plan = null
for m in steps {                             // same places, new values each time
    if plan == null { plan = analyse(m) }    // must be redone if a place changes
    results.push(factor(plan, m))
}
```

## eigen-043 — End the factorization as soon as the remaining part is noise

### Generic form
Before:
```text
let rank = 0
for k in 0..n {
    eliminate(a, k, largest_entry(a, k))
}
for k in 0..n {
    if abs(a[k, k]) > EPS * abs(a[0, 0]) { rank += 1 }
}
```
After:
```text
let rank = n, first = 0
for k in 0..n {
    let p = largest_entry(a, k)              // of the part that is left
    if k == 0 { first = p.size }
    if p.size <= EPS * first {               // the remaining steps change nothing of note
        rank = k
        break
    }
    eliminate(a, k, p)
}
```

## eigen-048 — Give unused cache space to more rows when the inner dimension is short

### Generic form
Before:
```text
// tile(i, h, j): h rows of a times NR columns of b over the whole depth
for i in 0..rows step MR {
    for j in 0..cols step NR {               // reads all of b for each MR rows
        tile(i, min(MR, rows - i), j)
    }
}
```
After:
```text
// a short depth leaves room in the first cache for several row tiles
let room = CACHE - depth * NR                // counted in numbers
let block = MR * max(1, floor(room / max(1, depth * MR)))
for i0 in 0..rows step block {
    for j in 0..cols step NR {
        for i in i0..min(i0 + block, rows) step MR {
            tile(i, min(MR, rows - i), j)
        }
    }
}
```

## eigen-054 — Use plain narrow stores when the next instructions load the data again

### Generic form
Before:
```text
store_first(tmp, 4, 3, v)                    // masked store of three lanes
let r = load4(tmp, 4)                        // waits until the store has left the queue
```
After:
```text
tmp[4] = v[0]                                // plain stores, whose data can be forwarded
tmp[5] = v[1]
tmp[6] = v[2]
let r = load4(tmp, 4)
```

## eigen-061 — Merge the values themselves when the question is whether any is non-zero

### Generic form
Before:
```text
// is any of the integers non-zero?
let any = false
for i in 0..n {
    any |= x[i] != 0                         // compare, then merge
}
```
After:
```text
// is any of the integers non-zero?
let bits = 0
for i in 0..n {
    bits |= x[i]                             // merge only
}
let any = bits != 0
```

## eigen-062 — Protect a norm from overflow with one scale per block

### Generic form
Before:
```text
let r = 0                                    // x is finite
for i in 0..n {
    r = hypot(r, x[i])                       // slow and strictly one after another
}
```
After:
```text
let scale = 0, sum = 0                       // x is finite and has no subnormal values
for i0 in 0..n step B {
    let i1 = min(i0 + B, n), big = largest_abs(x, i0, i1)
    if big > scale {
        sum *= (scale / big) * (scale / big)
        scale = big
    }
    if scale > 0 {
        for i in i0..i1 { let v = x[i] / scale; sum += v * v }
    }
}
let r = scale * sqrt(sum)
```

## eigen-063 — Scale by a power of two instead of by the exact maximum

### Generic form
Before:
```text
// bring x near 1, solve, scale back; big = largest |x| > 0
for i in 0..n { y[i] = x[i] / big }          // rounds each item, divides each item
let r = solve(y) * big
```
After:
```text
// bring x near 1, solve, scale back; big = largest |x| > 0
let p = power_of_two_at_most(big)            // p and 1 / p must be normal numbers
let q = 1 / p
for i in 0..n { y[i] = x[i] * q }            // exact, unless it falls below normal range
let r = solve(y) * p
```

## eigen-064 — Multiply by a huge power of two in balanced factors

### Generic form
Before:
```text
// y = a * 2^e, although 2^e alone may be out of range; |e| <= 2044
let b = floor(e / 4)
let c = power_of_two(b), d = power_of_two(e - 3 * b)
let y = (((a * c) * c) * c) * d              // four multiplications in a row
```
After:
```text
// y = a * 2^e, although 2^e alone may be out of range; |e| <= 2044
let b = floor(e / 4)
let c = power_of_two(b), d = power_of_two(e - 3 * b)
let y = ((a * c) * (c * c)) * d              // a * c first: d may be larger than 1
```

## eigen-065 — Keep the lost digits of a critical product in a second variable

### Generic form
Before:
```text
// 2^(y * l), split into 2^n and 2^r
let p = y * l
let n = round(p)
let r = p - n                                // the error of p is large next to r
```
After:
```text
// 2^(y * (l + l_low)); more accurate by design; no overflow in y * l
let p = y * l
let p_low = fma(y, l, -p) + y * l_low        // exact error of p, and the low part
let n = round(p)
let r = (p - n) + p_low                      // p - n is exact
```

## eigen-076 — Pad small triangles with zeros so that one rectangular kernel serves all

### Generic form
Before:
```text
// c += t * b, t is lower triangular; what is stored over its diagonal is not part of it
for i in 0..n {
    for j in 0..cols {
        for k in 0..=i { c[i, j] += t[i, k] * b[k, j] }    // another length for each row
    }
}
```
After:
```text
// c += t * b, t is lower triangular; b must be finite, since 0 * infinity is not 0
let small = zeros(B, B)
for k0 in 0..n step B {
    let w = min(B, n - k0)
    for k in 0..w {
        for i in k..w { small[i, k] = t[k0 + i, k0 + k] }  // the other half stays 0
    }
    multiply_add(c, k0, small, 0, 0, w, k0, w)             // same kernel for both
    multiply_add(c, k0 + w, t, k0 + w, k0, n - k0 - w, k0, w)
}
```

## eigen-080 — Find the maximum with vectors and locate its position only once

### Generic form
Before:
```text
let best = x[0], at = 0                      // n >= 1, no NaN
for i in 1..n {
    if x[i] > best { best = x[i]; at = i }
}
```
After:
```text
let best = x[0], block = 0                   // n >= 1, no NaN
for i in 0..n step W {
    let top = largest(x, i, min(i + W, n))   // lanes only, no positions
    if top > best {
        best = top
        block = i
    }
}
let at = block
while x[at] != best { at += 1 }              // one short search at the end
```

## eigen-082 — Treat arrays of booleans as byte lanes

### Generic form
Before:
```text
for i in 0..n {
    r[i] = a[i] && b[i] ? 1 : 0
}
```
After:
```text
// every flag is a byte that holds 0 or 1
let i = 0
while i + 4 <= n {
    store32(r, i, load32(a, i) & load32(b, i))    // 16 or more with vector registers
    i += 4
}
while i < n {
    r[i] = a[i] & b[i]
    i += 1
}
```

## eigen-089 — Factor a narrow panel first and update the rest once per panel

### Generic form
Before:
```text
// Cholesky factor in the lower triangle of a; a is positive definite
for k in 0..n {
    a[k, k] = sqrt(a[k, k])
    for i in k + 1..n { a[i, k] /= a[k, k] }
    for j in k + 1..n {                      // walks the whole rest n times
        for i in j..n { a[i, j] -= a[i, k] * a[j, k] }
    }
}
```
After:
```text
// Cholesky factor in the lower triangle of a; a is positive definite; rounding differs
for k0 in 0..n step B {
    let k1 = min(k0 + B, n)
    factor_panel(a, k0, k1)                  // columns k0..k1, rows k0..n
    subtract_product(a, k0, k1)              // a -= P * transpose(P) for k1..n, in tiles
}
```

## eigen-094 — Store neighbouring columns with equal structure as one dense block

### Generic form
Before:
```text
for c in 0..cols {                           // columns share the same list of rows
    for k in 0..len(rows_of[c]) { y[rows_of[c][k]] += value[c][k] * x[c] }
}
```
After:
```text
// rows, value: one list of places and one dense block for the whole group
let t = zeros(len(rows))
for c in 0..cols {
    for k in 0..len(rows) { t[k] += value[c][k] * x[c] }      // dense and in lanes
}
for k in 0..len(rows) { y[rows[k]] += t[k] }                  // places used once
```

## eigen-095 — Trade memory for a simpler access pattern in a loop that runs often

### Generic form
Before:
```text
// a holds only the entries on and under the diagonal of a symmetric matrix
for r in 0..n {
    for k in a.start[r]..a.start[r + 1] {
        let c = a.at[k]
        y[r] += a.value[k] * x[c]
        if c != r { y[c] += a.value[k] * x[r] }       // writes to scattered places
    }
}
```
After:
```text
// full holds both halves; twice the reads, but each row writes only its own result
parallel for r in 0..n {
    let sum = 0
    for k in full.start[r]..full.start[r + 1] { sum += full.value[k] * x[full.at[k]] }
    y[r] += sum
}
```

## eigen-098 — Keep a gap at the end of each row of a packed table

### Generic form
Before:
```text
// all rows packed without gaps: start has rows + 1 entries
fn append(row, x) {
    data.splice(start[row + 1], 0, x)        // moves everything behind it
    for r in row + 1..len(start) { start[r] += 1 }
}
```
After:
```text
// row r owns data[start[r]..start[r + 1]], of which the first used[r] items are filled
fn append(row, x) {
    if start[row] + used[row] == start[row + 1] {
        make_room(row)                       // rare: move the rows and widen the gaps
    }
    data[start[row] + used[row]] = x
    used[row] += 1
}
```

## eigen-114 — Prepare common data in parts and start with your own part

### Generic form
Before:
```text
fn worker(me, threads) {
    let mine = pack_all(b)                   // each thread packs all of b
    multiply_part(me, mine, 0, threads)
}
```
After:
```text
fn worker(me, threads) {
    pack_part(shared, b, me)
    publish(ready, me)                       // release: the data before the flag
    for k in 0..threads {
        let j = (me + k) % threads           // own part first, while others still pack
        wait_until_ready(ready, j)
        multiply_part(me, shared, j, j + 1)
    }
}
```

## eigen-116 — Keep data per thread in a small insert-only hash table

### Generic form
Before:
```text
fn mine(id) {
    lock(m)
    if !map.has(id) { map.set(id, create()) }
    let value = map.get(id)
    unlock(m)
    return value
}
```
After:
```text
// more slots than threads; entries are never removed; one thread per id
fn mine(id) {
    let i = hash(id) % slots, fresh = null
    while true {
        let e = load_slot(i)
        if e == null {
            if fresh == null { fresh = { owner: id, value: create() } }
            if put_if_empty(i, fresh) { return fresh.value }
        } else if e.owner == id { return e.value } else { i = (i + 1) % slots }
    }
}
```

## eigen-119 — Split work by items and not by rows

### Generic form
Before:
```text
// start[r] = number of items before row r; part t gets rows cut[t]..cut[t + 1]
for t in 0..=parts {
    cut[t] = floor(rows * t / parts)         // equal rows, unequal work
}
```
After:
```text
// start[r] = number of items before row r; part t gets rows cut[t]..cut[t + 1]
for t in 0..=parts {
    let goal = start[rows] * t / parts
    cut[t] = first_at_least(start, goal)     // binary search, no extra array
}
cut[parts] = rows                            // include empty rows at the end
```

## eigen-122 — Distribute the remainder instead of leaving it to the last thread

### Generic form
Before:
```text
fn part(t) {
    let size = floor(n / parts)
    return [t * size, t == parts - 1 ? n : (t + 1) * size]    // the last gets all the rest
}
```
After:
```text
fn part(t) {
    let units = ceil(n / GRAIN), size = floor(units / parts), extra = units % parts
    let from = t * size + min(t, extra)      // the first parts get one unit more
    let to = from + size + (t < extra ? 1 : 0)
    return [min(n, from * GRAIN), min(n, to * GRAIN)]
}
```

## eigen-123 — Count matching lanes with a mask and a population count

### Generic form
Before:
```text
// x holds 16-bit floats as bits: how many are not zero?
let count = 0
for i in 0..n {
    if to_float(x[i]) != 0 { count += 1 }
}
```
After:
```text
// x holds 16-bit floats as bits: how many are not zero?
let count = 0
for i in 0..n step 8 {
    let mask = 0
    for k in i..min(i + 8, n) {              // one compare, one mask instruction
        let twice = (x[k] + x[k]) & 0xffff   // drops the sign, so -0 counts as zero
        mask |= (twice != 0) << (k - i)
    }
    count += popcount(mask)
}
```

## eigen-125 — Compare packed floats through their bit patterns

### Generic form
Before:
```text
// a and b hold 16-bit floats as bits
fn less(a, b) {
    return to_float(a) < to_float(b)         // widen both, compare, narrow the mask
}
```
After:
```text
// a and b hold 16-bit floats as bits; 0x7c00 is infinity
fn as_signed(a) {
    let size = a & 0x7fff
    return a >= 0x8000 ? -size : size        // -0 becomes 0
}
fn less(a, b) {
    let ordered = max(a & 0x7fff, b & 0x7fff) <= 0x7c00    // no NaN
    return ordered && as_signed(a) < as_signed(b)
}
```
