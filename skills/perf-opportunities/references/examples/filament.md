# Before/after examples for filament cards (97 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## filament-NNN /{p=1;print;next} /^## /{p=0} p' filament.md

## filament-001 — Transform a bounding box by its centre and absolute matrix, not its corners

### Generic form
Before:
```text
lo = +INF;  hi = -INF
for corner in 8 corners of (center, half):
    q = matrix * corner + translation
    lo = min(lo, q);  hi = max(hi, q)
```
After:
```text
new_center = matrix * center + translation
for row in 0..3:
    new_half[row] = abs(matrix[row][0]) * half[0]
                  + abs(matrix[row][1]) * half[1]
                  + abs(matrix[row][2]) * half[2]
// lo = new_center - new_half, hi = new_center + new_half
```

## filament-002 — Partition by category when only the grouping matters

### Generic form
Before:
```text
sort(items, by = category)
// then search for the group boundaries
```
After:
```text
a = partition(items, 0, count, category == 0)
b = partition(items, a, count, category == 1)
c = partition(items, b, count, category == 2)
// groups: [0, a) [a, b) [b, c) and the rest from c
```

## filament-003 — Encode the whole ordering in one 64-bit integer, including float bits

### Generic form
Before:
```text
compare(a, b):
    if a.priority != b.priority: return a.priority < b.priority
    if a.distance != b.distance: return a.distance < b.distance
    return a.material < b.material
sort(draws, compare)
```
After:
```text
// distance >= 0, priority < 8, material < 2^28
key = priority << 60
    | float_bits_as_uint32(distance) << 28
    | material
sort(draws, by = key)
```

## filament-004 — Keep a bitset of members per cell instead of a list of cells per member

### Generic form
Before:
```text
for m in 0..members:
    cells_of[m] = []
    for c in cells touched by m: cells_of[m].append(c)
for c in 0..cells:
    for m in 0..members:
        if c in cells_of[m]: use(c, m)
```
After:
```text
// members <= bits in one mask word (e.g. 64); else use several words
mask[0..cells] = 0
for m in 0..members:
    for c in cells touched by m:
        mask[c] = mask[c] | (1 << m)
for c in 0..cells:
    bits = mask[c]
    while bits != 0:
        use(c, count_trailing_zeros(bits))
        bits = bits & (bits - 1)
```

## filament-005 — Reduce a shape test by one dimension per nested loop

### Generic form
Before:
```text
for y in 0..rows:
    for x in 0..columns:
        dx = gap(x, center.x);  dy = gap(y, center.y)
        if dx*dx + dy*dy < r2: mark(x, y)
// gap(i, c) = max(i - c, c - (i + 1), 0): distance to cell i
```
After:
```text
for y in 0..rows:
    dy = gap(y, center.y)
    left = r2 - dy*dy                 // squared radius in this row
    if left <= 0: continue
    first = 0;  last = columns
    while first < last and gap(first, center.x)^2 >= left: first += 1
    while last > first and gap(last - 1, center.x)^2 >= left: last -= 1
    for x in first..last: mark(x, y)
```

## filament-006 — Fold a mirror or flip into the next stage's lookup

### Generic form
Before:
```text
for x in 0..width: mirrored[x] = source[width - 1 - x]
for i in 0..outputs:
    out[i] = sum(weight(i, k) * mirrored[position(i, k)] for k in taps)
```
After:
```text
for i in 0..outputs:
    out[i] = sum(weight(i, k) * source[width - 1 - position(i, k)]
                 for k in taps)
```

## filament-007 — Add planes from the volume’s silhouette to reject more objects

### Generic form
Before:
```text
planes = lightBox(viewVolume)       // 6 planes
casters = [o for o in objects if inside(o, planes)]
```
After:
```text
// fewer casters, same visible shadows
// the volume is extruded towards the light, so its faces
// that point to the light no longer bound it
planes = facesAwayFromLight(viewVolume)
for e in edges(viewVolume):
  if one adjacent face points to the light
     and the other does not:
    planes.add(planeThrough(e, lightDirection))
casters = [o for o in objects if inside(o, planes)]
```

## filament-010 — Mark derived values dirty and recompute them once, top-down

### Generic form
Before:
```text
setLocal(n, m):
  local[n] = m
  updateSubtree(n)       // repeated per write
getWorld(n): return world[n]
```
After:
```text
setLocal(n, m):
  if local[n] == m: return
  local[n] = m; dirty[n] = true; anyDirty = true
getWorld(n):
  if anyDirty:
    for i in nodes, parents first:
      p = parent[i]
      if p exists and dirty[p]: dirty[i] = true
      // worldOf(none) is the identity
      if dirty[i]: world[i] = worldOf(p) * local[i]
    clear dirty; anyDirty = false
  return world[n]
```

## filament-011 — Keep a view of the packed data and decode only what is requested

### Generic form
Before:
```text
load(package):
  for e in package.entries:
    decoded[e.id] = decode(copy(e.bytes))
get(id): return decoded[id]
```
After:
```text
load(package):
  for e in package.entries:
    validate(e.bytes)
    slice[e.id] = view(e.bytes)      // no copy
get(id): return decode(slice[id])
```

## filament-012 — Put preparation inside the pass so that culling removes it too

### Generic form
Before:
```text
commands = sort(generate(scene))   // always runs
graph.addPass("structure",
  execute = () -> submit(commands))
graph.compileAndRun()
```
After:
```text
graph.addPass("structure",
  execute = () ->
    commands = sort(generate(scene))
    submit(commands))
graph.compileAndRun()   // unused pass costs nothing
```

## filament-013 — Restore a good memory order in small steps

### Generic form
Before:
```text
onChange(): sortBreadthFirst(nodes)   // full stall
```
After:
```text
onChange(): cursor = 0     // restart the breadth-first walk
onFrame():
  swaps = 0
  while swaps < MAX_SWAPS and order is not finished:
    want = next node in breadth-first order
    if nodes[cursor] != want:
      swap(cursor, positionOf(want)); swaps += 1
    cursor += 1
// same final order, reached over several frames
```

