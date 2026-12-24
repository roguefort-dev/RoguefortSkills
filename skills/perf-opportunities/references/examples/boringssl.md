# Before/after examples for boringssl cards (36 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## boringssl-NNN /{p=1;print;next} /^## /{p=0} p' boringssl.md

## boringssl-001 — Double a few times, then square, to reach a large power of two modulo m

### Generic form
Before:
```text
// 2^k mod m by single steps, m > 1
let r = 1
for i in 0..k {
  r = r + r
  if r >= m { r -= m }
}
```
After:
```text
// 2^k mod m, m > 1, k == start << squarings
let r = 1
for i in 0..start {
  r = r + r
  if r >= m { r -= m }
}
for i in 0..squarings {
  r = mul_mod(r, r)        // 2^e becomes 2^(2e)
}
```

## boringssl-002 — Copy the first factor instead of multiplying the neutral element by it

### Generic form
Before:
```text
// a^e mod m, e public
let r = one                       // needs a conversion of its own
for i in 0..bits {
  r = mul(r, r)
  if ((e >> (bits - 1 - i)) & 1) == 1 { r = mul(r, a) }
}
```
After:
```text
// a^e mod m, e public
let r = none                      // none stands for the neutral element
for i in 0..bits {
  if r != none { r = mul(r, r) }
  if ((e >> (bits - 1 - i)) & 1) == 1 {
    if r == none { r = a } else { r = mul(r, a) }
  }
}
if r == none { r = one }          // only for e == 0
```

## boringssl-003 — Start a digit-by-digit algorithm after the steps that cannot change anything

### Generic form
Before:
```text
// numerator has n bits, divisor > 0
let r = 0
let q = 0
for i in 0..n {
  r = (r << 1) | ((numerator >> (n - 1 - i)) & 1)
  q = q << 1
  if r >= divisor { r -= divisor; q = q | 1 }
}
```
After:
```text
// numerator has n bits; divisor has at least min_bits bits, 1 <= min_bits <= n + 1
let known = min_bits - 1                  // these steps never subtract
let r = numerator >> (n - known)
let q = 0
for i in known..n {
  r = (r << 1) | ((numerator >> (n - 1 - i)) & 1)
  q = q << 1
  if r >= divisor { r -= divisor; q = q | 1 }
}
```

## boringssl-004 — Check a supplied result with the cheap inverse operation

### Generic form
Before:
```text
// is claimed == a^-1 mod p ?   p prime, 0 < a < p
let valid = claimed == inverse(a, p)       // solves the problem again
```
After:
```text
// is claimed == a^-1 mod p ?   p prime, 0 < a < p
let valid = claimed < p and ((claimed * a) % p) == 1 % p
```

## boringssl-005 — Fit the depth of a cheap filter to the cost of the test behind it

### Generic form
Before:
```text
fn is_candidate(n, bits) {
  for p in small_primes {                 // always the whole table
    if (n % p) == 0 { return n == p }
  }
  return expensive_test(n)
}
```
After:
```text
fn is_candidate(n, bits) {
  let depth = len(small_primes)
  if bits <= short_limit { depth = depth / 4 }     // both limits measured
  for p in small_primes[0..depth] {
    if (n % p) == 0 { return n == p }
  }
  return expensive_test(n)
}
```

## boringssl-007 — Compute a sum of several products in one pass with shared doublings

### Generic form
Before:
```text
let sum = zero
for t in 0..len(points) {
  let r = zero
  for i in 0..bits {
    r = dbl(r)                              // bits doublings for every term
    if ((factors[t] >> (bits - 1 - i)) & 1) == 1 { r = add(r, points[t]) }
  }
  sum = add(sum, r)
}
```
After:
```text
let sum = zero
for i in 0..bits {
  sum = dbl(sum)                            // bits doublings in total
  for t in 0..len(points) {
    if ((factors[t] >> (bits - 1 - i)) & 1) == 1 { sum = add(sum, points[t]) }
  }
}
```

## boringssl-008 — Recode a public factor so that most of its digits are zero

### Generic form
Before:
```text
// k public; one addition per set bit
let r = zero
for i in 0..bits {
  r = dbl(r)
  if ((k >> (bits - 1 - i)) & 1) == 1 { r = add(r, base) }
}
```
After:
```text
// k public; odd_table[d >> 1] == d * base for d = 1, 3, 5, 7
let digits = []
while k != 0 {
  let d = 0
  if (k & 1) == 1 { d = k & 15; if d > 8 { d -= 16 } }   // odd, -7..=7
  digits.push(d)
  k = (k - d) >> 1                         // the next three digits are zero
}
let r = zero
for i in 0..len(digits) {
  r = dbl(r)
  let d = digits[len(digits) - 1 - i]
  if d > 0 { r = add(r, odd_table[d >> 1]) }
  if d < 0 { r = add(r, neg(odd_table[(0 - d) >> 1])) }
}
```

