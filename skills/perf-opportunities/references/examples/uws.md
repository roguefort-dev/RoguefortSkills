# Before/after examples for uws cards (10 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## uws-NNN /{p=1;print;next} /^## /{p=0} p' uws.md

## uws-003 — Remember how far you got in the source instead of queueing the unsent rest

### Generic form
Before:
```text
function send_file(c, source):
    append_bytes(c.queue, source)        // a slow receiver holds a whole copy
    remove_front(c.queue, write(c, c.queue))
function on_writable(c):
    remove_front(c.queue, write(c, c.queue))
```
After:
```text
// source stays valid and unchanged until c.offset reaches its end
function send_file(c, source):
    c.source, c.offset = source, 0
    on_writable(c)
function on_writable(c):
    if c.offset < len(c.source):
        c.offset += write(c, c.source[c.offset..len(c.source)])
```

## uws-005 — Try a decoder that needs the whole input first, and fall back to the streaming one

### Generic form
Before:
```text
function decode(data, n, limit):
    return decode_stream(data, n, limit) // keeps state, output in steps
```
After:
```text
// raw deflate, one independent message without its end marker, n >= 1, data may be written
function decode(data, n, limit):
    data[0] |= 1                         // say that the first block is the last one
    r = decode_at_once(data, n, limit)   // none: broken data or longer than limit
    if r != none:
        if r.used == n or (r.used + 1 == n and data[n - 1] == 0):
            return r.bytes               // it was the last one
    data[0] &= ~1                        // more blocks follow
    return decode_stream(data, n, limit)
```

## uws-007 — Store each broadcast once and give the subscribers only its number

### Generic form
Before:
```text
function publish(t, topic, message):
    for s in t.topics[topic]:
        write(s, message)                // subscribers times messages system calls
```
After:
```text
function publish(t, topic, message):
    for s in t.topics[topic]:
        if len(s.pending) == 0:
            append(t.waiting, s)
        append(s.pending, len(t.messages))       // a small number, not a copy
    if len(t.topics[topic]) > 0:
        append(t.messages, message)
function drain(t):                       // once for each turn of the loop
    for s in t.waiting:
        write_all(s, pick(t.messages, s.pending))    // one call for all of its messages
        s.pending = []
    t.waiting = []
    t.messages = []
```

## uws-012 — Count the terminator into the remaining length instead of giving it states

### Generic form
Before:
```text
// s starts as {left: size, phase: 0}; the block is done when s.phase == 2
function payload_bytes(s, data):
    n = min(s.left, len(data))
    s.left -= n
    s.used = n
    if s.left == 0 and s.phase == 0 and s.used < len(data):
        s.phase = 1                      // took the CR
        s.used += 1
    if s.phase == 1 and s.used < len(data):
        s.phase = 2                      // took the LF
        s.used += 1
    return n
```
After:
```text
// s starts as {left: size + 2}; the block is done when s.left == 0
function payload_bytes(s, data):
    n = min(s.left, len(data))
    payload = max(0, min(n, s.left - 2))
    s.left -= n
    s.used = n
    return payload
```

## uws-013 — Lay out the constant part of a fixed-size hash input at compile time

### Generic form
Before:
```text
function hash_key(key):                  // SUFFIX is a constant of 36 bytes
    padded = pad_message(key + SUFFIX)   // general code for any length
    state = copy(START)
    for at in 0..len(padded) step 64:
        compress(state, load_words(padded, at))
    return state
```
After:
```text
// the key always has 24 bytes: 6 words. The other words of both blocks never change
function hash_key(key):
    block = copy(FIRST_BLOCK)            // suffix and the first padding byte are in place
    for i in 0..6:
        block[i] = load_big_endian(key, 4 * i)
    state = copy(START)
    compress(state, block)
    compress(state, SECOND_BLOCK)        // constant: zeros and the length in bits
    return state
```

## uws-016 — Write the output a little to the left so that whole words cannot hurt the next record

### Generic form
Before:
```text
function unmask(buf, at, n, mask):       // mask: the 4 bytes in front of the payload
    for i in 0..n:
        buf[at + i] ^= mask[i & 3]
    return at                            // where the payload starts
```
After:
```text
// another record may start at at + n; 4 bytes behind the data are readable
// HEADER >= 4 bytes in front of at belong to this record and are no longer needed
function unmask(buf, at, n, mask):
    key = load_word(mask, 0)
    for w in 0..floor(n / 4) + 1:        // one word too many instead of a tail loop
        p = at + 4 * w
        store_word(buf, p - HEADER, load_word(buf, p) ^ key)
    return at - HEADER
```

## uws-018 — Parse in the receive buffer and copy only a head that was cut in two

### Generic form
Before:
```text
function on_data(conn, chunk):
    conn.saved += chunk                  // copies every byte
    used = parse_all(conn, conn.saved)
    conn.saved = conn.saved[used..len(conn.saved)]
```
After:
```text
// a head has at most MAX_HEAD bytes; longer ones are refused elsewhere
function on_data(conn, chunk):
    at = 0
    if len(conn.saved) > 0:              // rare: the last head was cut in two
        old = len(conn.saved)
        conn.saved += chunk[0..MAX_HEAD]
        used = parse_one(conn, conn.saved)
        if used == 0:
            return                       // still not whole, and all of chunk is saved
        conn.saved = ""
        at = used - old
    at += parse_all(conn, chunk[at..len(chunk)])    // reads in place
    conn.saved = chunk[at..len(chunk)]              // mostly empty
```

## uws-021 — Share one codec state between all connections when messages stand alone

### Generic form
Before:
```text
function decode_message(loop, conn, message):
    if conn.state == none:
        conn.state = new_state()         // window and tables for each connection
    return run_decoder(conn.state, message)
```
After:
```text
// loop.state = new_state() once; agreed with the sender: each message stands alone
function decode_message(loop, conn, message):
    reset_state(loop.state)
    return run_decoder(loop.state, message)
```

## uws-023 — Let one shared adapter point at the received data instead of copying it into a pipe per connection

### Generic form
Before:
```text
function on_network_data(c, data):
    append_bytes(c.pipe, data)           // a memory pipe in each connection: a copy
    decrypt_from(c.codec, c.pipe)
```
After:
```text
// loop.input is the only source that any codec of this loop reads from
function on_network_data(loop, c, data):
    loop.input.data = data               // no copy
    loop.input.at = 0
    decrypt_from(c.codec, loop.input)
    must_be_empty(loop.input)            // all is taken before the next connection comes
```

## uws-029 — Put closed objects on a list and free them after all events of the turn

### Generic form
Before:
```text
function dispatch(l, events):
    for e in events:
        e.object.refs += 1               // the callback may close the object
        on_event(l, e.object)
        e.object.refs -= 1
        if e.object.closed and e.object.refs == 0:
            free(e.object)               // later events of this turn must be searched for it
            remove_events_of(events, e.object)
```
After:
```text
function close(l, object):               // called by callbacks, for any object
    if not object.closed:
        object.closed = true
        append(l.dead, object)           // in the project a link inside the object
function dispatch(l, events):
    for e in events:
        if not e.object.closed:          // the memory is still there: safe to look
            on_event(l, e.object)
    for o in l.dead:
        free(o)
    l.dead = []
```