## filament-014 — Hash and compare a compact key with no hidden bytes

### Generic form
Before:
```text
key = full api description         // tags, pointers, padding
pipeline = cache.find(hash_bytes(key))
```
After:
```text
struct Key:                       // 16 bytes, no gaps
    blend: 16 bits; depth: 16 bits; cull: 8 bits; samples: 8 bits
    format: 16 bits; shader: 32 bits; layout: 32 bits
assert size_of(Key) == 16
key = zeroed Key;  fill(key)
pipeline = cache.find(hash_words(key))
```

## filament-015 — Cache driver objects and evict by age, with a size limit as backstop

### Generic form
Before:
```text
for pass in frame:
    texture = create(pass.desc)
    run(pass, texture)
    destroy(texture)
```
After:
```text
for pass in frame:
    texture = cache.take(pass.desc) or create(pass.desc)
    run(pass, texture)
    cache.put(pass.desc, texture, last_use = now)
end of frame:
    destroy at most one entry with now - last_use > MAX_AGE
    while cache.bytes > LIMIT: destroy least recently used entry
```

## filament-018 — Recycle large resources and trim the pool a little at a time

### Generic form
Before:
```text
acquire(size): return createResource(size)
release(r): destroyResource(r)
```
After:
```text
acquire(size):
  r = newest free item with size <= r.size <= 2 * size
  return take(r) if found else createResource(size)
release(r): r.age = 0; free.push(r)
onFrame():
  for r in free: r.age += 1
  if pool.bytes > SOFT_LIMIT: evict(oldest)
  evict every item older than HARD_AGE
```

## filament-020 — Store cached data relative to an origin so that moving the viewer does not invalidate it

### Generic form
Before:
```text
each frame:
  for o in objects:
    view[o] = o.world - camera
  process(view)
```
After:
```text
each frame:
  for o in changedObjects:
    cached[o] = o.world - origin
  offset = origin - camera
  process(cached, offset)   // cached[o] + offset
```

## filament-021 — Bake a chain of colour operations into one 3D table

### Generic form
Before:
```text
for each pixel:
    c = exposure(c); c = white_balance(c); c = curves(c)
    c = saturation(c); c = tone_map(c)
    out = to_display(c)
```
After:
```text
// when settings change
for each lattice point (r, g, b):
    table[r, g, b] = full_chain(decode_log(r, g, b))
for each pixel:
    out = read_trilinear(table, encode_log(c))
// approximation: values between lattice points are interpolated
```

## filament-022 — Precompute per-axis terms before filling a multi-dimensional table

### Generic form
Before:
```text
for b in 0..n: for g in 0..n: for r in 0..n:
  v = decode((r, g, b) / (n - 1)) * exposure
  v = matrix * v
  table[r, g, b] = grade(v)
```
After:
```text
for i in 0..n:
  x = decode(i / (n - 1)) * exposure
  R[i] = matrix.column0 * x
  G[i] = matrix.column1 * x
  B[i] = matrix.column2 * x
for b in 0..n: for g in 0..n:
  gb = G[g] + B[b]
  for r in 0..n:
    table[r, g, b] = grade(R[r] + gb)
```

## filament-023 — Write every candidate and cancel the unwanted ones through their sort key

### Generic form
Before:
```text
n = 0
for item in items:
    if should_draw(item):
        out[n] = make_command(item)
        n += 1
sort(out[0..n], by = key)
for c in out[0..n]: execute(c)
```
After:
```text
for i in 0..count:
    out[i] = make_command(items[i])
    if not should_draw(items[i]):          // conditional select
        out[i].key = MAX_KEY
out[count].key = MAX_KEY                   // end marker
sort(out[0..count + 1], by = key)
i = 0
while out[i].key != MAX_KEY:
    execute(out[i]);  i += 1
```

## filament-024 — Collapse a chain of per-item formulas into one multiply-add

### Generic form
Before:
```text
for each pixel:
    distance = 1 / (a * raw_depth + b)       // linearise
    blur = k * (1 - focus / distance)
```
After:
```text
// once per frame: 1 / distance is linear in raw_depth
scale = -k * focus * a
bias  = k * (1 - focus * b)
for each pixel:
    blur = scale * raw_depth + bias
```

## filament-025 — Skip matrix terms that are known to be zero or one

### Generic form
Before:
```text
clip = matrix * (x, y, z, 1)
screen = (clip.x / clip.w, clip.y / clip.w)
```
After:
```text
// symmetric perspective matrix: only m00, m11, m22, m32 and
// w = -z are non-zero, known by construction
screen = (m00 * x / -z, m11 * y / -z)
```

## filament-026 — Shorten a general formula to the inputs that can actually occur

### Generic form
Before:
```text
// grazing reflectance passed in although it is always 1
reflect = f0 + (f90 - f0) * pow5(1 - c)
// arc cosine valid on -1..1
y = abs(x);  r = (-0.1565827 * y + 1.570796) * sqrt(1 - y)
angle = x >= 0 ? r : PI - r
```
After:
```text
p = pow5(1 - c)
reflect = p + f0 * (1 - p)
// x is known to be in 0..1
angle = (-0.1565827 * x + 1.570796) * sqrt(1 - x)
```

## filament-027 — Combine scalar factors before multiplying them into a vector

### Generic form
Before:
```text
result = color * attenuation * visibility * exposure
// three components: 9 multiplies
```
After:
```text
result = color * (attenuation * visibility * exposure)
// three components: 5 multiplies
```

## filament-028 — Approximate powers and trigonometry with float bits and short polynomials

### Generic form
Before:
```text
for x in values:
    y = pow(x, 2.2)
for a in angles:                       // -PI..PI
    c = cos(a)
```
After:
```text
for x in values:                       // x >= 0
    bits = 0.2 * (float_bits(x) - ONE_BITS) + ONE_BITS
    y = x * x * float_from_bits(bits)  // x^2 * approx x^0.2
for a in angles:
    t = a / (2 * PI)
    t = t - 0.25 - floor(t + 0.25)
    t = t * (16 * abs(t) - 8)
    c = t + 0.225 * t * (abs(t) - 1)
// approximation: error about 0.001 for the cosine and up to
// about 6% for the power
```