## boringssl-009 — Invert a whole batch with one inversion and three products per item

### Generic form
Before:
```text
// all x[i] != 0
let inv = [0; len(x)]
for i in 0..len(x) {
  inv[i] = invert(x[i])
}
```
After:
```text
// all x[i] != 0; a single zero would spoil every result
let inv = [0; len(x)]
let acc = one
for i in 0..len(x) {
  inv[i] = acc                       // product of everything before i
  acc = mul(acc, x[i])
}
acc = invert(acc)
for k in 0..len(x) {
  let i = len(x) - 1 - k
  inv[i] = mul(inv[i], acc)
  acc = mul(acc, x[i])               // drop x[i] from the inverse
}
```

## boringssl-010 — Plan a short multiplication chain for an exponent that never changes

### Generic form
Before:
```text
// x^(2^32 - 1): 32 set bits
let r = one
for i in 0..32 {
  r = mul(sqr(r), x)                 // 32 products
}
```
After:
```text
// x^(2^32 - 1): run[n] stands for x^(2^n - 1)
let run_length = 1
let r = x
while run_length < 32 {
  let t = r
  for i in 0..run_length { t = sqr(t) }
  r = mul(t, r)                      // joins two equal runs: 5 products in total
  run_length = 2 * run_length
}
```

## boringssl-011 — Check many equations together through one random combination

### Generic form
Before:
```text
// is right[i] == expensive(left[i]) for all i ?   expensive is linear
let good = true
for i in 0..len(left) {
  if expensive(left[i]) != right[i] { good = false }
}
```
After:
```text
// weights are random in 0..p and unknown to whoever chose left and right
let l = 0
let r = 0
for i in 0..len(left) {
  let w = random_below(p)
  l = (l + (w * left[i])) % p
  r = (r + (w * right[i])) % p
}
let good = expensive(l) == r         // wrong with probability 1/p if some i fails
```

## boringssl-013 — Rotate by a hidden amount in one pass per bit of the amount

### Generic form
Before:
```text
// out[i] = x[(i + k) % n]; k is hidden, so all pairs are visited
for i in 0..n {
  out[i] = 0
  for j in 0..n {
    out[i] = out[i] | (x[j] & u8(0 - eq01(j, (i + k) % n)))
  }
}
```
After:
```text
// out[i] = x[(i + k) % n], 0 <= k < n
let d = [0; 2 * n]
for i in 0..n { d[i] = x[i] }
let step = 1
let bits = k
while step < n {
  for i in 0..step { d[n + i] = d[i] }         // repeat the beginning behind the end, so nothing wraps
  let take = u8(0 - (bits & 1))
  for i in 0..n {                              // fixed access pattern
    d[i] = d[i] ^ ((d[i] ^ d[i + step]) & take)
  }
  bits = bits >> 1
  step = 2 * step
}
for i in 0..n { out[i] = d[i] }
```

## boringssl-014 — Compute the smallest and largest possible length and pad only to those

### Generic form
Before:
```text
// masked handling of a fixed number of blocks at the end
let slow = 6                                  // generous for all inputs
let total = blocks_for(max_len)
let fast = 0
if total > slow { fast = total - slow }
let work = (fast * 1) + ((total - fast) * masked_cost)
```
After:
```text
// max_len is public; the hidden length is at most 256 shorter
let min_len = 0
if max_len > 256 { min_len = max_len - 256 }
let fast = min_len / 64                       // whole blocks that are always there
let total = blocks_for(max_len)
let work = (fast * 1) + ((total - fast) * masked_cost)
```

## boringssl-018 — Update the running digest as data arrives and keep the raw data only until then

### Generic form
Before:
```text
fn add(t, bytes) { for b in bytes { t.all.push(b) } }
fn digest(t) {
  let h = t.algorithm.start
  for b in t.all { h = t.algorithm.step(h, b) }      // from the beginning each time
  return h
}
```
After:
```text
fn add(t, bytes) {
  if t.h == none { for b in bytes { t.all.push(b) } }      // algorithm not yet known
  else { for b in bytes { t.h = t.algorithm.step(t.h, b) } }
}
fn choose(t, algorithm) {
  t.algorithm = algorithm
  t.h = algorithm.start
  for b in t.all { t.h = algorithm.step(t.h, b) }
  t.all = []                                   // not needed any more
}
fn digest(t) { return t.h }
```

