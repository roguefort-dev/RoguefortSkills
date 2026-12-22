# Before/after examples for soundtouch cards (10 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## soundtouch-NNN /{p=1;print;next} /^## /{p=0} p' soundtouch.md

## soundtouch-001 — Scan a search range coarsely, then refine around the two best hits

### Generic form
Before:
```text
best = -INFINITY
for i in 0..range:
    s = score(i)
    if s > best:
        best = s
        best_pos = i
```
After:
```text
# approximate: found the same position in ~95% of 2,000 smooth
# 600-position test signals, 0.99 of the best score on average
# range must be larger than STEP
first = second = STEP; s1 = s2 = -INFINITY
for i in STEP..range step STEP:
    s = score(i)
    if s > s1:
        s2 = s1; second = first
        s1 = s; first = i
    elif s > s2:
        s2 = s; second = i
best = s1; best_pos = first
for c in [first, second]:
    for i in max(0, c - STEP / 2)..min(range, c + STEP / 2 + 1):
        s = score(i)
        if s > best: best = s; best_pos = i
```

## soundtouch-004 — Keep fixed-size versions of the loop for the common small counts

### Generic form
Before:
```text
for j in 0..frames:
    for c in 0..channels:
        out[j * channels + c] = x[j * channels + c] * gain[j]
```
After:
```text
if channels == 1:
    for j in 0..frames: out[j] = x[j] * gain[j]
elif channels == 2:
    for j in 0..frames:
        out[2 * j] = x[2 * j] * gain[j]
        out[2 * j + 1] = x[2 * j + 1] * gain[j]
else:
    for j in 0..frames:
        for c in 0..channels:
            out[j * channels + c] = x[j * channels + c] * gain[j]
```

## soundtouch-005 — Search only the positions the hardware reads quickly

### Generic form
Before:
```text
for k in 0..range:
    s = score_with_unaligned_loads(k)
    if s > best: best = s; best_pos = k
```
After:
```text
# approximate: tries one position in LANES
first = (LANES - base_address % LANES) % LANES
for k in first..range step LANES:
    s = score_with_aligned_loads(k)
    if s > best: best = s; best_pos = k
```

## soundtouch-007 — Round a tunable length to a power of two so the divide becomes a shift

### Generic form
Before:
```text
for i in 0..len:
    out[i] = floor((a[i] * (len - i) + b[i] * i) / len)
```
After:
```text
bits = round(log(len) / log(2))       # once, at set-up
len2 = 1 << bits                      # differs unless len = 2^k
for i in 0..len2:
    out[i] = (a[i] * (len2 - i) + b[i] * i) >> bits
```

## soundtouch-008 — Apply exponential decay once per block

### Generic form
Before:
```text
d = pow(0.5, 1 / HALF_LIFE)
for t in 0..n:
    for k in 0..bins:
        hist[k] = hist[k] * d + contribution(t, k)
```
After:
```text
# differs by up to 0.5^(B / HALF_LIFE): < 0.5% for B = HALF_LIFE / 150
d = pow(0.5, B / HALF_LIFE)
for t0 in 0..n step B:
    for k in 0..bins:
        sum = 0
        for t in t0..min(t0 + B, n): sum += contribution(t, k)
        hist[k] = hist[k] * d + sum
```

## soundtouch-009 — Adapt one shared shift to the signal level to stay in narrow integers

### Generic form
Before:
```text
for each block:
    sum = 0                      # wide 64-bit accumulator
    for i in 0..n:
        sum += to_int64(a[i]) * b[i]
```
After:
```text
# n even; (sum << shift) is low by less than (n / 2) << shift
for each block:
    sum = 0                      # 32-bit accumulator
    for i in 0..n step 2:
        sum += (a[i] * b[i] + a[i + 1] * b[i + 1]) >> shift
    peak = max(peak, abs(sum))
    if peak > HIGH: shift += 1
    elif average(peak) < LOW and shift > 0: shift -= 1
    peak = 0
```

## soundtouch-012 — Accumulate in the same width as the data in vector loops

### Generic form
Before:
```text
sum = 0                              # 64-bit float
for i in 0..n:
    sum += to_float64(a[i]) * to_float64(b[i])
```
After:
```text
# rounds differently: within 5e-7 of sum(|a*b|) for n up to 4,096
sum = to_float32(0)                  # same width as a[] and b[]
for i in 0..n:
    sum = to_float32(sum + to_float32(a[i] * b[i]))
```

## soundtouch-018 — Recompute carried state when that makes iterations independent

### Generic form
Before:
```text
energy = window_energy(0)
for k in 1..lags:            # each step needs the one before
    energy = slide(energy, k)
    score[k] = dot(k) / sqrt(energy)
```
After:
```text
parallel for k in 1..lags:   # any order, any core
    energy = 0
    d = 0
    for i in 0..n:
        d += x[k + i] * ref[i]
        energy += x[k + i] * x[k + i]
    score[k] = d / sqrt(energy)
```

## soundtouch-021 — Weight the fixed side of a repeated correlation once

### Generic form
Before:
```text
for lag in 0..lags:
    sum = 0
    for i in 0..n:
        sum += w[i] * w[i] * ref[i] * x[i + lag]
    corr[lag] = sum
```
After:
```text
for i in 0..n:
    weighted[i] = w[i] * w[i] * ref[i]     # same for every lag
for lag in 0..lags:
    sum = 0
    for i in 0..n:
        sum += weighted[i] * x[i + lag]
    corr[lag] = sum
```

## soundtouch-023 — Use the integer build when floating point is emulated

### Generic form
Before:
```text
sample_type = float32            # on every target
```
After:
```text
if target_uses_software_float:
    sample_type = int16          # sums in int32
else:
    sample_type = float32
```