## filament-029 — Replace general bilinear sampling by an average when positions are fixed

### Generic form
Before:
```text
for y in 0..h: for x in 0..w:
    // whole numbers are pixel centres here
    out[x, y] = bilinear(source, 2*x + 0.5, 2*y + 0.5)
```
After:
```text
for y in 0..h: for x in 0..w:
    a = source[2*x, 2*y]     + source[2*x + 1, 2*y]
    b = source[2*x, 2*y + 1] + source[2*x + 1, 2*y + 1]
    out[x, y] = (a + b) * 0.25
```

## filament-030 — Compare angles through squared dot products and identities, not inverse trigonometry

### Generic form
Before:
```text
// 0 < minAngle < 90 degrees
if length(v) == 0: skip
angle = asin(dot(v, n) / length(v))
if angle < minAngle: skip
```
After:
```text
// once: sin2 = sin(minAngle) ^ 2
vn = dot(v, n)
vv = dot(v, v)
if vn <= 0 or vn * vn < vv * sin2: skip
```

## filament-033 — Move rare paths out of line and stop unrolling loops that do not matter

### Generic form
Before:
```text
inline function allocate(size):
    p = pool_for(size).take()
    if p == NONE:
        log("pool exhausted", names, sizes, ...)
        p = heap_allocate(size)
    return p
```
After:
```text
inline function allocate(size):
    p = pool_for(size).take()
    if p == NONE: return allocate_slow(size)
    return p
never_inline function allocate_slow(size):
    log("pool exhausted", names, sizes, ...)
    return heap_allocate(size)
```

## filament-034 — Forward typed functions to one implementation per size

### Generic form
Before:
```text
function set<T>(name, value: T):      // one full copy per type
    slot = lookup(name)
    copy(slot, value, size_of(T))
    mark_dirty(slot)
```
After:
```text
inline function set<T>(name, value: T):
    set_bytes<size_of(T)>(name, address_of(value))
never_inline function set_bytes<SIZE>(name, source):
    slot = lookup(name)
    copy(slot, source, SIZE)
    mark_dirty(slot)
```

## filament-035 — Put a hot loop in a function whose parameters promise no overlap

### Generic form
Before:
```text
function update(self):
    for i in 0..self.count:
        self.out[i] = self.a[i] * self.scale
        // the store may modify self.scale, self.a or self.count
```
After:
```text
function update(self):
    scale_all(self.out, self.a, self.count, self.scale)
function scale_all(no_alias out, no_alias a, count, scale):
    for i in 0..count:
        out[i] = a[i] * scale
```

## filament-036 — Cull with columns of data, a sign mask and a count rounded up to the vector width

### Generic form
Before:
```text
for i in 0..count:
    visible[i] = true
    for p in planes:
        d = dot(p.n, center[i]) - dot(abs(p.n), half[i]) + p.w
        if d >= 0: visible[i] = false; break
```
After:
```text
// arrays have capacity rounded up to a multiple of 8
for i in 0..round_up(count, 8):
    mask = 1
    for p in planes:                       // fixed count, unrolled
        d = p.x * cx[i] - abs(p.x) * hx[i]
          + p.y * cy[i] - abs(p.y) * hy[i]
          + p.z * cz[i] - abs(p.z) * hz[i] + p.w
        mask = mask & sign_bit(d)
    visible[i] = mask
```

## filament-038 — Ship compact seed data and expand it into the fast form at startup

### Generic form
Before:
```text
embedded table: 256 entries of (cos, sin, radius) as 16-bit floats
upload(table)
```
After:
```text
embedded seed: 256 bytes
for i in 0..256:
    phi = seed[i] / 255
    angle = 2 * PI * phi * TURNS_PER_STEP
    table[i] = (cos(angle), sin(angle), phi * RADIUS_STEP)
upload(table)
```

## filament-039 — Reuse the record of the left or upper neighbour when the content is equal

### Generic form
Before:
```text
for c in 0..cells:
    entry[c] = (offset = records.size, count = size(set[c]))
    append members of set[c] to records
```
After:
```text
for c in 0..cells:
    if c > 0 and set[c] == set[c - 1]:
        entry[c] = entry[c - 1]
    else if c >= width and set[c] == set[c - width]:
        entry[c] = entry[c - width]
    else:
        entry[c] = (offset = records.size, count = size(set[c]))
        append members of set[c] to records
```

## filament-040 — Keep one list with a type field when the consumer treats all types alike

### Generic form
Before:
```text
entry[cell] = (offset, point_count, spot_count)
for i in 0..point_count:
    color += shade(point_light(records[offset + i]))
for i in 0..spot_count:
    color += shade(spot_light(records[offset + point_count + i]))
```
After:
```text
entry[cell] = (offset, count)
for i in 0..count:
    light = lights[records[offset + i]]
    a = distance_falloff(light)
    if light.type == SPOT: a = a * cone_falloff(light)
    color += shade(light, a)
```

## filament-041 — Map a ring buffer twice in a row so records never split at the end

### Generic form
Before:
```text
function reserve(size):
    if head + size > capacity:
        write skip marker at head
        head = 0                    // the rest of the buffer is wasted
    p = head;  head += size
    return buffer + p
```
After:
```text
// buffer[i] and buffer[i + capacity] are the same memory
// all reservations of one batch together: <= capacity
function reserve(size):
    p = head;  head += size
    return buffer + p
function end_of_batch():
    if head >= capacity: head -= capacity
```

## filament-042 — Store bones as rotation, translation and scale instead of matrices

### Generic form
Before:
```text
// 96 bytes per bone: two 3x4 matrices
position = bone.matrix * (vertex.position, 1)
normal   = bone.normal_matrix * vertex.normal
```
After:
```text
// 64 bytes per bone: q, t, s, inverse s
function rotate(q, v):
    return v + 2 * cross(q.xyz, cross(q.xyz, v) + q.w * v)
position = rotate(bone.q, vertex.position * bone.s) + bone.t
normal   = rotate(bone.q, vertex.normal * bone.inverse_s)
// same result for transforms without shear
```

