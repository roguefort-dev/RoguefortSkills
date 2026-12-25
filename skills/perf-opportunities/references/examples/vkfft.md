# Before/after examples for vkfft cards (15 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## vkfft-NNN /{p=1;print;next} /^## /{p=0} p' vkfft.md

## vkfft-001 — Split a transform that exceeds local memory into two or three local transforms with a twiddle step

### Generic form
Before:
```text
// n = n1 * n2 is a power of two and does not fit in shared memory
let src = x, dst = tmp;
for (let p = 1; p < n1 * n2; p *= 2) {  // log2(n) passes over the buffer
  parallel(n1 * n2 / 2, k => butterfly(src, dst, k, p, n1 * n2));
  barrier();
  [src, dst] = [dst, src];
}
parallel(n1 * n2, i => out.write(i, src.read(i)));
```
After:
```text
// W neighbours per workgroup: W * n1 and W * n2 values fit in shared memory
parallel(n2 / W, g => {                 // columns g * W .. g * W + W
  const s = range(n1 * W, i => x.read(Math.floor(i / W) * n2 + g * W + i % W));
  for (let c = 0; c < W; c++)
    fft(range(n1, r => s[r * W + c])).forEach((v, r) =>
      tmp.write(r * n2 + g * W + c, cmul(v, w(r * (g * W + c), n1 * n2))));
});
barrier();
parallel(n1 / W, g => {                 // rows g * W .. g * W + W
  const rows = range(W, r => fft(range(n2, c => tmp.read((g * W + r) * n2 + c))));
  for (let k = 0; k < n2; k++)
    for (let r = 0; r < W; r++) out.write(k * n1 + g * W + r, rows[r][k]);
});
```

## vkfft-004 — Pad to the cheapest suitable length, from a measured table, not to the next power of two

### Generic form
Before:
```text
// need = shortest legal length, at least 1
let m = 1;
while (m < need) m *= 2;
```
After:
```text
// tuned: Map from need to the best length measured on this device
let m = tuned.get(need) ?? need;
const onlySmallFactors = v => {
  for (const f of [2, 3, 5, 7]) while (v % f === 0) v /= f;
  return v === 1;
};
while (!onlySmallFactors(m)) m++;
```

## vkfft-010 — Choose between a lookup table and direct computation for each device class and number format

### Generic form
Before:
```text
// always computed, whatever the device
const factor = k => {
  const a = -2 * Math.PI * k / n;
  return [cos(a), sin(a)];
};
```
After:
```text
// useTable: per device and precision; table[k] was filled on the CPU
const factor = useTable
  ? (k => table[k])
  : (k => {
      const a = -2 * Math.PI * k / n;
      return [cos(a), sin(a)];
    });
```

## vkfft-012 — Replace row and column arithmetic by one linear index when rows are stored without gaps

### Generic form
Before:
```text
// block of n * rows elements starting at row y0, read by T invocations
parallel(T, id => {
  for (let c = id; c < n * rows; c += T) {
    const col = c % n, row = Math.floor(c / n);
    sh.write(c, buf.read((y0 + row) * stride + col));
  }
});
```
After:
```text
// valid only for stride === n; n * rows is a multiple of T
parallel(T, id => {
  const at = y0 * n + id;
  // printed by the generator, one line for each access of an invocation:
  sh.write(id, buf.read(at));
  sh.write(id + T, buf.read(at + T));             // T, 2 * T, ... are literals
  sh.write(id + 2 * T, buf.read(at + 2 * T));
  // ... up to n * rows - T
});
// without a generator: a loop with at += T and c += T
```

## vkfft-017 — Write complex arithmetic as operations on pairs when the device has packed instructions

### Generic form
Before:
```text
// (a0 + i*a1) * (b0 + i*b1) with scalar operations
const re = sub(mul(a[0], b[0]), mul(a[1], b[1]));
const im = add(mul(a[1], b[0]), mul(a[0], b[1]));
const c = [re, im];
```
After:
```text
// mul2 and add2 work on both halves of a pair in one instruction
const swapped = [-a[1], a[0]];
const c = add2(mul2(a, b[0]), mul2(swapped, b[1]));
```

## vkfft-020 — Interleave the rows of a batch in shared memory so that lanes working on different rows touch neighbouring addresses

### Generic form
Before:
```text
const slot = (row, i) => row * n + i;   // row after row
for (let i = 0; i < n; i++)
  parallel(rows, lane => sh.write(slot(lane, i), buf[lane * n + i]));
for (let i = 0; i < n; i++)
  parallel(rows, lane => acc[lane] += sh.read(slot(lane, i)));
```
After:
```text
const slot = (row, i) => i * rows + row;   // element i of all rows together
for (let i = 0; i < n; i++)
  parallel(rows, lane => sh.write(slot(lane, i), buf[lane * n + i]));
for (let i = 0; i < n; i++)
  parallel(rows, lane => acc[lane] += sh.read(slot(lane, i)));
```

## vkfft-021 — Store values in a narrow format and do the arithmetic in a wider one

### Generic form
Before:
```text
parallel(n, i => {
  const v = x32[i];                     // 4 bytes per value
  out32[i] = Math.fround(work(v));
});
```
After:
```text
// results differ by design: values are rounded to 11 significant bits
parallel(n, i => {
  const v = fromHalf(x16[i]);           // 2 bytes per value
  out16[i] = toHalf(work(v));
});
```

## vkfft-022 — Do several butterfly stages in registers between two trips through shared memory

