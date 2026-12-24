# Before/after examples for bun cards (8 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## bun-NNN /{p=1;print;next} /^## /{p=0} p' bun.md

## bun-001 — Walk a tree once with a set of active pattern positions

### Generic form
Before:
```text
// pattern: list of names; "**" stands for any number of folders.
function walk(dir, pattern, at, found) {
  if (at === pattern.length) return;
  for (const kid of readDir(dir)) {
    const deep = pattern[at] === "**";
    if (deep && kid.kids) walk(kid, pattern, at, found);
    const next = deep ? at + 1 : at;
    if (pattern[next] !== kid.name) continue;
    if (next === pattern.length - 1) found.add(kid);
    else if (kid.kids) walk(kid, pattern, next + 1, found);
  }
}
```
After:
```text
// active: bit set of positions, 1 at the root; up to 31 pattern parts
function walk(dir, pattern, active, found) {
  for (const kid of readDir(dir)) {
    let inside = 0;
    for (let left = active; left !== 0; left &= left - 1) {
      const at = lowestBit(left); // place of the lowest set bit
      const deep = pattern[at] === "**";
      if (deep) inside |= 1 << at;
      const next = deep ? at + 1 : at;
      if (pattern[next] !== kid.name) continue;
      if (next === pattern.length - 1) found.add(kid);
      else inside |= 1 << (next + 1);
    }
    if (kid.kids && inside !== 0) walk(kid, pattern, inside, found);
  }
}
```

## bun-008 — Sort references to the entries, by a rank that was computed once

### Generic form
Before:
```text
function* walk(map) {
  const names = map.map((e) => NAMES[e.id].toLowerCase());
  names.sort(); // compares texts
  for (const name of names) yield [name, lookup(map, name)];
}
```
After:
```text
// RANK, LOWER: made once for the fixed set of names. The map must
// not change during the walk, or the list must be made again.
function* walk(map) {
  const entries = map.slice(); // references to the entries
  entries.sort((a, b) => RANK[a.id] - RANK[b.id]);
  for (const e of entries) yield [LOWER[e.id], e.value];
}
```

## bun-021 — Go on where the decoder stopped instead of starting over

### Generic form
Before:
```text
function decodeAll(text, guess) {
  let out = new Uint8Array(guess);
  let r = decode(text, 0, out, 0);
  while (r.full) {
    out = grow(out);
    r = decode(text, 0, out, 0); // everything again
  }
  return out.subarray(0, r.used);
}
```
After:
```text
// decode() stops at a whole unit and tells where, in both texts.
function decodeAll(text, guess) {
  let out = new Uint8Array(guess);
  let r = decode(text, 0, out, 0);
  while (r.full) {
    out = grow(out); // keeps the bytes written so far
    r = decode(text, r.at, out, r.used);
  }
  return out.subarray(0, r.used);
}
```

## bun-044 — Cut an unfinished character off the end of a chunk so that the fast decoder can run

### Generic form
Before:
```text
// s.rest: bytes of a character that has begun
function onChunk(s, chunk) { // the stream is valid UTF-8
  if (s.rest.length === 0 && isWhole(chunk)) return fastDecode(chunk);
  return slowDecode(s, chunk); // the whole chunk, byte by byte
}
```
After:
```text
function onChunk(s, chunk) { // the stream is valid UTF-8
  let text = "";
  if (s.rest.length > 0) { // finish the cut character first
    const size = lengthOf(s.rest[0]);
    const need = Math.min(size - s.rest.length, chunk.length);
    s.rest.push(...chunk.subarray(0, need));
    chunk = chunk.subarray(need);
    if (s.rest.length < size) return "";
    text = fastDecode(Uint8Array.from(s.rest));
    s.rest = [];
  }
  let cut = chunk.length;
  for (let back = 1; back <= Math.min(3, chunk.length); back++) {
    const c = chunk[chunk.length - back];
    if (c < 0x80) break; // ends with a plain character
    if (c >= 0xc0) { // the last lead byte
      if (lengthOf(c) > back) cut = chunk.length - back;
      break;
    }
  }
  s.rest = [...chunk.subarray(cut)];
  return text + fastDecode(chunk.subarray(0, cut));
}
```

## bun-053 — Move the state along and copy it only where a loop comes back

### Generic form
Before:
```text
function analyse(blocks, state) {
  const saved = []; // state at the entry of every block
  for (const block of blocks) {
    saved.push(copyOf(state));
    state = apply(block, state);
  }
  return { state, saved };
}
```
After:
```text
function analyse(blocks, state) {
  const saved = [];
  for (const block of blocks) {
    // Only the target of a jump back can be visited again.
    saved.push(block.loops ? copyOf(state) : null);
    state = apply(block, state);
  }
  return { state, saved };
}
```

## bun-077 — Read into a fixed buffer first and ask for the file size only if it was full

### Generic form
Before:
```text
function load(file) {
  const out = new Uint8Array(askSize(file));
  return readRest(file, out, 0);
}
```
After:
```text
const SMALL = 16384;
const small = new Uint8Array(SMALL); // one per thread, or on the stack
// A short read means "end" for regular files, not for pipes.
function load(file) {
  const n = readAt(file, small, 0, 0);
  if (n < SMALL) return small.slice(0, n); // whole file, size never asked
  const out = new Uint8Array(Math.max(askSize(file), n));
  out.set(small);
  return readRest(file, out, n);
}
```

## bun-093 — Reject poor matches with a bit-parallel common subsequence

### Generic form
Before:
```text
// distance(): a table of a.length * b.length cells
function near(name, candidates, limit) {
  return candidates.filter((c) => distance(name, c) <= limit);
}
```
After:
```text
function near(name, candidates, limit) { // name: up to 64 characters
  const places = new Map(); // character -> bit set of its places
  [...name].forEach((c, i) =>
    places.set(c, (places.get(c) ?? 0n) | (1n << BigInt(i))));
  return candidates.filter((candidate) => {
    // the lengths alone reject many
    if (Math.abs(name.length - candidate.length) > limit) return false;
    let free = 2n ** 64n - 1n;
    for (const c of candidate) {
      const hit = free & (places.get(c) ?? 0n);
      free = BigInt.asUintN(64, free + hit) | (free - hit);
    }
    const common = 64 - countOnes(free); // longest common subsequence
    return name.length + candidate.length - 2 * common <= limit;
  });
}
```

## bun-094 — Mark the usual case with a bit and store only the exceptions

### Generic form
Before:
```text
// deltas: up to 64 pairs [a, b], where b equals a most of the time
function pack(deltas) {
  const out = [];
  for (const [a, b] of deltas) {
    put(out, a); // 1 or more bytes
    put(out, b); // 1 or more bytes, mostly the same again
  }
  return out;
}
```
After:
```text
function pack(deltas) {
  let differs = 0n; // one bit for each pair
  const out = [];
  deltas.forEach(([a, b], i) => {
    put(out, a);
    if (b !== a) {
      differs |= 1n << BigInt(i);
      put(out, b); // only the exceptions
    }
  });
  return { differs, out };
}
```