## filament-043 — Copy uncached device memory in bulk before reading elements

### Generic form
Before:
```text
for i in 0..n:
  out[i] = convert(mappedDeviceMemory[i])
```
After:
```text
temp = allocate(n)
copyMemory(temp, mappedDeviceMemory, n)
for i in 0..n:
  out[i] = convert(temp[i])
```

## filament-044 — Build the payload inside the queue record

### Generic form
Before:
```text
queue.push({ run, pointerTo(heapCopy(data)) })
execute: r = queue.pop()
  r.run(load(r.pointer))        // extra miss
```
After:
```text
slot = queue.reserve(sizeof(record))   // not visible yet
construct(slot.payload, data)
slot.run = run
queue.publish(slot)                    // release: now visible
execute: slot = queue.next()           // published records only
  slot.run(slot.payload)               // same cache lines
  queue.release(slot)                  // space may be reused
```

## filament-048 — Use a container that cannot grow when the size is known at creation

### Generic form
Before:
```text
list = growable_array()
for i in 0..n:
    list.append(make(i))      // may reallocate and move
```
After:
```text
list = fixed_array(capacity = n)
for i in 0..n:
    list.append(make(i))      // asserts size < capacity
```

## filament-049 — Give each resource kind its own memory pool to avoid interaction checks

### Generic form
Before:
```text
buffer = shared_heap.allocate(size, kind = BUFFER)
image  = shared_heap.allocate(size, kind = IMAGE)
// each call checks granularity against neighbours
```
After:
```text
buffer_pool = create_pool(block_size = 128 MB, kind = BUFFER,
                          ignore_neighbour_granularity = true)
buffer = buffer_pool.allocate(size)
image  = image_pool.allocate(size)
```

## filament-050 — Share one maximal placeholder instead of allocating one per object

### Generic form
Before:
```text
for mesh in meshes:
    if mesh has no colors:
        mesh.colors = upload(filled_buffer(mesh.vertex_count, WHITE))
```
After:
```text
largest = max vertex_count over meshes without colors, or 0
if largest > 0:
    shared = upload(filled_buffer(largest, WHITE))
for mesh in meshes:
    if mesh has no colors:
        mesh.colors = shared          // read-only
```

## filament-051 — Pass an offset pointer when taking a slice, not the whole string

### Generic form
Before:
```text
for (start, length) in lines(text):
    whole = make_string(text)              // full copy, per line
    out.append(whole.substring(start, length))
```
After:
```text
for (start, length) in lines(text):
    out.append(make_string(text at start, length))
```

## filament-055 — Give parallel writers their output slots with a prefix sum

### Generic form
Before:
```text
parallel for i in 0..count:
    for part in objects[i].parts:
        k = atomic_add(cursor, 1)
        out[k] = build(part)
```
After:
```text
offset[0] = 0
for i in 0..count:
    offset[i + 1] = offset[i] + objects[i].parts.count
out = allocate(offset[count])
parallel for i in 0..count:
    k = offset[i]
    for part in objects[i].parts:
        out[k] = build(part);  k += 1
// same set of outputs, now in input order
```

## filament-058 — Spawn only one half when splitting a range and keep working on the other

### Generic form
Before:
```text
function run(start, count):
    if count <= GRAIN: process(start, count); return
    half = floor(count / 2)
    spawn run(start, half)
    spawn run(start + half, count - half)
```
After:
```text
function run(start, count):
    while count > GRAIN:
        half = floor(count / 2)
        spawn run(start, half)
        start += half
        count -= half
    process(start, count)
```

## filament-060 — Run other queued jobs while waiting for a job to finish

### Generic form
Before:
```text
run(root_job)
lock(mutex)
while not root_job.done:
    condition.wait(mutex)
unlock(mutex)
```
After:
```text
run(root_job)
while not root_job.done:
    job = pop_own_queue() or steal_from_others()
    if job: execute(job); continue
    lock(mutex)
    while not root_job.done and no jobs are queued:
        condition.wait(mutex)
    unlock(mutex)
// push and completion change their state under the same mutex
// and then notify, so no wake-up is lost
```

## filament-063 — Run an urgently needed job on the waiting thread and cancel obsolete ones

### Generic form
Before:
```text
need(job):
  waitUntilDone(job)     // behind the whole queue
```
After:
```text
need(job):
  if queue.remove(job):  // atomic: exactly one owner
    run(job)
  else:
    waitUntilDone(job)

destroy(owner): owner.cancelled = true
worker: if not job.owner.cancelled: run(job)
```

## filament-067 — Delay reuse of ids until every reader has passed the epoch

### Generic form
Before:
```text
destroy(id):
  freeList.push(id)      // may be reused at once
access(id): lock; check generation; read; unlock
```
After:
```text
destroy(id): retired.push((id, globalEpoch))
readerPass(r):
  r.epoch = globalEpoch  // done with older ids
reclaim():
  safe = minimum of all r.epoch
  while retired not empty and
        retired.front.epoch < safe:
    freeList.push(retired.popFront().id)
  globalEpoch += 1
```

## filament-068 — Control quality from measured time with a median, headroom and a low-pass

### Generic form
Before:
```text
scale = scale * target_time / last_frame_time
render(at = scale)
```
After:
```text
history.push(last_frame_time);  drop oldest beyond N
if history.size < 3: scale = 1;  smooth = 1
else:
    typical = median(history)
    wanted = scale * target_time * (1 - HEADROOM) / typical
    smooth += (1 - exp(-RATE)) * (wanted - smooth)
    scale = clamp(smooth, MIN, MAX)
render(at = scale)
// behaves differently by design: spikes no longer change the scale
```

## filament-070 — Size the worker pool after subtracting the threads that are always busy

### Generic form
Before:
```text
workers = hardware_threads()
```
After:
```text
// main thread and driver thread are always active
workers = max(1, hardware_threads() - 2)
pin(driver_thread, fastest_core)
```

## filament-072 — Provide enough in-flight slots that the producer never waits for the oldest