### Generic form
Before:
```text
// n is a power of 4
for (let p = 1; p < n; p *= 2) {        // log2(n) exchanges
  parallel(n / 2, k => butterfly(a, b, k, p, n));
  barrier();
  [a, b] = [b, a];
}
```
After:
```text
// n is a power of 4; butterfly4 reads and writes 4 values per invocation
for (let p = 1; p < n; p *= 4) {        // half as many exchanges
  parallel(n / 4, k => butterfly4(a, b, k, p, n));
  barrier();
  [a, b] = [b, a];
}
```

## vkfft-023 — Skip shared memory for the first and last step when each invocation can address its own data

### Generic form
Before:
```text
parallel(2 * T, i => sh.write(i, buf.read(i)));
barrier();
parallel(T, id => {
  const a = sh.read(id), b = sh.read(id + T);
  out[id] = cadd(a, b);
  out[id + T] = csub(a, b);
});
```
After:
```text
parallel(T, id => {                     // the inputs of this stage, directly
  const a = buf.read(id), b = buf.read(id + T);
  out[id] = cadd(a, b);
  out[id + T] = csub(a, b);
});
```

## vkfft-025 — Compute byte offsets in 32 bits when the buffer is known to be smaller than 4 GiB

### Generic form
Before:
```text
// widened first: 64-bit multiplication and addition per access
const address = (base, index) =>
  BigInt.asUintN(64, base + BigInt(index) * BigInt(size));
```
After:
```text
// index * size < 2^32 for every access, checked when the plan is made
const address = (base, index) =>
  base + BigInt(Math.imul(index, size) >>> 0);
```

## vkfft-027 — Run all stages of a multi-stage transform in workgroup memory, with one load and one store

### Generic form
Before:
```text
// n is a power of two; parallel(m, f) runs m invocations
let src = buf, dst = tmp;
for (let p = 1; p < n; p *= 2) {        // one dispatch per stage
  parallel(n / 2, k => butterfly(src, dst, k, p, n));
  barrier();                            // the next dispatch reads dst
  [src, dst] = [dst, src];
}
```
After:
```text
// n is a power of two and 2*n values fit in shared memory
let a = shared(n), b = shared(n);
parallel(n, i => a.write(i, buf.read(i)));
barrier();
for (let p = 1; p < n; p *= 2) {        // all stages in one dispatch
  parallel(n / 2, k => butterfly(a, b, k, p, n));
  barrier();                            // workgroup barrier only
  [a, b] = [b, a];
}
parallel(n, i => buf.write(i, a.read(i)));
```

## vkfft-029 — Decide between fewer passes and full-line access with a threshold per device

### Generic form
Before:
```text
// always the fewest passes; n, sharedLen and line are powers of two
const maxLen = sharedLen;
const passes = [];
for (let left = n; left > 1; left /= passes[passes.length - 1])
  passes.push(Math.min(left, maxLen));
```
After:
```text
// narrowLimit is measured per device and precision
const maxLen = (n < narrowLimit) ? sharedLen : (sharedLen / line);
const passes = [];
for (let left = n; left > 1; left /= passes[passes.length - 1])
  passes.push(Math.min(left, maxLen));
```

## vkfft-030 — Merge the last forward pass, the filter multiplication and the first inverse pass into one dispatch

### Generic form
Before:
```text
parallel(rows, r => fft(range(n, i => a.read(r * n + i)))
  .forEach((v, i) => a.write(r * n + i, v)));
barrier();
parallel(rows * n, i => a.write(i, cmul(a.read(i), filter[i])));
barrier();
parallel(rows, r => ifft(range(n, i => a.read(r * n + i)))
  .forEach((v, i) => a.write(r * n + i, v)));
```
After:
```text
parallel(rows, r => {                   // one workgroup per row
  const s = fft(range(n, i => a.read(r * n + i)));
  const p = s.map((v, i) => cmul(v, filter[r * n + i]));
  ifft(p).forEach((v, i) => a.write(r * n + i, v));
});
```

## vkfft-031 — Hold the block in registers and use shared memory only as an exchange window

### Generic form
Before:
```text
// T invocations hold R complex values each; value i moves from slot from(i)
parallel(T, id => {
  for (let j = 0; j < R; j++) buf.write(id + T * j, regs[id][j]);
});
barrier();                              // exchange through device memory
parallel(T, id => {
  for (let j = 0; j < R; j++) next[id][j] = buf.read(from(id + T * j));
});
```
After:
```text
// shared memory has room for T * R numbers, half of the complex values
for (const part of ['re', 'im']) {
  parallel(T, id => {
    for (let j = 0; j < R; j++) sh.write(id + T * j, regs[id][j][part]);
  });
  barrier();
  parallel(T, id => {
    for (let j = 0; j < R; j++) next[id][j][part] = sh.read(from(id + T * j));
  });
  barrier();                            // before sh is overwritten
}
```

## vkfft-034 — Cover all items of a batch with one dispatch and derive the item number from the invocation index

### Generic form
Before:
```text
for (let b = 0; b < batches; b++) {
  pushConstants({ batch: b });
  dispatch(n, (id, consts) =>
    out[consts.batch * n + id] = work(consts.batch, id));
}
```
After:
```text
// n * batches must stay within the device's dispatch limit
dispatch(n * batches, id => {
  const b = Math.floor(id / n), i = id % n;
  out[b * n + i] = work(b, i);
});
```
