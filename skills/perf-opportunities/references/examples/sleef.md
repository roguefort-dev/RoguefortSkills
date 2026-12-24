# Before/after examples for sleef cards (16 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## sleef-NNN /{p=1;print;next} /^## /{p=0} p' sleef.md

## sleef-002 — Shift the argument so that one formula serves both functions

### Generic form
Before:
```text
// two polynomials for abs(r) <= pi/4; in a vector both are computed for all lanes
fn cosine(x) {
  let q = round(x / (PI / 2)), r = subtract_quarters(x, q)
  let a = sine_part(r), b = cosine_part(r)
  let y = select((q & 1) == 1, a, b)
  return select(((q + 1) & 2) != 0, -y, y)
}
```
After:
```text
// one polynomial for the sine with abs(r) <= pi/2
fn cosine(x) {
  let q = 2 * round(x / PI - 0.5) + 1                                // odd number of quarter turns
  let r = subtract_quarters(x, q)
  let y = sine_wide(r)
  return select((q & 2) == 0, -y, y)
}
```

## sleef-003 — Halve the range with an identity and hide its cost in a division that is needed anyway

### Generic form
Before:
```text
// abs(r) <= pi/4; odd = the angle was reduced by an odd number of quarter turns
fn tangent(r, odd) {
  let t = r * even_series(TAN_COEF, 16, r * r)
  return select(odd, -1 / t, t)                                      // in a vector the division runs for all lanes
}
```
After:
```text
// tan(2h) = 2u / (1 - u^2) with u = tan(h)
fn tangent(r, odd) {
  let h = r * 0.5
  let u = h * even_series(TAN_COEF, 9, h * h)                        // half the range, fewer terms
  let top = 2 * u, bottom = 1 - u * u
  return select(odd, -bottom, top) / select(odd, top, bottom)        // the only division
}
```

## sleef-005 — Derive a family of functions from one well-chosen kernel

### Generic form
Before:
```text
// abs(x) < 700
fn hyperbolic_sine(x) {
  let a = exp_pair(x), b = exp_pair(-x)                              // two calls; pairs, as small x cancel
  let d = add_pairs(a, pair(-b.high, -b.low))
  return (d.high + d.low) * 0.5
}
```
After:
```text
// abs(x) < 700; exp_minus_one(a) is exact to the last digits for small a as well
fn hyperbolic_sine(x) {
  let e = exp_minus_one(abs(x))
  return copy_sign((e + 2) / (e + 1) * (0.5 * e), x)
}
fn hyperbolic_tangent(x) {
  let e = exp_minus_one(2 * abs(x))
  return copy_sign(e / (e + 2), x)
}
```

## sleef-006 — Get a steep fall from repeated squaring, not from a second function

### Generic form
Before:
```text
// x >= 0; error function, wrong by at most 1.5e-7
fn error_function(x) {
  let t = 1 / (1 + 0.3275911 * x)
  let y = ((((1.061405429 * t - 1.453152027) * t + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t
  return 1 - y * exp(-x * x)                                         // a second function with its own reduction
}
```
After:
```text
// x >= 0; wrong by at most 3e-7
fn error_function(x) {
  let y = (((((0.0000430638 * x + 0.0002765672) * x + 0.0001520143) * x + 0.0092705272) * x
    + 0.0422820123) * x + 0.0705230784) * x + 1
  let y2 = y * y, y4 = y2 * y2, y8 = y4 * y4                         // the steep fall comes from the 16th power
  return 1 - 1 / (y8 * y8)
}
```

## sleef-008 — Look up only the digits of a long constant that can still matter

### Generic form
Before:
```text
// x >= 2^55 is a whole number; result: x * 2/pi modulo 4
fn quarter_turns(x) {
  let product = multiply_long(mantissa_of(x), ALL_BITS_OF_2_OVER_PI) // more than 1000 bits
  return last_two_bits_and_fraction(shift_long(product, exponent_of(x) - 52))
}
```
After:
```text
// x >= 2^55; WINDOW[e] = four numbers whose sum is (2/pi * 2^e) modulo 4, about 200 bits in all
fn quarter_turns(x) {
  let e = exponent_of(x) - 55, m = scale(x, -e), sum = pair(0, 0), quarters = 0
  for part in 0..4 {
    let p = multiply_exact(m, WINDOW[e][part])
    p.high = p.high - 4 * round(p.high / 4)                          // four quarters are a whole turn: drop them now
    sum = add_pairs(sum, p)
    let whole = round(sum.high)                                      // count whole quarters before the next part is added,
    quarters = quarters + whole                                      // or the digits of a tiny rest get lost
    sum.high = sum.high - whole
  }
  return [quarters & 3, sum]                                         // sum: the rest, from -1/2 to 1/2
}
```

