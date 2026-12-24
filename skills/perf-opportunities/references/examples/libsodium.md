# Before/after examples for libsodium cards (8 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## libsodium-NNN /{p=1;print;next} /^## /{p=0} p' libsodium.md

## libsodium-004 — Get the square root of a quotient from a single power

### Generic form
Before:
```text
// settle: checks v*x*x against u and -u, multiplies x by a root of -1 in the
// second case, returns the even root, or nil if there is none
fn root_of_quotient(u, v) {           // P = 5 (mod 8), v != 0
  let q = mul(u, power(v, P - 2))
  let x = power(q, (P + 3) / 8)
  return settle(x, u, v)
}
```
After:
```text
// settle: checks v*x*x against u and -u, multiplies x by a root of -1 in the
// second case, returns the even root, or nil if there is none
fn root_of_quotient(u, v) {           // P = 5 (mod 8), v != 0
  let x = mul(u, power(mul(u, v), (P - 5) / 8))
  return settle(x, u, v)
}
```

## libsodium-009 — Clear sensitive memory once, and only what is really secret

### Generic form
Before:
```text
fn verify(st, public_message, expected) {
  hash(st, public_message)
  let ok = same(st.h, expected)
  wipe(st.h); wipe(st.buf)
  wipe(st.table)                      // large
  wipe(st.h); wipe(st.buf)            // a second time in the closing function
  return ok
}
fn same(a, b) { return a.join() == b.join() }
```
After:
```text
fn verify(st, public_message, expected) {
  hash(st, public_message)            // everything here can be recomputed
  return same(st.h, expected)         // from public input: nothing to wipe
}
fn close_secret(st) {                 // for states that depend on a secret
  if st.done { return }
  wipe(st.h); wipe(st.buf); wipe(st.table)
  st.done = true
}
fn same(a, b) { return a.join() == b.join() }
```

## libsodium-014 — Use all of a block that has been computed

### Generic form
Before:
```text
fn open(k, c, t) {                    // 32 bytes of block 0 are the check key
  if not valid(make_block(k, 0).slice(0, 32), c, t) { return nil }
  let m = [], b = []
  for i in 0..c.length {
    let at = i + 32
    if i == 0 or (at & 63) == 0 { b = make_block(k, at >> 6) }    // block 0 again
    m.push(c[i] ^ b[at & 63])
  }
  return m
}
```
After:
```text
fn open(k, c, t) {                    // 32 bytes of block 0 are the check key
  let b = make_block(k, 0)
  if not valid(b.slice(0, 32), c, t) { return nil }
  let m = []
  for i in 0..c.length {
    let at = i + 32
    if (at & 63) == 0 { b = make_block(k, at >> 6) }
    m.push(c[i] ^ b[at & 63])
  }
  return m
}
```

## libsodium-018 — Share a precomputed table between digit positions by a few common doublings

### Generic form
Before:
```text
// FULL[i][j] = j * 16^i * B, 64 rows; d: 64 digits of base 16
fn times_base(d) {
  let r = 0
  for i in 0..64 { r = add(r, FULL[i][d[i]]) }
  return r
}
```
After:
```text
// EVEN[i][j] = j * 256^i * B, 32 rows
fn times_base(d) {
  let r = 0
  for i in 0..32 { r = add(r, EVEN[i][d[(2 * i) + 1]]) }
  for s in 0..4 { r = add(r, r) }     // all odd digits times 16
  for i in 0..32 { r = add(r, EVEN[i][d[2 * i]]) }
  return r
}
```

## libsodium-025 — Shift the loop so that a built-in operation is used instead of wasted

### Generic form
Before:
```text
// step(x, k) replaces x by f(x xor k) in one instruction
fn encrypt(x, k, n) {                 // k: n + 1 round keys
  x = xor(x, k[0])
  for i in 1..=n {
    x = step(x, 0)                    // the built-in xor is wasted
    x = xor(x, k[i])
  }
  return x
}
```
After:
```text
// step(x, k) replaces x by f(x xor k) in one instruction
fn encrypt(x, k, n) {                 // k: n + 1 round keys
  for i in 0..n { x = step(x, k[i]) }
  return xor(x, k[n])
}
```

## libsodium-034 — Reduce modulo a number just below a power of two by folding

### Generic form
Before:
```text
fn reduce(x) {                        // x < 2^510, P = 2^255 - 19
  let d = P << 255
  for i in 0..=255 {
    if x >= d { x -= d }
    d >>= 1
  }
  return x
}
```
After:
```text
fn reduce(x) {                        // x < 2^510, P = 2^255 - 19
  x = (x & MASK255) + (19 * (x >> 255))       // 2^255 is 19 modulo P
  x = (x & MASK255) + (19 * (x >> 255))       // now below 2^255 + 361
  if x >= P { x -= P }
  return x
}
```

## libsodium-037 — Do not normalise the entries of a table that is used only briefly

### Generic form
Before:
```text
fn multiples(p, n) {                  // p = [numerator, denominator], n >= 1
  let t = [p]
  for i in 1..n {
    let [a, b] = add_fraction(t[i - 1], p)
    t.push([mul(a, inverse(b)), 1])   // one division for each entry
  }
  return t
}
```
After:
```text
fn multiples(p, n) {                  // the denominators stay in the table
  let t = [p]
  for i in 1..n { t.push(add_fraction(t[i - 1], p)) }
  return t
}
```

## libsodium-065 — Transpose a bit matrix by exchanging groups of bits

### Generic form
Before:
```text
// bit (8*r + c) of x is row r, column c
fn transpose(x) {
  let y = 0
  for r in 0..8 {
    for c in 0..8 {
      y |= ((x >> ((8 * r) + c)) & 1) << ((8 * c) + r)
    }
  }
  return y
}
```
After:
```text
// bit (8*r + c) of x is row r, column c
fn swap(x, mask, n) {                 // exchanges the bits in mask with those n higher
  let t = (x ^ (x >> n)) & mask
  return x ^ t ^ (t << n)
}
fn transpose(x) {
  x = swap(x, 0x00aa00aa00aa00aa, 7)
  x = swap(x, 0x0000cccc0000cccc, 14)
  return swap(x, 0x00000000f0f0f0f0, 28)
}
```
