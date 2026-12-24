# Code under review
x86-64 servers with AVX2, no AVX-512, unless a snippet says otherwise.

## T1 (C++, 64-bit ids, table of about 30,000 entries, four of five look-ups are for ids that are not there)
```cpp
// grows when size * 8 > capacity * 7
bool has(uint64_t id) { size_t i = mix(id) & mask; while (slot[i] != EMPTY) { if (slot[i] == id) return true; i = (i + 1) & mask; } return false; }
```
## T2 (Rust; two 64-byte states, usually 1 to 3 bytes changed)
```rust
let mut n = 0; for i in 0..64 { out[n] = i as u8; n += (a[i] != b[i]) as usize; }
```
## T3 (C++, chess-like move list, 5 to 20 targets)
```cpp
while (targets) { int to = __builtin_ctzll(targets); *list++ = Move(from, to); targets &= targets - 1; }
```
## T4 (C++, filter over a column, 4 million rows, about half pass)
```cpp
for (uint32_t i = 0; i < n; ++i) if (flags[i]) out[k++] = i;
```
## T5 (C++, 80 million flags, count the ones, build for plain x86-64 with popcnt)
```cpp
for (size_t i = 0; i < words; ++i) total += _mm_popcnt_u64(w[i]);
```
## T6 (Java, 200,000 user groups, count distinct page ids per group, 16 cores mostly free)
```java
Map<Long, Set<Long>> seen = new HashMap<>(); for (Row r : rows) seen.computeIfAbsent(r.group, g -> new HashSet<>()).add(r.page);
```
## T7 (Rust, work queue on a map with 16,384 slots; entries are drained one by one)
```rust
loop { let i = (0..cap).map(|d| (hint + d) % cap).find(|&i| used[i]); match i { Some(i) => { hint = i; used[i] = false; run(i) } None => break } }
```
## T8 (C, open addressing set, steady insert and delete, about 200,000 live, memory is not tight)
```c
if ((live + dead + 1) * 3 > cap * 2) rebuild(next_pow2(2 * (live + 1)));
```
## T9 (C++, tree of 1 million nodes, balanced, 16 threads, every node needs some work)
```cpp
pool.submit([&]{ visit(root); }); // visit calls itself for each child
```
## T10 (C++, BVH with 4 children, scene of a few hundred thousand nodes, usually all or most boxes hit)
```cpp
while (mask) { int k = ctz(mask); mask &= mask - 1; hits[n++] = {dist[k], child[k]}; } std::sort(hits, hits + n);
for (int j = n - 1; j > 0; --j) push(hits[j].child);
```
## T11 (SQL engine, C++; CASE code WHEN 'constant' over an int column, 6 constants, all rows match one)
```cpp
for (auto& c : cases) for (size_t i = 0; i < n; ++i) if (!done[i] && x[i] == c.key) { r[i] = c.value; done[i] = 1; }
```
## T12 (Python service; dictionary of 12 country codes)
```python
name = COUNTRIES.get(code, "unknown")
```
## T13 (C++, video tool; for each of 1,024 inputs, about 90% zero, 32 outputs)
```cpp
for (int i = 0; i < 1024; ++i) { if (in[i] == 0) continue; for (int o = 0; o < 32; ++o) acc[o] += in[i] * w[i][o]; }
```
## T14 (C++, 8 threads read elements of a registry list, another thread changes it about every microsecond)
```cpp
std::shared_ptr<Item> get(size_t i) { std::shared_lock l(m); return items[i]; }
```