### Generic form
Before:
```text
slots = 3
slot = next % slots
wait_until_done(slot)           // stalls if submitted recently
record_and_submit(slot);  next += 1
```
After:
```text
slots = 10                      // submissions per frame x frames in flight
poll finished slots without blocking
if no slot is free:
    log("stalled")              // makes a wrong size visible
    wait_until_any_done()
record_and_submit(any free slot)
```

## filament-073 — Spend a fixed time budget per frame on background jobs

### Generic form
Before:
```text
onFrame():
  while queue not empty:
    run(queue.pop())       // one long hitch
```
After:
```text
onFrame():
  start = now()
  while queue not empty:
    run(queue.pop())       // at least one
    if now() - start >= BUDGET: break
```

## filament-075 — Average a 2x2 pixel block with screen-space derivatives before writing it

### Generic form
Before:
```text
// pass 1
raw[x, y] = noisy_effect(x, y)
// pass 2: four reads per pixel for the 2x2 average
bx = x - x % 2;  by = y - y % 2
out[x, y] = (raw[bx, by] + raw[bx+1, by]
           + raw[bx, by+1] + raw[bx+1, by+1]) / 4
```
After:
```text
// single pass; right-minus-left / bottom-minus-top in the block.
// must be the fine variants: coarse ones reuse one row or column
v = noisy_effect(x, y)
v += ddx_fine(v) * (0.5 - (x % 2))
v += ddy_fine(v) * (0.5 - (y % 2))
out[x, y] = v
```

## filament-077 — Let the fixed-function depth test skip pixels a full-screen pass does not need

### Generic form
Before:
```text
draw full_screen_triangle:
    for each pixel:
        d = read(depth_texture, pixel)
        if d == FAR: output NEUTRAL; stop
        output expensive_effect(pixel, d)
```
After:
```text
clear target to NEUTRAL
set depth_test = pass only where triangle_depth differs from stored depth
draw full_screen_triangle at depth FAR:
    for each surviving pixel:
        output expensive_effect(pixel, read(depth_texture, pixel))
```

## filament-078 — Compute smooth effects at reduced resolution and rebuild edges when upsampling

### Generic form
Before:
```text
for each full pixel p:
    out[p] = expensive_effect(p)
```
After:
```text
for each half-resolution pixel q:
    small[q] = expensive_effect(q)
for each full pixel p:
    sum = 0; total = 0
    for q in four_nearest_half_pixels(p):
        edge = edge_weight(depth[p] - small_depth[q])
        w = bilinear_weight(p, q) * max(edge, EPSILON)
        sum += small[q] * w;  total += w
    out[p] = sum / total     // plain bilinear if no depth matches
// approximation: detail finer than a half-resolution pixel is lost
```

## filament-079 — Fetch two kernel taps with one bilinear read placed between the texels

### Generic form
Before:
```text
sum = weight[0] * read(center)
for i in 1..=radius:
    sum += weight[i] * (read(center + i) + read(center - i))
```
After:
```text
// setup, for each pair (i, i+1), i = 1, 3, 5 ... ; radius is even
w[k] = weight[i] + weight[i+1]
o[k] = i + weight[i+1] / w[k]
// kernel
sum = weight[0] * read_linear(center)
for k in 0..radius / 2:
    sum += w[k] * (read_linear(center + o[k]) + read_linear(center - o[k]))
```

## filament-080 — Use one small fixed kernel per pyramid level and map strength to level

### Generic form
Before:
```text
for level in 1..levels:
    sigma = strength_for(level)
    taps = ceil(6 * sigma)          // grows with the level
    pyramid[level] = blur(pyramid[level-1], taps)
```
After:
```text
for level in 1..levels:
    pyramid[level] = halve(blur(pyramid[level-1], FIXED_TAPS))
// lookup: strength doubles with each level
level = clamp(log2(strength / BASE_STRENGTH), 0, levels - 1)
color = read_trilinear(pyramid, p, level)
// approximation: the result follows the pyramid, not an exact kernel
```

## filament-081 — Fold position-dependent cubic and shadow filters into few bilinear fetches

### Generic form
Before:
```text
// one axis; f = fractional position, w0..w3 = cubic weights of f
sum = w0 * read(i - 1)
    + w1 * read(i)
    + w2 * read(i + 1)
    + w3 * read(i + 2)
```
After:
```text
w12 = w1 + w2
sum = w0  * read_linear(i - 1)
    + w12 * read_linear(i + w2 / w12)
    + w3  * read_linear(i + 2)
// two axes: 3 x 3 fetches; dropping the 4 corners leaves 5
// (approximate) and needs a division by the remaining weight
```

## filament-082 — Downsample by picking one texel per block in a rotating pattern

### Generic form
Before:
```text
small[x, y] = (big[2x, 2y] + big[2x+1, 2y]
             + big[2x, 2y+1] + big[2x+1, 2y+1]) / 4
```
After:
```text
small[x, y] = big[2x + (x % 2), 2y + (y % 2)]
// approximation: picks one of the four source values
```

## filament-084 — Pre-scale a transform so its results need no early normalisation

### Generic form
Before:
```text
for each vertex:
    n = normalize(normal_matrix * normal)
for each pixel:
    n = normalize(interpolate(n))
```
After:
```text
// once per object
longest = max(length(column0), length(column1), length(column2))
safe_matrix = normal_matrix / longest
for each vertex:
    n = safe_matrix * normal          // bounded, not unit length
for each pixel:
    n = normalize(interpolate(n))
// same result for uniform scale; approximation for non-uniform
// scale, where longer normals weigh more in the interpolation
```

## filament-086 — Compute the factor that can zero the result first, and skip the rest

### Generic form
Before:
```text
for each light:
    visibility = sample_shadow(position)      // many reads
    color += shade(material, light) * visibility
           * max(dot(normal, light.dir), 0)
```
After:
```text
for each light:
    facing = max(dot(normal, light.dir), 0)
    if facing > 0:
        visibility = sample_shadow(position)
        color += shade(material, light) * visibility * facing
```

## filament-087 — Choose loop length per tile rather than per pixel

