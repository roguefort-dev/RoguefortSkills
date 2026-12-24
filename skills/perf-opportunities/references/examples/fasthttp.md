# Before/after examples for fasthttp cards (4 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## fasthttp-NNN /{p=1;print;next} /^## /{p=0} p' fasthttp.md

## fasthttp-025 — Hold small files in memory, with a limit

### Generic form
Before:
```text
function load(path) { return { file: open(path), bytes: null }; }
function body(e) {
  return readFrom(e.file);         // a system call for a few hundred bytes
}
```
After:
```text
function load(path) {
  let f = open(path);
  if (sizeOf(f) > SMALL || inMemory.count >= MAX_FILES) {
    return { file: f, bytes: null };
  }
  inMemory.add(path);              // the bound also limits the memory
  close(f);                        // no descriptor is held for small files
  return { file: null, bytes: readAll(path) };
}
function body(e) {                 // header and bytes can go in one write
  return e.bytes != null ? e.bytes : readFrom(e.file);
}
```

## fasthttp-047 — Carry "start of a part" from byte to byte with a shift

### Generic form
Before:
```text
function titleCase(b) {          // "x-REQUEST-id" -> "X-Request-Id"
  let start = true;
  for i in 0..len(b) {
    let c = b[i];
    if (start && c >= 0x61 && c <= 0x7a) { b[i] = c - 0x20; }
    if (!start && c >= 0x41 && c <= 0x5a) { b[i] = c + 0x20; }
    start = (c == 0x2d);
  }
}
```
After:
```text
function titleCase(b) {
  let after = 0x80;              // bit 7 of a lane: it starts a part
  let i = 0;
  while (i < len(b)) {
    let n = min(4, len(b) - i);
    let w = 0;
    if (n == 4) { w = loadBytes(b, i); }
    else { for k in 0..n { w = w | (b[i + k] << (8 * k)); } }   // the end, in a register
    let low = (w | 0x20202020) & 0x7f7f7f7f;
    let letter = (low + 0x1f1f1f1f) & ~(low + 0x05050505) & ~w & 0x80808080;
    let x = w ^ 0x2d2d2d2d;      // '-' becomes zero
    let dash = ~(((x & 0x7f7f7f7f) + 0x7f7f7f7f) | x) & 0x80808080;
    let wrong = letter & ~((w << 2) ^ ((dash << 8) | after));   // wrong case
    w = w ^ (wrong >>> 2);
    if (n == 4) { store32(b, i, w); }
    else { for k in 0..n { b[i + k] = (w >>> (8 * k)) & 0xff; } }
    after = dash >>> 24;         // the last lane decides about the next word
    i += 4;
  }
}
```

## fasthttp-055 — Keep the last bytes sent instead of a live compressor

### Generic form
Before:
```text
function send(conn, msg) {
  if (conn.coder == null) { conn.coder = newCoder(); }   // large tables
  return conn.coder.pack(msg);       // knows all earlier messages
}
```
After:
```text
function send(conn, msg) {
  let coder = take(coders);          // shared by all connections
  let out = coder.packWith(conn.tail, msg);   // tail as start dictionary
  give(coders, coder);
  conn.tail = lastBytes(concat(conn.tail, msg), KEEP);   // a few KB
  return out;                        // the receiver needs the same history
}
```

## fasthttp-068 — Estimate the final size from what is done so far

### Generic form
Before:
```text
function nextCapacity(used, capacity, done, total) {
  return max(BLOCK, capacity * 2);     // may end at twice the need or more
}
```
After:
```text
function nextCapacity(used, capacity, done, total) {
  // done of total input bytes gave used output bytes; total is 0 if unknown
  if (total == 0 || done == 0) { return max(BLOCK, capacity * 2); }
  let guess = ceil((used * total) / done);   // same ratio for the rest
  guess += guess >> 4;                 // a little room for a worse rest
  return max(guess, capacity + BLOCK); // always larger than before
}
```