## boringssl-035 — Precompute spaced combinations of a fixed operand to save most doublings

### Generic form
Before:
```text
// k * base, k has 5 * s bits; add and dbl are the expensive group steps
let r = zero
for i in 0..5 * s {
  r = dbl(r)
  if ((k >> ((5 * s) - 1 - i)) & 1) == 1 { r = add(r, base) }
}
```
After:
```text
// once per base: table[j] is the sum of base * 2^(b * s) over the set bits b of j
let table = [zero; 32]
let p = base
for b in 0..5 {
  for j in 0..(1 << b) { table[(1 << b) + j] = add(table[j], p) }
  for i in 0..s { p = dbl(p) }
}
// per factor
let r = zero
for i in 0..s {
  let j = 0
  for b in 0..5 { j = j | (((k >> ((b * s) + s - 1 - i)) & 1) << b) }
  r = add(dbl(r), table[j])          // for a secret k read all entries
}
```

## boringssl-036 — Use signed digits so that a table needs only half its entries

### Generic form
Before:
```text
// digits 0..=15, most significant first; table[d] == d * base, 16 entries
let r = zero
for i in 0..windows {
  for j in 0..4 { r = dbl(r) }
  r = add(r, table[(k >> (4 * (windows - 1 - i))) & 15])
}
```
After:
```text
// half_table[d] == d * base for d in 0..=8; k < 2^(4 * windows)
let digits = [0; windows + 1]
let carry = 0
for i in 0..windows {
  let d = ((k >> (4 * i)) & 15) + carry
  carry = (d + 7) >> 4                     // 1 if d > 8
  digits[i] = d - (16 * carry)             // -7..=8
}
digits[windows] = carry
let r = zero
for i in 0..windows + 1 {
  for j in 0..4 { r = dbl(r) }
  let d = digits[windows - i]
  if d < 0 { r = add(r, neg(half_table[0 - d])) } else { r = add(r, half_table[d]) }
}
```

## boringssl-037 — Normalize table entries once so that each lookup reads and uses fewer fields

### Generic form
Before:
```text
// entries are fractions num/den; returns x + table[j] as a fraction
fn add_entry(x, j) {
  let e = table[j]
  return { num: (x.num * e.den) + (e.num * x.den), den: x.den * e.den }
}
```
After:
```text
// once: values[i] == table[i].num / table[i].den, exact in the number system used
// returns x + values[j] as a fraction
fn add_entry(x, j) {
  return { num: x.num + (values[j] * x.den), den: x.den }
}
```

## boringssl-040 — Undo a subtraction by adding a masked constant instead of selecting a result

### Generic form
Before:
```text
// precondition: x < 2 * m and m < 2^31
fn reduce_once(x) {
  let sub = u32(x - m)
  let less = u32((x ^ ((x ^ m) | (sub ^ m))) >> 31)  // full 32-bit x < m
  let mask = u32(0 - less)
  return (x & mask) | (sub & u32(~mask))
}
```
After:
```text
// precondition: x < 2 * m and m < 2^31, so bit 31 of x - m means x < m
fn reduce_once(x) {
  let sub = u32(x - m)
  let mask = u32(0 - (sub >> 31))
  return u32(sub + (mask & m))
}
```

## boringssl-047 — Keep two carry chains so that two sums can be formed at once

### Generic form
Before:
```text
// r[0..=n] += a[0..n] * b, one carry that covers two additions per word
let carry = 0
for i in 0..n {
  let p = (a[i] * b) + r[i] + carry       // up to 128 bits, waits for carry
  r[i] = u64(p)
  carry = p >> 64
}
r[n] = u64(r[n] + carry)                  // no overflow assumed
```
After:
```text
// c1 carries the low halves, c2 the high halves; the chains do not mix
let c1 = 0
let c2 = 0
let high = 0
for i in 0..n {
  let p = a[i] * b
  let s = u64(p) + r[i] + c1              // chain 1
  c1 = s >> 64
  let t = u64(s) + high + c2              // chain 2
  c2 = t >> 64
  r[i] = u64(t)
  high = p >> 64
}
r[n] = u64(r[n] + high + c1 + c2)         // no overflow assumed
```