## sleef-011 — Lift the rare inputs into the normal range, then use one direct method

### Generic form
Before:
```text
// x > 0, 32-bit number; below 2^-126 the exponent field is 0 and says nothing
fn exponent(x) {
  let shift = 0
  while x < MIN_NORMAL { x = x * 2; shift = shift + 1 }              // up to 23 rounds
  return ((bits_of(x) >> 23) & 255) - 127 - shift
}
```
After:
```text
// x > 0, 32-bit number
fn exponent(x) {
  let tiny = x < MIN_NORMAL
  let y = select(tiny, x * 18446744073709551616, x)                  // 2^64 lifts every tiny value far enough
  return ((bits_of(y) >> 23) & 255) - select(tiny, 127 + 64, 127)
}
```

## sleef-018 — Rearrange a formula so that a small input is never added to a large constant

### Generic form
Before:
```text
// x > -1; 1 + x alone would lose the low digits of a small x
fn log_one_plus(x) {
  let s = add_exactly(1, x), e = exponent_of(s.high * (1 / 0.75))
  let m = pair(scale(s.high, -e), scale(s.low, -e))
  let t = divide_pairs(add_pairs(m, pair(-1, 0)), add_pairs(m, pair(1, 0)))
  return e * LN2 + t.high * odd_log_series(t.high * t.high, 11)
}
```
After:
```text
// -1 < x < 1e307
fn log_one_plus(x) {
  let e = exponent_of((1 + x) * (1 / 0.75))                          // rounding is harmless here
  let p = scale(1, -e)
  let m = x * p + (p - 1)                                            // (1 + x) / 2^e - 1; x * p is exact
  let t = m / (2 + m)
  return e * LN2 + t * odd_log_series(t * t, 11)
}
```

## sleef-019 — Give common special parameters their own kernel

### Generic form
Before:
```text
// abs(x) < 1000
fn two_to_the(x) {
  let p = multiply_exact(x, LN2)                                     // must be exact, or a large x spoils the result
  let n = round(p.high * (1 / LN2))
  let r = ((p.high - n * LN2_HIGH) - n * LN2_LOW) + (p.low + x * LN2_REST)
  return scale(even_series(EXP_COEF, 14, r), n)
}
```
After:
```text
// EXP2_COEF[k] = EXP_COEF[k] * ln(2)^k
fn two_to_the(x) {
  let n = round(x)
  let r = x - n                                                      // exact
  return scale(even_series(EXP2_COEF, 13, r), n)
}
```

## sleef-021 — Search for good constants after they have been rounded to the real number format

### Generic form
Before:
```text
// ideal(n): the best n coefficients in exact arithmetic; worst_error uses the short number format
fn choose_coefficients(limit) {
  let n = 1, coef = round_each(ideal(1))
  while worst_error(coef) > limit {
    n = n + 1                                                        // costs time in every later call
    coef = round_each(ideal(n))
  }
  return coef
}
```
After:
```text
// runs once, when the library is made
// fit(fixed, n): the best n coefficients in exact arithmetic when the first ones are given
fn choose_coefficients(limit) {
  let n = 1, coef = fit_rounded(1)
  while worst_error(coef) > limit { n = n + 1; coef = fit_rounded(n) }
  return coef
}
fn fit_rounded(n) {
  let fixed = []
  while len(fixed) < n {
    let coef = fit(fixed, n)                                         // the rest makes up for the rounding so far
    push(fixed, round_short(coef[len(fixed)]))
  }
  return fixed
}
```

## sleef-022 — Use the short exact addition where the order of size is known

### Generic form
Before:
```text
// a pair (high, low) stands for high + low; this addition is right for any order of a and b
fn add_exactly(a, b) {
  let s = a + b, v = s - a
  return pair(s, (a - (s - v)) + (b - v))                            // six operations, one after the other
}
fn total(big, middle, small) {
  let s = add_exactly(big, middle), t = add_exactly(s.high, small)
  return pair(t.high, s.low + t.low)
}
```
After:
```text
// abs(big) >= abs(middle) and abs(big + middle) >= abs(small)
fn add_ordered(a, b) {
  let s = a + b
  return pair(s, (a - s) + b)                                        // three operations
}
fn total(big, middle, small) {
  let s = add_ordered(big, middle), t = add_ordered(s.high, small)
  return pair(t.high, s.low + t.low)
}
```

## sleef-023 — Spend additional precision only on the last steps