### Generic form
Before:
```text
for each pixel:
    total = 0
    for ring in 0..MAX_RINGS:
        total += gather(pixel, ring, MAX_RINGS)
    out[pixel] = total
```
After:
```text
for each tile:
    need[tile] = max(blur_radius over tile and its neighbours)
for each pixel:
    r = need[tile_of(pixel)]
    if r < ONE_PIXEL: out[pixel] = source[pixel]; continue
    rings = min(MAX_RINGS, ceil(r + 0.5))
    out[pixel] = sum(gather(pixel, ring, rings) for ring in 0..rings)
// approximation: small blurs use fewer samples by design
```

## filament-088 — Peel the first loop iteration when it has nothing to merge with

### Generic form
Before:
```text
accumulated = empty
for step in 0..steps:
    current = gather(step)
    accumulated = merge(accumulated, current, is_first = step == 0)
```
After:
```text
// steps >= 1; merging into empty would return current unchanged
accumulated = gather(0)
for step in 1..steps:
    accumulated = merge(accumulated, gather(step))
```

## filament-089 — Send a compact frame and derive the redundant vectors where they are used

### Generic form
Before:
```text
// per vertex: 9 stored numbers and 9 interpolated numbers
out.normal    = normal
out.tangent   = tangent
out.bitangent = bitangent
```
After:
```text
// per vertex: 3 + 4 interpolated numbers
out.normal  = normal
out.tangent = (tangent, handedness)       // handedness is +1 or -1
// per pixel
bitangent = cross(in.normal, in.tangent.xyz) * in.tangent.w
```

## filament-090 — Compute linear coordinates in the vertex stage and offsets in the sampler

### Generic form
Before:
```text
for each pixel:
    texel = uv * resolution
    a = read(image, uv + (1, 0) / resolution)
```
After:
```text
for each vertex:
    out.uv = uv
    out.texel = uv * resolution
for each pixel:                       // in.texel is already scaled
    a = read_offset(image, in.uv, offset = (1, 0))
```

## filament-091 — Compute in 16-bit floats and promote only coordinates and accumulators

### Generic form
Before:
```text
// linearize(d) = 1 / (K * d + C)
high z0 = linearize(depth_a)
high z1 = linearize(depth_b)
high diff = z0 - z1
high c = read(image, uv)
high sum = sum + weight * c
```
After:
```text
// linearize(d) = 1 / (K * d + C)
high z0 = linearize(depth_a)
high z1 = linearize(depth_b)
// the difference of two reciprocals, formed directly, is small
half diff = half((depth_b - depth_a) * K * z0 * z1)
half c = read(image, uv)           // uv stays high precision
high sum = sum + weight * c        // accumulator stays high
```

## filament-092 — Rewrite 1 − cos² as a squared cross product so half precision suffices

### Generic form
Before:
```text
// needs 32-bit floats near cosine = 1
c = dot(n, h)
oneMinusC2 = 1 - c * c
```
After:
```text
// n and h are unit length; safe in 16-bit floats
v = cross(n, h)
oneMinusC2 = dot(v, v)
```

## filament-093 — Replace a two-square-root expression with an interpolation between its exact endpoints

### Generic form
Before:
```text
// smith-correlated visibility
a2 = r * r
gv = nl * sqrt(nv * nv * (1 - a2) + a2)
gl = nv * sqrt(nl * nl * (1 - a2) + a2)
visibility = 0.5 / (gv + gl)
```
After:
```text
// approximation: exact at r = 0 and r = 1
smooth = 2 * nl * nv
rough = nl + nv
visibility = 0.5 / (smooth + (rough - smooth) * r)
```

## filament-094 — Fit a low-degree polynomial that keeps the exact roots and endpoints

### Generic form
Before:
```text
// lanczos-2, x = distance
if x == 0: return 1
if x >= 2: return 0
return sinc(x) * sinc(x / 2)
```
After:
```text
// approximation; x2 = squared distance
if x2 >= 4: return 0
a = x2 - 4
// factors force the roots at x = 1 and x = 2
return -(a * a) * (x2 - 1) * (T * x2 + 1) / 16
// T = -0.354377
```

## filament-096 — Split an early-exit shader into two passes when the compiler flattens the branch

### Generic form
Before:
```text
for each pixel:
  if isFlat(pixel):
    output = cheap(pixel)
  else:
    output = expensive(pixel)
  // both sides may execute on some compilers
```
After:
```text
pass 1, for each pixel:
  if isFlat(pixel):
    output = cheap(pixel); depth = NEAR
  else: discard            // depth stays FAR
pass 2, draw at MIDDLE, keep if closer:
  // flat pixels are rejected before shading
  output = expensive(pixel)
```

## filament-097 — Test local contrast first and run the heavy filter only on edges

### Generic form
Before:
```text
for each pixel:
  taps = fetch(12 neighbours)
  output = edgeFilter(taps)
```
After:
```text
// approximation: flat areas get the plain sample
for each pixel:
  cross = fetch(5 neighbours)
  g = gradient(luma(cross))
  if dot(g, g) < THRESHOLD:
    output = cross.centre
  else:
    output = edgeFilter(cross, fetch(remaining))
```

## filament-098 — Read a 2x2 block of one channel with a single gather

### Generic form
Before:
```text
a = texel(x,     y + 1).channel
b = texel(x + 1, y + 1).channel
c = texel(x + 1, y    ).channel
d = texel(x,     y    ).channel
```
After:
```text
// position is the shared corner of the four texels
(a, b, c, d) = gather(corner(x, y), channel)
```

## filament-099 — Pack the guide signal next to the filtered value so later passes read one texture

### Generic form
Before:
```text
for each tap p:
  v = fetch(valueTexture, p)
  d = fetch(depthTexture, p)
  w = kernel[p] * edgeWeight(d, centreDepth)
  sum += v * w; total += w
```
After:
```text
// depth is quantized to 16 bits in two channels
for each tap p:
  s = fetch(packedTexture, p)
  d = unpack16(s.g, s.b)
  w = kernel[p] * edgeWeight(d, centreDepth)
  sum += s.r * w; total += w
```