## boringssl-054 — Let values grow through the passes and normalize at the end

### Generic form
Before:
```text
// every value stays in 0..m
for p in 0..passes {
  for i in 0..half {
    let t = reduce(w[p] * x[i + half])
    let s = x[i] + t
    let d = x[i] + m - t
    if s >= m { s -= m }
    if d >= m { d -= m }
    x[i] = s
    x[i + half] = d
  }
}
```
After:
```text
// grows by less than 2m per pass; needs (2 * passes + 1) * m < 2^32
for p in 0..passes {
  for i in 0..half {
    let t = reduce_partly(w[p] * x[i + half])   // result in 0..2m
    let s = x[i] + t
    x[i + half] = x[i] + (2 * m) - t
    x[i] = s
  }
}
for i in 0..2 * half {
  x[i] = x[i] % m
}
```

## boringssl-059 — Store long numbers with spare bits per word and carry later

### Generic form
Before:
```text
// numbers with four full 64-bit words; adds every row to the total
for row in rows {
  let carry = 0
  for i in 0..4 {
    let t = total[i] + row[i] + carry      // needs the carry of the word before
    total[i] = u64(t)
    carry = t >> 64
  }
}
```
After:
```text
// numbers with five pieces of 51 bits in 64-bit words
// precondition: fewer than 2^13 rows between two carry passes, total < 2^255
for row in rows {
  for i in 0..5 { total[i] = u64(total[i] + row[i]) }   // independent lanes
}
let carry = 0
for i in 0..5 {
  let t = u64(total[i] + carry)
  total[i] = t & ((1 << 51) - 1)
  carry = t >> 51
}
```

## boringssl-062 — Run many steps on the low word and apply them to the long numbers at once

### Generic form
Before:
```text
// gcd of odd f and any g; every step walks over the long numbers
let d = 1
while g != 0 {
  if d > 0 and (g & 1) == 1 { let t = f; f = g; g = g - t; d = 0 - d }
  else if (g & 1) == 1 { g = g + f }
  g = g >> 1                                   // arithmetic shift, exact
  d += 1
}
```
After:
```text
let d = 1
while g != 0 {
  let a = f & low_mask; let b = g & low_mask   // low 30 bits decide 30 steps
  let u = 1; let v = 0; let q = 0; let r = 1
  for i in 0..30 {
    if d > 0 and (b & 1) == 1 {
      let t = a; a = b; b = b - t; d = 0 - d
      let nu = q; let nv = r; q = q - u; r = r - v; u = nu; v = nv
    } else if (b & 1) == 1 { b = b + a; q += u; r += v }
    b = b >> 1; u = 2 * u; v = 2 * v; d += 1
  }
  let next_f = ((u * f) + (v * g)) >> 30       // both divisions are exact
  g = ((q * f) + (r * g)) >> 30
  f = next_f
}
```

## boringssl-065 — Place optimization barriers only where the compiler really misbehaves

### Generic form
Before:
```text
// sums of bits: each value is -2..=2, wanted modulo m
for i in 0..n {
  let v = u16(plus[i] - minus[i] + m)
  let sub = u16(v - m)
  let mask = barrier(u16(0 - (sub >> 15)))     // stops vectorization
  out[i] = (v & mask) | (sub & u16(~mask))
}
```
After:
```text
// the sign bit itself is the condition; no barrier in the loop
for i in 0..n {
  let v = u16(plus[i] - minus[i])              // wraps if negative
  let mask = u16(0 - (v >> 15))
  out[i] = u16(v + (mask & m))
}
```

## boringssl-067 — Unroll the outer loop of a multi-pass transform so that every inner loop has a fixed length

### Generic form
Before:
```text
let half = n / 2
while half >= 1 {
  for start in 0..n step 2 * half {
    for i in start..start + half {             // length unknown to the compiler
      let a = x[i]; let b = x[i + half]
      x[i] = a + b; x[i + half] = a - b
    }
  }
  half = half / 2
}
```
After:
```text
// a macro, template or always-inlined function with a constant argument
fn pass(half) {
  for start in 0..8 step 2 * half {
    for i in start..start + half {
      let a = x[i]; let b = x[i + half]
      x[i] = a + b; x[i + half] = a - b
    }
  }
}
pass(4)                                        // n fixed at 8
pass(2)
pass(1)
```

## boringssl-070 — Reach the double-width instruction the language hides