### Generic form
Before:
```text
// c[0] belongs to x^0; abs(x) <= 1/16, coefficients of similar size
fn poly(c, x) {
  let y = pair(c[len(c) - 1], 0), k = len(c) - 2
  while k >= 0 {
    y = add_to_pair(c[k], multiply_pair(y, x))                       // about ten operations per term
    k = k - 1
  }
  return y
}
```
After:
```text
// at least three coefficients
fn poly(c, x) {
  let y = c[len(c) - 1], k = len(c) - 2
  while k >= 2 { y = y * x + c[k]; k = k - 1 }                       // their rounding errors shrink by x^2
  let p = add_to_pair(c[1], multiply_exact(y, x))
  return add_to_pair(c[0], multiply_pair(p, x))
}
```

## sleef-024 — Iterate in cheap precision and take a single exact step at the end

### Generic form
Before:
```text
// d = pair, d.high > 0; result: square root as a pair
fn root(d) {
  let t = pair(rough_root(d.high), 0)
  for step in 0..5 {
    t = half(add_pairs(t, divide_pairs(d, t)))                       // every step in pairs
  }
  return t
}
```
After:
```text
fn root(d) {
  let t = sqrt(d.high)                                               // plain number, right to 53 bits
  let square = multiply_exact(t, t)
  let rest = ((d.high - square.high) - square.low) + d.low           // what is still missing
  return add_ordered(t, rest / (2 * t))                              // one step in pairs doubles the digits
}
```

## sleef-025 — Split the exponent and iterate toward the reciprocal to avoid divisions

### Generic form
Before:
```text
// x > 0
fn cube_root(x) {
  let y = scale(1, floor(exponent_of(x) / 3))
  for step in 0..7 {
    y = (2 * y + x / (y * y)) / 3                                    // divisions in every step
  }
  return y
}
```
After:
```text
let ROOT = [1, 1.2599210498948732, 1.5874010519681996]               // 2^(0/3), 2^(1/3), 2^(2/3)
fn cube_root(x) {                                                    // x > 0
  let e = exponent_of(x), third = floor(e / 3)
  let m = scale(x, -e)                                               // from 1 to 2
  let w = (((0.02908856 * m - 0.2242219) * m + 0.70206972) * m - 1.17921609) * m + 1.6722459
  for step in 0..2 {
    let w2 = w * w
    w = w - (m * w2 * w2 - w) * (1 / 3)                              // goes to 1 / cube root of m, without a division
  }
  return scale(m * w * w * ROOT[e - 3 * third], third)
}
```

## sleef-026 — Remove many bits of the quotient in each step of a long remainder

### Generic form
Before:
```text
// x >= 0, d > 0, both ordinary finite numbers
fn remainder(x, d) {
  let e = max(exponent_of(x) - exponent_of(d), 0)
  while e >= 0 {
    if x >= scale(d, e) { x = x - scale(d, e) }                      // one bit of the quotient per step
    e = e - 1
  }
  return x
}
```
After:
```text
fn remainder(x, d) {
  let r = pair(x, 0), inverse = previous_number(1 / d)               // one division for the whole loop
  while r.high > d or (r.high == d and r.low >= 0) {
    let q = max(truncate(previous_number(r.high) * inverse), 1)      // about 50 bits, never too large
    r = subtract_product(r, q, d)                                    // r - q * d as a pair, without error
  }
  return r.high + r.low
}
```

## sleef-027 — Keep the exponent as a separate whole number during a long calculation

### Generic form
Before:
```text
// product of positive numbers that may leave the number range on the way
fn product(v) {
  let sum = 0
  for i in 0..len(v) { sum = sum + log(v[i]) }                       // slow, and loses digits
  return exp(sum)
}
```
After:
```text
fn product(v) {
  let m = 1, e = 0
  for i in 0..len(v) {
    let k = exponent_of(v[i])
    m = m * scale(v[i], -k)                                          // factor from 1 to 2
    e = e + k                                                        // whole numbers do not overflow here
    if (i & 511) == 511 { let j = exponent_of(m); m = scale(m, -j); e = e + j }
  }
  return scale(m, e)
}
```

## sleef-036 — Use the operand order of an instruction so that one special case needs no test

### Generic form
Before:
```text
// the largest number of a list; a nan counts as a missing value
fn largest(list) {
  let best = -INFINITY
  for x in list {
    if is_nan(x) { continue }
    best = select(x > best, x, best)
  }
  return best
}
```
After:
```text
// x > best is false when x is nan, so best stays: the max instruction of the machine, with best as
// the operand that it returns in that case. best itself is never nan.
fn largest(list) {
  let best = -INFINITY
  for x in list { best = select(x > best, x, best) }
  return best
}
```