## filament-100 — Compute the difference directly instead of converting two values and subtracting

### Generic form
Before:
```text
// depth d in (0, 1], linear z = near / d
z0 = near / d0
for each tap d:
  z = near / d
  w = max(0, 1 - abs(z0 - z) / edge)
  accumulate(w)
```
After:
```text
k = near / (edge * d0)        // once per kernel
for each tap d:
  delta = k * (d - d0) / d
  w = max(0, 1 - abs(delta))
  accumulate(w)
```

## filament-101 — Reduce a control map to tiles and choose the cheapest kernel per tile

### Generic form
Before:
```text
for each pixel:
  output = gather(pixel, MAX_RADIUS)
  // gather uses only samples whose
  // own radius reaches this pixel
```
After:
```text
tile = minMaxReduce(radius, TILE)
tile = dilate(tile, MAX_RADIUS)
for each pixel:
  (lo, hi) = tile[pixel / TILE]
  if hi < HALF_PIXEL: output = input[pixel]
  else: output = gather(pixel, hi)
```

## filament-103 — Gate rare features with a specialization constant so they compile to nothing

### Generic form
Before:
```text
// uniform branch: code and registers always present
if uniforms.extraLightCount > 0:
  for i in 0..uniforms.extraLightCount:
    color += shade(extraLight[i])
```
After:
```text
constant HAS_EXTRA_LIGHTS = false  // set per pipeline
if HAS_EXTRA_LIGHTS:
  for i in 0..uniforms.extraLightCount:
    color += shade(extraLight[i])
// set to true whenever extraLightCount > 0
```

## filament-105 — Fetch morph targets on the GPU by vertex index instead of rewriting vertex buffers

### Generic form
Before:
```text
each frame:
  for v in vertices:
    p = base[v]
    for t in targets: p += weight[t] * delta[t][v]
    vertexBuffer[v] = p
  upload(vertexBuffer)
```
After:
```text
each frame: upload(weight)
vertex shader, for vertex v:
  p = base[v]
  for t in targets:
    if weight[t] != 0:
      p += weight[t] * fetch(deltaTexture, v, t)
```

## filament-106 — Keep the common case in fixed-size attributes and flag overflow with a sign

### Generic form
Before:
```text
// every vertex goes through the list
for i in 0..count[v]:
  (bone, w) = list[first[v] + i]
  p += w * transform(bone, x)
```
After:
```text
if weight[v].w >= 0:              // at most 4
  for i in 0..4:
    p += weight[v][i] * transform(bone[v][i], x)
else:
  // same attributes reused as offset and count
  for i in 0..overflowCount[v]:
    (bone, w) = overflow[overflowFirst[v] + i]
    p += w * transform(bone, x)
```

## filament-107 — Jitter sample positions per pixel and let a later filter remove the noise

### Generic form
Before:
```text
// many samples to hide banding
for i in 0..64:
  sum += f(origin + direction * (i / 64)) / 64
```
After:
```text
// different result by design: noise, not bands
j = fract(52.98 * fract(dot(pixel, (0.0671, 0.00584))))
for i in 0..16:
  sum += f(origin + direction * ((i + j) / 16)) / 16
// followed by a temporal or blur filter
```

## filament-108 — Round pyramid sizes so every level halves exactly

### Generic form
Before:
```text
w = inputWidth / 2
for level in 0..levels:
  // odd w: texels straddle, wider filter needed
  downsample(from w, to floor(w / 2)); w = floor(w / 2)
```
After:
```text
m = 2 ^ levels               // one factor of 2 per halving
w = max(m, round(inputWidth / 2 / m) * m)
for level in 0..levels:
  downsample(from w, to w / 2); w = w / 2   // always exact
```

## filament-109 — Find the lights for a pixel with a direct 3D grid index

### Generic form
Before:
```text
for light in allLights:
  color += shade(pixel, light)
```
After:
```text
// same result: culled lights contribute zero
x = floor(px * invTile.x); y = floor(py * invTile.y)
z = floor(log2(a * depth + b) * c + d)
z = clamp(z, 0, SLICES - 1)     // last slice is open-ended
cell = cells[x + y * strideY + z * strideZ]
for i in 0..cell.count:
  color += shade(pixel, lights[index[cell.offset + i]])
```

## filament-110 — Use a 1D table when the function acts on each channel alone

### Generic form
Before:
```text
table3 = bake(32 * 32 * 32)
output = table3(r, g, b)     // interpolated
```
After:
```text
if operations are all per channel:
  table1 = bake(512)
  output = (table1(r), table1(g), table1(b))
else:
  output = table3(r, g, b)
// differs only by interpolation error
```

## filament-111 — Accumulate angular coverage in a bitmask and count bits

### Generic form
Before:
```text
covered = array of 32 false
for (start, count) in spans:
  for i in start..start + count:
    covered[i] = true
result = countTrue(covered) / 32
```
After:
```text
// spans satisfy start + count <= 32
mask = 0
for (start, count) in spans:
  bits = ALL_ONES if count == 32
         else (1 << count) - 1
  mask |= bits << start
result = popcount(mask) / 32
```

## filament-112 — Filter the source once so that each consumer takes a few samples

### Generic form
Before:
```text
for each pixel:
  blockers = average of 16 depth reads
  size = penumbra(blockers)
  shadow = average of 16 depth comparisons(size)
```
After:
```text
// different estimator by design
moments = blur(encodeMoments(depthMap)) + mips
for each pixel:
  blockers = estimate(sample(moments, wide level))
  size = penumbra(blockers)
  shadow = bound(sample(moments, level(size)))
```

## filament-113 — Replace a low-frequency lookup by a short polynomial in the direction

### Generic form
Before:
```text
irradiance = sample(irradianceCubeMap, n)
```
After:
```text
// approximation: 2 bands; coefficients are
// pre-scaled by the basis constants
irradiance = c0
           + c1 * n.y + c2 * n.z + c3 * n.x
irradiance = max(irradiance, 0)
```

## filament-114 — Compute shared geometry and derivatives once for all layers