### Generic form
Before:
```text
// (high, low) / d for 32-bit words, high < d; one bit at a time
let rem = high
let quo = 0
for i in 0..32 {
  rem = (rem << 1) | ((low >> (31 - i)) & 1)
  quo = quo << 1
  if rem >= d { rem -= d; quo = quo | 1 }
}
```
After:
```text
// precondition: high < d, otherwise the quotient does not fit and the CPU traps
let pair = div_wide(high, low, d)      // one instruction through an intrinsic
let quo = pair.quo
let rem = pair.rem
```

## boringssl-075 — Ask whether any value exceeds the limit instead of finding the maximum

### Generic form
Before:
```text
// x holds residues mod m; the size of v is min(v, m - v)
// precondition: 1 <= limit <= (m - 1) / 2 and m < 2^31
let largest = 0
for v in x {
  let size = v
  if m - v < size { size = m - v }
  if size > largest { largest = size }
}
let too_big = largest >= limit
```
After:
```text
// x holds residues mod m; the size of v is min(v, m - v)
// precondition: 1 <= limit <= (m - 1) / 2 and m < 2^31
let bad = 0
for v in x {
  let not_small = u32((limit - 1) - v)          // bit 31 set if v >= limit
  let not_large = u32(v - (m - limit + 1))      // bit 31 set if v <= m - limit
  bad = bad | (not_small & not_large)
}
let too_big = (bad >> 31) == 1
```

## boringssl-080 — Store a large table packed and unpack only the entry that was chosen

### Generic form
Before:
```text
// each entry: five pieces of 51 bits, one 64-bit word each
let out = [0; 5]
for i in 0..len(table) {
  let mask = u64(0 - eq01(i, secret))        // all ones for the wanted entry
  for j in 0..5 { out[j] = out[j] | (table[i][j] & mask) }
}
```
After:
```text
// each entry: the same 255-bit number in four full 64-bit words
let w = [0; 4]
for i in 0..len(packed) {
  let mask = u64(0 - eq01(i, secret))
  for j in 0..4 { w[j] = w[j] | (packed[i][j] & mask) }
}
let m = (1 << 51) - 1                         // unpack once, after the scan
let out = [
  w[0] & m, u64((w[0] >> 51) | (w[1] << 13)) & m, u64((w[1] >> 38) | (w[2] << 26)) & m,
  u64((w[2] >> 25) | (w[3] << 39)) & m, (w[3] >> 12) & m,
]
```

## boringssl-088 — Store a digest if the data is only compared later

### Generic form
Before:
```text
fn remember(session, cert) {
  session.cert = copy_of(cert)                 // a kilobyte or more per session
}
fn same_peer(session, cert) { return equal(session.cert, cert) }
```
After:
```text
// strong_digest must resist deliberate collisions
fn remember(session, cert) {
  session.cert_digest = strong_digest(cert)    // 32 bytes
}
fn same_peer(session, cert) {
  return equal(session.cert_digest, strong_digest(cert))
}
```

## boringssl-090 — Keep a small window of numbered messages in an array indexed by the number

### Generic form
Before:
```text
fn accept(q, seq, msg) {
  let i = 0                                    // sorted list, searched linearly
  while i < len(q.items) and q.items[i].seq < seq { i += 1 }
  if i < len(q.items) and q.items[i].seq == seq { return none }
  if seq >= q.next and seq < q.next + 7 { insert(q.items, i, { seq: seq, msg: msg }) }
}
fn take(q) {
  if len(q.items) == 0 or q.items[0].seq != q.next { return none }
  q.next += 1
  return q.items.shift().msg
}
```
After:
```text
// slots has 7 places; each accepted number has a place of its own
fn accept(q, seq, msg) {
  if seq < q.next or seq >= q.next + 7 { return none }
  if q.slots[seq % 7] == none { q.slots[seq % 7] = msg }
}
fn take(q) {
  let m = q.slots[q.next % 7]
  if m == none { return none }
  q.slots[q.next % 7] = none
  q.next += 1
  return m
}
```

## boringssl-112 — Run attackable checks only after the sender has proved the data genuine

### Generic form
Before:
```text
fn verify(chain) {
  if not names_allowed(chain) { return false }       // names * rules steps
  return signatures_valid(chain)
}
```
After:
```text
fn verify(chain) {
  if not signatures_valid(chain) { return false }    // fixed cost per element
  if name_count(chain) * rule_count(chain) > work_limit { return false }
  return names_allowed(chain)
}
```

## boringssl-118 — Accept a list of input pieces instead of forcing callers to join them

### Generic form
Before:
```text
fn process_all(pieces) {
  let joined = []
  for p in pieces { for b in p { joined.push(b) } }     // copies everything
  let h = 0
  for i in 0..len(joined) step 4 { h = block(h, joined[i..min(i + 4, len(joined))]) }
  return h
}
```
After:
```text
fn process_all(pieces) {
  let h = 0
  let carry = []                               // at most one block
  for p in pieces {
    let i = 0
    while len(carry) > 0 and len(carry) < 4 and i < len(p) { carry.push(p[i]); i += 1 }
    if len(carry) == 4 { h = block(h, carry); carry = [] }
    while i + 4 <= len(p) { h = block(h, p[i..i + 4]); i += 4 }     // no copy
    while i < len(p) { carry.push(p[i]); i += 1 }
  }
  if len(carry) > 0 { h = block(h, carry) }
  return h
}
```

## boringssl-120 — Collect fragments loosely until the message could be complete, then allocate

### Generic form
Before:
```text
fn add(m, offset, bytes) {
  if m.buf == none {
    m.buf = allocate(m.total)                  // after the very first fragment
    m.seen = allocate(m.total)
  }
  place(m, offset, bytes)
}
```
After:
```text
fn add(m, offset, bytes) {
  if m.buf == none {
    m.stored += len(bytes)
    m.parts.push({ offset: offset, bytes: bytes })
    if m.stored < m.total { return none }      // cannot be complete yet
    m.buf = allocate(m.total)
    m.seen = allocate(m.total)
    for p in m.parts { place(m, p.offset, p.bytes) }
    m.parts = []
  } else { place(m, offset, bytes) }
}
```

## boringssl-121 — Track acknowledged parts and send only the missing ones again

### Generic form
Before:
```text
fn on_timeout(flight) {
  for part in flight.parts { send(part) }      // everything again
}
```
After:
```text
fn on_ack(flight, packet) {
  // sent is a small ring; unknown packet numbers are ignored
  let p = flight.sent.find(packet)
  if p != none { flight.parts[p.part].acked = true }
}
fn on_timeout(flight) {
  for part in flight.parts {
    if not part.acked { send(part) }
  }
}
```

## boringssl-124 — Send the material for the most likely choice in advance, and only for that one

### Generic form
Before:
```text
fn options_to_send(options) {
  return options                               // work and bytes for all of them
}
```
After:
```text
// chance[o]: share of peers choosing o; send while the gain exceeds the cost
fn options_to_send(options) {
  let out = []
  for o in options {
    if (o.chance * MISS_COST) > (o.send_cost * 100) { out.push(o) }     // percent
  }
  return out
}
```

## boringssl-128 — Track recently seen sequence numbers as bits relative to the highest one

### Generic form
Before:
```text
fn accept(w, n) {
  if w.top >= 256 and n <= w.top - 256 { return false }
  if w.seen.has(n) { return false }            // set grows with every packet
  w.seen.add(n)
  if n > w.top { w.top = n }
  return true
}
```
After:
```text
// bit i of w.bits stands for number w.top - i; 256 bits
fn accept(w, n) {
  if n > w.top {
    let shift = n - w.top
    if shift >= 256 { w.bits = 0 } else { w.bits = (w.bits << shift) & MASK }
    w.top = n
  }
  let i = w.top - n
  if i >= 256 or ((w.bits >> i) & 1) == 1 { return false }
  w.bits = w.bits | (1 << i)
  return true
}
```

## boringssl-131 — Let the operating system leave a mark instead of asking on every call

### Generic form
Before:
```text
fn random_block(s) {
  let extra = system_random()                  // each time, in case of a fork
  s.key = mix(s.key, extra)
  return next_block(s)
}
```
After:
```text
// mark: a word in a page that is zeroed in a child process
fn random_block(s) {
  if mark.value == 0 {
    s.key = mix(s.key, system_random())        // first call after a fork
    mark.value = 1
  }
  return next_block(s)
}
```

## boringssl-134 — Run the same benchmark on many threads with a common start

### Generic form
Before:
```text
fn bench(work, threads) {
  let r = run_for(work, shared_out)            // one thread: contention invisible
  return r * threads                           // hoped-for scaling
}
```
After:
```text
fn bench(work, threads) {
  let counts = in_parallel(threads, worker)    // worker gets its own index
  fn worker(t) {
    let out = new_buffer()                     // no artificial sharing
    wait_at_barrier(threads)                   // all start together
    return run_for(work, out)
  }
  let sum = 0
  for c in counts { sum += c }
  return sum
}
```