### Generic form
Before:
```text
for layer in layers:
  g = setup(normal, view)
  s = fetch(coordinate(g, layer))
  color += weigh(s, layer)
```
After:
```text
g = setup(normal, view)
for layer in layers:
  c[layer] = coordinate(g, layer)
for layer in layers:
  s[layer] = fetch(c[layer])
for layer in layers:
  color += weigh(s[layer], layer)
```

## filament-115 — Convert relaxed-precision maths to real 16-bit types

### Generic form
Before:
```text
relaxed float a, b
c = a * b + d      // target runs it at 32 bits
```
After:
```text
half a, b
c = a * b + d      // 16-bit; rounding differs
passes: convertRelaxedToHalf, simplify,
        removeRedundant, removeDead
```

## filament-116 — Take a large reduction with a hardware blit before running a wide filter

### Generic form
Before:
```text
small = wide_filter_downsample(source, target_size)
```
After:
```text
if source.size >= 8 * target_size:      // on both axes
    // still at least twice the target size afterwards
    source = blit_scale(source, source.size / 4)
small = wide_filter_downsample(source, target_size)
// approximation: the first reduction is a simple bilinear one
```

## filament-117 — Run a per-pixel post-process while the image is still in tile memory

### Generic form
Before:
```text
pass 1: render scene -> hdr_texture        // stored to memory
pass 2: for each pixel p:                  // loaded from memory
            out[p] = tone_map(read(hdr_texture, p))
```
After:
```text
pass 1, subpass A: render scene -> on-chip color
pass 1, subpass B: for each pixel p:
            out[p] = tone_map(current_tile_color(p))
        discard on-chip color              // never stored
```

## filament-118 — Attach a single-sample target and let the GPU resolve multisampling on tile store

### Generic form
Before:
```text
color = create_texture(samples = 4)
render scene -> color                 // stores 4 samples per pixel
resolve color -> color_single         // reads them all back
```
After:
```text
color_single = create_texture(samples = 1)
target = render_to_texture(color_single, implicit_samples = 4)
render scene -> target                // resolved while storing tiles
```

## filament-120 — Clear the whole target without a scissor so the fast clear applies

### Generic form
Before:
```text
set_scissor(viewport)
enable_scissor()
clear(color, depth)
```
After:
```text
covers_all = viewport.x == 0 and viewport.y == 0
         and viewport.width  >= target.width
         and viewport.height >= target.height
if covers_all: disable_scissor()
else:          set_scissor(viewport); enable_scissor()
clear(color, depth)
```

## filament-121 — Build derived textures on the GPU instead of computing and uploading them

### Generic form
Before:
```text
for y in 0..h: for x in 0..w:
    table[x, y] = kernel(x, y, params)      // on the CPU
upload(texture, table)
```
After:
```text
bind_target(texture)
draw_rectangle(w, h, for each pixel:
    output kernel(pixel.x, pixel.y, params))
```

## filament-122 — Round transient image sizes up to a granule so cached allocations match

### Generic form
Before:
```text
target = cache.get(width, height, format)     // exact match only
if none: target = create(width, height, format)
render(target, viewport = (width, height))
```
After:
```text
w = round_up(width, 16);  h = round_up(height, 16)
target = cache.get(w, h, format)
if none: target = create(w, h, format)
render(target, viewport = (width, height))
```

## filament-126 — Turn blending off when the destination content is irrelevant

### Generic form
Before:
```text
// target was just cleared to zero
target = source + target * (1 - source.alpha)
```
After:
```text
target = source      // identical on a zero target
```

## filament-127 — Swap in fresh storage when an update replaces everything that can be read

### Generic form
Before:
```text
write(buffer, offset, data)   // waits for the GPU
```
After:
```text
if data covers all valid contents of buffer:
  buffer.storage = newStorage(buffer.size)
  write(buffer, offset, data)   // no wait
else:
  write(buffer, offset, data)   // synchronized
```

## filament-130 — Do uploads before render passes and unbind stale resources

### Generic form
Before:
```text
passA()
update(viewUniforms)      // barrier between passes
passB()
passC()                   // still has A's bindings
```
After:
```text
update(viewUniforms for A, B)  // before all passes
passA(); unbindResources()
passB(); unbindResources()
passC()
```

## filament-132 — Drop explicit flushes and postpone deletes that force the GPU to finish

### Generic form
Before:
```text
blit(source -> target)
delete(target.framebuffer)   // may act as a finish
flush()
```
After:
```text
blit(source -> target)
whenFrameComplete(() -> delete(target.framebuffer))
// no flush: end of frame submits
```

## filament-134 — Store generated text as indices into a shared dictionary of lines

### Generic form
Before:
```text
for variant in variants:
    package.write(variant.text)
```
After:
```text
for variant in variants:
    ids = []
    for line in split_lines(minify(variant.text)):
        if line not in dictionary:
            dictionary[line] = dictionary.size
        ids.append(dictionary[line])
    package.write(ids)
package.write(dictionary)
// load: join(dictionary_line[id] for id in ids)
```

## filament-136 — Split short codes and their extension bytes into two streams

### Generic form
Before:
```text
for id in ids:
  out.push(id >> 8); out.push(id & 255)
```
After:
```text
// ids ranked by frequency, id < 65776
for id in ids:
  if id < 240: base.push(id); continue
  r = id - 240
  if r < 15 * 256:
    base.push(240 + (r >> 8)); extra.push(r & 255)
  else:
    base.push(255)
    extra.push(r >> 8); extra.push(r & 255)
// lossless: the decoder reads extra on base >= 240
```

## filament-137 — Cut text at generated names so that the rest deduplicates

### Generic form
Before:
```text
for line in text:        // line keeps its line break
  ids.push(dictionary.idOf(line))
// "x = temp_17 * y" and "x = temp_42 * y": 2 entries
```
After:
```text
for line in text:        // line keeps its line break
  for part in splitAroundGeneratedNames(line):
    ids.push(dictionary.idOf(part))
// shared: "x = ", " * y\n"; unique: "temp_17", "temp_42"
// decode: concatenate the parts
```
