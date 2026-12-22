# Before/after examples for curl cards (84 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## curl-NNN /{p=1;print;next} /^## /{p=0} p' curl.md

## curl-001 — Size hash tables to the population they will actually hold

### Generic form
Before:
```text
function make_table(expected):
    return array(16, null)                   // one size for every use
```
After:
```text
function make_table(expected):               // expected: number of entries this use will hold
    buckets = 16
    while buckets < expected: buckets = buckets * 2
    return array(buckets, null)
// 55-68x for lookups with 1 entry per bucket in place of 64, 8x in place of 4
// eight times more buckets than entries: 1.2x faster lookups in the cache, for eight times the memory
```

### curl 7632c0d25a 2022-08-27 · `lib/multi.c` · `Curl_multi_handle`
Signal: a hash table created with the same small fixed bucket count in every context, including containers that are expected to hold many more entries than the bucket count
Source: https://github.com/curl/curl/commit/7632c0d25a (curl)
Before:
```c
void Curl_init_dnscache(struct Curl_hash *hash)
{
  Curl_hash_init(hash, 7, Curl_hash_str, Curl_str_key_compare,
                 freednsentry);
}

/* single-transfer handle */
multi = Curl_multi_handle(1, 3);
/* shared handle */
Curl_init_dnscache(&share->hostcache);
/* multi handle, may resolve many host names */
struct Curl_multi *Curl_multi_handle(int hashsize, int chashsize)
{
  /* ... */
  Curl_init_dnscache(&multi->hostcache);
  /* ... */
}
```
After:
```c
#define CURL_DNS_HASH_SIZE 71

void Curl_init_dnscache(struct Curl_hash *hash, int size)
{
  Curl_hash_init(hash, size, Curl_hash_str, Curl_str_key_compare,
                 freednsentry);
}

/* single-transfer handle: minimal hash */
multi = Curl_multi_handle(1, 3, 7);
/* shared handle: in-between size */
Curl_init_dnscache(&share->hostcache, 23);
/* multi handle */
struct Curl_multi *Curl_multi_handle(int hashsize, int chashsize,
                                     int dnssize)
{
  /* ... */
  Curl_init_dnscache(&multi->hostcache, dnssize);
  /* ... */
}
/* curl_multi_init(): Curl_multi_handle(..., ..., CURL_DNS_HASH_SIZE) */
```

## curl-002 — Specialize the hash function and key comparison to the key type

### Generic form
Before:
```text
function lookup(t, key_bytes):       // generic: byte-string keys, callbacks stored in the table
    e = t.head[t.hash(key_bytes) & t.mask]
    while e is not none:
        if t.equal(e.key, key_bytes): return e.value
        e = e.next
    return none
```
After:
```text
function lookup(t, key):               // integer key stored in the entry
    x = (key xor (key >> 32)) * 0x9E3779B97F4A7C15 & ALL      // inlined multiply-mix
    x = (x xor (x >> 32)) * 0xD6E8FEB86659FD93 & ALL
    e = t.head[(x xor (x >> 32)) & t.mask]
    while e is not none:
        if e.key == key: return e.value    // one integer compare
        e = e.next
    return none
// 5x from 16 to 100k keys; string keys from outside still need a seeded hash
```

### curl 9ebcfe9dff 2002-04-12 · `lib/hash.c` · `_hash_str`
Signal: a hash table whose keys carry a runtime type tag, so every slot computation and key comparison branches on the tag, and whose string hash is a shift-and-fold loop with an extra mask test per byte
Source: https://github.com/curl/curl/commit/9ebcfe9dff (curl)
Before:
```c
static unsigned long
curl_hash_str(const char *key, unsigned int key_length)
{
  register unsigned long h = 0;
  register unsigned long g;
  register char *p = (char *) key;
  register char *end = (char *) key + key_length;

  while (p < end) {
    h = (h << 4) + *p++;
    if ((g = (h & 0xF0000000))) {
      h = h ^ (g >> 24);
      h = h ^ g;
    }
  }
  return h;
}

#define FIND_SLOT(__h, __s_key, __s_key_len, __n_key) \
  ((__s_key ? curl_hash_str(__s_key, __s_key_len) \
            : curl_hash_num(__n_key)) % (__h)->slots)

static int
curl_hash_key_compare(curl_hash_key *key1, curl_hash_key *key2)
{
  if (key1->type == CURL_HASH_KEY_IS_NUM) {
    if (key2->type == CURL_HASH_KEY_IS_STRING)
      return 0;
    if (key1->value.num == key2->value.num)
      return 1;
  } else {
    if (key2->type == CURL_HASH_KEY_IS_NUM)
      return 0;
    if (memcmp(key1->value.str.val, key2->value.str.val,
               MIN(key1->value.str.len, key2->value.str.len)) == 0)
      return 1;
  }
  return 0;
}
```
After:
```c
static unsigned long
_hash_str (const char *key, size_t key_length)
{
  char *end = (char *) key + key_length;
  unsigned long h = 5381;

  while (key < end) {
    h += h << 5;
    h ^= (unsigned long) *key++;
  }
  return h;
}

#define find_slot(__h, __k, __k_len) (_hash_str(__k, __k_len) % (__h)->slots)

static int
_hash_key_compare (char *key1, size_t key1_len, char *key2, size_t key2_len)
{
  if (key1_len == key2_len &&
      *key1 == *key2 &&
      memcmp(key1, key2, key1_len) == 0) {
    return 1;
  }
  return 0;
}
```

### curl b2ea1bfcd6 2015-04-28 · `lib/hash.c` · `Curl_str_key_compare`
Signal: a key comparison that tests length equality, then a separate first-byte equality, then a full memcmp, where the first-byte test adds a branch that the memcmp already covers
Source: https://github.com/curl/curl/commit/b2ea1bfcd6 (curl)
Before:
```c
size_t Curl_str_key_compare(void*k1, size_t key1_len, void*k2, size_t key2_len)
{
  char *key1 = (char *)k1;
  char *key2 = (char *)k2;

  if(key1_len == key2_len &&
      *key1 == *key2 &&
      memcmp(key1, key2, key1_len) == 0) {
    return 1;
  }

  return 0;
}
```
After:
```c
size_t Curl_str_key_compare(void *k1, size_t key1_len,
                            void *k2, size_t key2_len)
{
  if((key1_len == key2_len) && !memcmp(k1, k2, key1_len))
    return 1;

  return 0;
}
```

## curl-010 — Scan once, search with `memchr`, and anchor matches where they must be

### Generic form
Before:
```text
function find(s, wanted):
    i = 0
    while i < len(s) and s[i] != wanted: i += 1
    return i
```
After:
```text
function find(s, wanted):
    if len(s) < 16:                          // a call costs more than a short loop
        i = 0
        while i < len(s) and s[i] != wanted: i += 1
        return i
    return library_find_byte(s, wanted)      // vectorised; len(s) when the byte is absent
// the library call: 19-25x from 1,024 bytes on, 7.8x at 64, 1.7x at 16
// 0.5-0.6x at 4 bytes and 0.9-1.2x at 8, hence the loop for short strings
```

### curl 64fa3b8d64 2016-02-04 · `lib/vtls/nss.c` · `dup_nickname`
Signal: a search for the last occurrence of a character (reverse scan from the string end) when the code only needs to know whether the character occurs anywhere
Source: https://github.com/curl/curl/commit/64fa3b8d64 (curl)
Before:
```c
  /* search the last slash; we require at least one slash in a file name */
  n = strrchr(str, '/');
  if(!n) {
    infof(data, "warning: certificate file name \"%s\" handled as nickname; "
          "please use \"./%s\" to force file name\n", str, str);
    return strdup(str);
  }
```
After:
```c
  /* search the first slash; we require at least one slash in a file name */
  n = strchr(str, '/');
  if(!n) {
    infof(data, "warning: certificate file name \"%s\" handled as nickname; "
          "please use \"./%s\" to force file name\n", str, str);
    return strdup(str);
  }
```

## curl-012 — Sort read-only lookup tables and binary-search them

### Generic form
Before:
```text
function f(names, key):              // table in the order it was written
    for i in 0..length(names):
        if names[i] == key: return i
    return none
```
After:
```text
function f(sorted_names, key):         // names sorted in the source; a test checks the order
    lo = 0;  hi = length(sorted_names)
    while lo < hi:
        mid = (lo + hi) >> 1
        if sorted_names[mid] < key: lo = mid + 1
        else: hi = mid
    if lo < length(sorted_names) and sorted_names[lo] == key: return lo
    return none
// sort order and lookup must use the same comparison
// 1.4-1.7x at 64 names, 4x at 300; at 4-16 names the scan was faster (binary 0.5-0.65x)
// single-character keys: index a 128-entry table instead
```

### curl 07dd60c05b 2024-01-08 · `src/tool_getparam.c` · `getparameter`
Signal: a lookup that walks an entire table of option names with a case-insensitive prefix compare per entry to find a long name, and walks the same table again comparing first characters to find a single-letter alias
Source: https://github.com/curl/curl/commit/07dd60c05b (curl)
Before:
```c
static const struct LongShort aliases[]= {
  /* unsorted: {"url", ...}, {"dns-ipv4-addr", ...}, ... */
};

    size_t fnam = strlen(word);
    int numhits = 0;
    for(j = 0; j < sizeof(aliases)/sizeof(aliases[0]); j++) {
      if(curl_strnequal(aliases[j].lname, word, fnam)) {
        longopt = TRUE;
        numhits++;
        if(curl_strequal(aliases[j].lname, word)) {
          parse = aliases[j].letter;
          hit = j;
          numhits = 1; /* a single unique hit */
          break;
        }
        parse = aliases[j].letter;
        hit = j;
      }
    }
    /* ... */
    /* short option */
    if(hit < 0) {
      for(j = 0; j < sizeof(aliases)/sizeof(aliases[0]); j++) {
        if(letter == aliases[j].letter[0]) {
          hit = j;
          break;
        }
      }
    }
```
After:
```c
/* this array MUST be alphasorted based on the 'lname' */
static const struct LongShort aliases[]= { /* ... */ };

static int findarg(const void *a, const void *b)
{
  const struct LongShort *aa = a;
  const struct LongShort *bb = b;
  return strcmp(aa->lname, bb->lname);
}

static const struct LongShort *single(char letter)
{
  static const struct LongShort *singles[128 - ' ']; /* ASCII => pointer */
  static bool singles_done = FALSE;
  if(!singles_done) {
    unsigned int j;
    for(j = 0; j < sizeof(aliases)/sizeof(aliases[0]); j++) {
      if(!aliases[j].letter[1]) {
        unsigned char l = aliases[j].letter[0];
        singles[l - ' '] = &aliases[j];
      }
    }
    singles_done = TRUE;
  }
  return singles[letter - ' '];
}

    struct LongShort key;
    key.lname = word;
    a = bsearch(&key, aliases, sizeof(aliases)/sizeof(aliases[0]),
                sizeof(aliases[0]), findarg);
    if(a) {
      longopt = TRUE;
      parse = a->letter;
    }
    /* ... */
    /* short option */
    if(!a)
      a = single(letter);
```

### curl 4464c9f2c6 2024-06-10 · `src/tool_writeout.c` · `ourWriteOut`
Signal: a loop over a growing, NULL-terminated table of names that computes strlen of each entry and does a case-insensitive compare per entry for every name looked up
Source: https://github.com/curl/curl/commit/4464c9f2c6 (curl)
Before:
```c
static const struct writeoutvar variables[] = {
  {"certs", VAR_CERT, CURLINFO_NONE, writeString},
  /* ... loosely ordered ... */
  {NULL, VAR_NONE, CURLINFO_NONE, NULL}
};

          vlen = end - ptr;
          for(i = 0; variables[i].name; i++) {
            if((strlen(variables[i].name) == vlen) &&
               curl_strnequal(ptr, variables[i].name, vlen)) {
              match = TRUE;
              switch(variables[i].id) {
              /* ... */
              default:
                (void)variables[i].writefunc(stream, &variables[i],
                                             per, per_result, false);
                break;
              }
              break;
            }
          }
```
After:
```c
/* Variable names MUST be in alphabetical order. */
static const struct writeoutvar variables[] = { /* ... sorted, no NULL ... */ };

static int
matchvar(const void *m1, const void *m2)
{
  const struct writeoutvar *v1 = m1;
  const struct writeoutvar *v2 = m2;
  return strcmp(v1->name, v2->name);
}

          vlen = end - ptr;
          curlx_dyn_reset(&name);
          if(!curlx_dyn_addn(&name, ptr, vlen)) {
            find.name = curlx_dyn_ptr(&name);
            wv = bsearch(&find,
                         variables, sizeof(variables)/sizeof(variables[0]),
                         sizeof(variables[0]), matchvar);
          }
          if(wv) {
            switch(wv->id) {
            /* ... */
            default:
              (void)wv->writefunc(stream, wv, per, per_result, false);
              break;
            }
          }
```

## curl-014 — Exit as soon as the answer is known, and try the likely answer first

### Generic form
Before:
```text
function same_name(a, b):            // ignores ASCII case
    if len(a) != len(b): return false
    for i in 0..len(a):
        if lower(a[i]) != lower(b[i]): return false
    return true
```
After:
```text
function same_name(a, b):
    if len(a) != len(b): return false
    if equal_bytes(a, b): return true          // the likely answer: identical
    for i in 0..len(a):
        if lower(a[i]) != lower(b[i]): return false
    return true
// 8.5-8.9x when 98% of the pairs are identical
// 0.95-0.97x when they never are
```

### curl 9b6545c479 2001-11-01 · `lib/url.c` · `ConnectionExists`
Signal: a linear search that, on finding the one entry that matches the key but is unusable, discards it and keeps scanning the rest of the table even though keys are unique so no further match can exist
Source: https://github.com/curl/curl/commit/9b6545c479 (curl)
Before:
```c
  for(i=0; i< data->state.numconnects; i++) {
    check = data->state.connects[i];
    if(!check)
      continue;
    if(strequal(needle->protostr, check->protostr) &&
       strequal(needle->name, check->name) &&
       (needle->remote_port == check->remote_port) ) {
      /* ... */
      dead = SocketIsDead(check->firstsocket);
      if(dead) {
        Curl_disconnect(check); /* disconnect resources */
        data->state.connects[i]=NULL; /* nothing here */
        continue; /* try another one now */
      }
      *usethis = check;
      return TRUE;
    }
  }
  return FALSE;
```
After:
```c
  for(i=0; i< data->state.numconnects; i++) {
    check = data->state.connects[i];
    if(!check)
      continue;
    if(strequal(needle->protostr, check->protostr) &&
       strequal(needle->name, check->name) &&
       (needle->remote_port == check->remote_port) ) {
      /* ... */
      dead = SocketIsDead(check->firstsocket);
      if(dead) {
        Curl_disconnect(check); /* disconnect resources */
        data->state.connects[i]=NULL; /* nothing here */
        /* There's no need to continue search, because we only store
           one connection for each unique set of identifiers */
        return FALSE;
      }
      *usethis = check;
      return TRUE;
    }
  }
  return FALSE;
```

### curl b12c2b91df 2022-05-18 · `lib/strcase.c` · `Curl_strcasecompare`
Signal: a case-insensitive string compare that breaks out of the loop on mismatch and then re-normalizes and compares the current characters again after the loop, with per-character range-check case conversion
Source: https://github.com/curl/curl/commit/b12c2b91df (curl)
Before:
```c
char Curl_raw_toupper(char in)
{
  if(in >= 'a' && in <= 'z')
    return (char)('A' + in - 'a');
  return in;
}

int Curl_strcasecompare(const char *first, const char *second)
{
  while(*first && *second) {
    if(Curl_raw_toupper(*first) != Curl_raw_toupper(*second))
      /* get out of the loop as soon as they don't match */
      break;
    first++;
    second++;
  }
  /* comparison here (possibly again) */
  return (Curl_raw_toupper(*first) == Curl_raw_toupper(*second));
}
```
After:
```c
static const unsigned char touppermap[256] = { /* ... */ };

char Curl_raw_toupper(char in)
{
  return touppermap[(unsigned char) in];
}

int Curl_strcasecompare(const char *first, const char *second)
{
  while(*first && *second) {
    if(Curl_raw_toupper(*first) != Curl_raw_toupper(*second))
      /* get out of the loop as soon as they don't match */
      return 0;
    first++;
    second++;
  }
  /* either equal or different length: only compare zero-ness */
  return !*first == !*second;
}
```

## curl-015 — Small integer IDs, ID-indexed tables and bitsets instead of pointer lists

### Generic form
Before:
```text
function add(name, t)
    for e in list: if e.name == name: e.total += t; move e to front; return
    append new entry
```
After:
```text
static ID = register("name")                  // once per call site
function add(id, t)
    total[id] += t; used.set(id)
function collect()
    for id in used.bits(): report(id, total[id]); total[id] = 0
    used.clear()
```

### curl 73c0180cb6 2026-09-02 · `lib/multi.c` · `curl_multi_info_read`
Signal: a separate linked list of pending completion messages, with a list node embedded in every object, that must be scanned linearly to remove an object's entry when the object is detached, alongside an existing per-object membership set that already records the same state
Source: https://github.com/curl/curl/commit/73c0180cb6 (curl)
Before:
```c
struct Curl_message {
  struct Curl_llist_node list;
  struct CURLMsg extmsg;
};
/* in each transfer: struct Curl_message msg; */
/* in the multi: struct Curl_llist msglist; struct uint32_bset msgsent; */

static void multi_addmsg(struct Curl_multi *multi, struct Curl_message *msg)
{
  Curl_llist_append(&multi->msglist, msg, &msg->list);
}

/* on remove_handle */
  for(e = Curl_llist_head(&multi->msglist); e; e = Curl_node_next(e)) {
    struct Curl_message *msg = Curl_node_elem(e);
    if(msg->extmsg.easy_handle == data) {
      Curl_node_remove(e);
      break;
    }
  }

/* curl_multi_info_read */
    if(Curl_llist_count(&multi->msglist)) {
      e = Curl_llist_head(&multi->msglist);
      msg = Curl_node_elem(e);
      Curl_node_remove(e);
      *msgs_in_queue = curlx_uztosi(Curl_llist_count(&multi->msglist));
      msg_result = &msg->extmsg;
    }
```
After:
```c
/* in each transfer: struct CURLMsg msg; */
/* in the multi: struct uint32_bset msgsent; (unread messages by id) */

static void multi_addmsg(struct Curl_multi *multi, struct Curl_easy *data)
{
  Curl_uint32_bset_add(&multi->msgsent, data->mid);
}

/* on remove_handle: no list scan */

/* curl_multi_info_read */
    uint32_t mid;
    if(Curl_uint32_bset_first(&multi->msgsent, &mid)) {
      struct Curl_easy *data = Curl_multi_get_easy(multi, mid);
      Curl_uint32_bset_remove(&multi->msgsent, mid);
      *msgs_in_queue =
        curlx_uztosi(Curl_uint32_bset_count(&multi->msgsent));
      if(data)
        msg_result = &data->msg;
    }
```

## curl-016 — Timer bookkeeping: one global node per owner, fixed slots per timer kind

### Generic form
Before:
```text
function set_timer(owner, kind, when):
    tree.insert({when: when, owner: owner, kind: kind})  // older timers of this kind stay and fire in vain
function next_deadline(): return tree.smallest().when
```
After:
```text
// owner.at: one deadline per kind, infinity when unset; owner.earliest: what the tree holds for it
function set_timer(owner, kind, when):
    owner.at[kind] = when
    reindex(owner)
function reindex(owner):                     // also after each expiry and each cancel
    m = smallest_of(owner.at)
    if m == owner.earliest: return
    if owner.earliest != infinity: tree.remove(owner)
    owner.earliest = m
    if m != infinity: tree.insert(owner)     // ordered by earliest
// 1.9x with 1,000 owners, 5 kinds and timers that are mostly set again before they fire
// a timer set twice fires once now. A forgotten reindex() after an expiry loses the owner's other deadlines
```

### curl 232ad6549a 2010-08-10 · `lib/multi.c` · `Curl_expire`
Signal: each owner holds a single deadline slot in a global ordered timer structure, and a request for a later deadline while an earlier one is pending is silently dropped instead of being kept for when the earlier one fires
Source: https://github.com/curl/curl/commit/232ad6549a (curl)
Before:
```c
/* Curl_expire(data, milli) */
    if(nowp->tv_sec || nowp->tv_usec) {
      long diff = curlx_tvdiff(set, *nowp);
      if(diff > 0)
        /* the new expire time was later so we don't change this */
        return;
      /* remove old node from splay tree, re-add with new time */
    }

/* curl_multi_perform: when a handle's timer fires */
    multi->timetree = Curl_splaygetbest(now, multi->timetree, &t);
    if(t) {
      struct SessionHandle *d = t->payload;
      struct timeval *tv = &d->state.expiretime;
      tv->tv_sec = 0;
      tv->tv_usec = 0;
    }
```
After:
```c
/* per handle: struct curl_llist *timeoutlist; sorted, nearest first */

/* Curl_expire(data, milli) */
    if(nowp->tv_sec || nowp->tv_usec) {
      long diff = curlx_tvdiff(set, *nowp);
      if(diff > 0) {
        /* later: just add it to the per-handle queue and get out */
        multi_addtimeout(data->state.timeoutlist, &set);
        return;
      }
      /* earlier: queue the current head, then update the tree node */
      multi_addtimeout(data->state.timeoutlist, nowp);
      /* remove old node from splay tree, re-add with new time */
    }

/* curl_multi_perform: when a handle's timer fires */
    if(t) {
      struct SessionHandle *d = t->payload;
      struct timeval *tv = &d->state.expiretime;
      struct curl_llist *list = d->state.timeoutlist;
      for(e = list->head; e; ) {
        struct curl_llist_element *n = e->next;
        if(curlx_tvdiff(*(struct timeval *)e->ptr, now) < 0)
          Curl_llist_remove(list, e, NULL); /* outdated */
        e = n;
      }
      if(!list->size) {
        tv->tv_sec = 0;
        tv->tv_usec = 0;
      }
      else {
        /* promote next pending timeout to the tree key */
        e = list->head;
        memcpy(tv, e->ptr, sizeof(*tv));
        Curl_llist_remove(list, e, NULL);
      }
    }
```

## curl-017 — Lean hash layouts: singly linked chains, then open addressing

### Generic form
Before:
```text
function find(buckets, key):                 // each node lives in its own allocation
    node = buckets[hash(key) & (len(buckets) - 1)]
    while node != null:
        if node.key == key: return node.value
        node = node.next
    return null
```
After:
```text
function insert(keys, values, key, value):   // two flat arrays, a power of two, at most half full
    i = hash(key) & (len(keys) - 1)
    while keys[i] != -1 and keys[i] != key: i = (i + 1) & (len(keys) - 1)      // -1 marks a free slot
    keys[i] = key
    values[i] = value
function find(keys, values, key):
    i = hash(key) & (len(keys) - 1)
    while keys[i] != -1:
        if keys[i] == key: return values[i]
        i = (i + 1) & (len(keys) - 1)
    return null
// 2.8x at 1,048,576 integer keys, 1.1-1.6x at 4,096, 0.8-1.1x at 64; all lookups hit
// removal needs a marker or a shift back of the entries that follow
```

### curl 069f9d066e 2025-02-16 · `lib/hash.c` · `Curl_hash_pick`
Signal: a chained hash table whose buckets are full doubly linked list headers and whose entries embed doubly linked list nodes, although chains are only ever walked forward
Source: https://github.com/curl/curl/commit/069f9d066e (curl)
Before:
```c
struct Curl_hash_element {
  struct Curl_llist_node list;   /* prev, next, owner list, ... */
  void   *ptr;
  Curl_hash_elem_dtor dtor;
  size_t key_len;
  char   key[1];
};
struct Curl_hash {
  struct Curl_llist *table;      /* one list header per slot */
  /* ... */
};

  h->table = malloc(h->slots * sizeof(struct Curl_llist));
  for(i = 0; i < h->slots; ++i)
    Curl_llist_init(&h->table[i], hash_element_dtor);

void *Curl_hash_pick(struct Curl_hash *h, void *key, size_t key_len)
{
  struct Curl_llist_node *le;
  struct Curl_llist *l = &h->table[h->hash_func(key, key_len, h->slots)];
  for(le = Curl_llist_head(l); le; le = Curl_node_next(le)) {
    struct Curl_hash_element *he = Curl_node_elem(le);
    if(h->comp_func(he->key, he->key_len, key, key_len))
      return he->ptr;
  }
  return NULL;
}
```
After:
```c
struct Curl_hash_element {
  struct Curl_hash_element *next;
  void   *ptr;
  Curl_hash_elem_dtor dtor;
  size_t key_len;
  char   key[1];
};
struct Curl_hash {
  struct Curl_hash_element **table;  /* one head pointer per slot */
  /* ... */
};

  h->table = calloc(h->slots, sizeof(struct Curl_hash_element *));

void *Curl_hash_pick(struct Curl_hash *h, void *key, size_t key_len)
{
  struct Curl_hash_element *he = h->table[h->hash_func(key, key_len, h->slots)];
  while(he) {
    if(h->comp_func(he->key, he->key_len, key, key_len))
      return he->ptr;
    he = he->next;
  }
  return NULL;
}

/* delete: walk with a pointer-to-pointer anchor */
    he_anchor = &h->table[h->hash_func(key, key_len, h->slots)];
    while(*he_anchor) {
      he = *he_anchor;
      if(h->comp_func(he->key, he->key_len, key, key_len)) {
        *he_anchor = he->next;
        --h->size;
        hash_elem_destroy(h, he);
        return 0;
      }
      he_anchor = &he->next;
    }
```

## curl-018 — Sliding-window rates from a ring of timestamped samples

### Generic form
Before:
```text
function rate(samples, k):           // bytes in each past second; sums the window at every call
    s = 0
    for i in max(0, len(samples) - k)..len(samples): s += samples[i]
    return s / max(1, min(k, len(samples)))
```
After:
```text
SIZE = 8                             // window + 1 entries of {total, time}, times in milliseconds
function sample(r, total, now):      // total bytes so far; r.n counts samples
    r.ring[r.n % SIZE] = {total: total, time: now}
    r.n += 1
function rate(r):                    // bytes per second between the oldest and newest sample
    if r.n < 2: return 0
    new = r.ring[(r.n - 1) % SIZE]
    old = r.ring[max(r.n, SIZE) % SIZE]
    if r.n < SIZE: old = r.ring[0]
    return ((new.total - old.total) * 1000) / max(1, new.time - old.time)
// 23-31x with a window of 1,024 samples
// loses with 8 samples (0.85-0.9x): there the gain is only the use of real elapsed time
```

### curl ef48c73783 2001-10-12 · `lib/progress.c` · `Curl_pgrsUpdate`
Signal: a current-rate computed from a circular array of cumulative amounts by dividing the difference between newest and oldest sample by the number of slots between them, assuming every slot is exactly one time unit apart
Source: https://github.com/curl/curl/commit/ef48c73783 (curl)
Before:
```c
  int nowindex = data->progress.speeder_c % CURR_TIME;
  int checkindex;
  int count;

  data->progress.speeder[nowindex] =
    data->progress.downloaded>data->progress.uploaded?
    data->progress.downloaded:data->progress.uploaded;
  data->progress.speeder_c++;
  count = ((data->progress.speeder_c>=CURR_TIME)?
           CURR_TIME:data->progress.speeder_c) - 1;
  checkindex = (data->progress.speeder_c>=CURR_TIME)?
    data->progress.speeder_c%CURR_TIME:0;

  data->progress.current_speed =
    (data->progress.speeder[nowindex]-
     data->progress.speeder[checkindex])/(count?count:1);
```
After:
```c
  int nowindex = data->progress.speeder_c % CURR_TIME;
  int checkindex;
  int countindex;

  data->progress.speeder[nowindex] =
    data->progress.downloaded>data->progress.uploaded?
    data->progress.downloaded:data->progress.uploaded;
  data->progress.speeder_time[nowindex] = now;
  data->progress.speeder_c++;
  countindex = ((data->progress.speeder_c>=CURR_TIME)?
                CURR_TIME:data->progress.speeder_c) - 1;

  if(countindex) {
    long span_ms;
    checkindex = (data->progress.speeder_c>=CURR_TIME)?
      data->progress.speeder_c%CURR_TIME:0;
    span_ms = Curl_tvdiff(now, data->progress.speeder_time[checkindex]);
    data->progress.current_speed =
      (data->progress.speeder[nowindex]-
       data->progress.speeder[checkindex])/((double)span_ms/1000);
  }
  else
    data->progress.current_speed = data->progress.speeder[nowindex];
```

## curl-019 — Turn recursive state machines into loops

### Generic form
Before:
```text
function run(input, i, state, count):
    if i == len(input): return count
    [state, count] = step(state, input[i], count)
    return run(input, i + 1, state, count)   // one stack frame per input item, unless the compiler removes it
```
After:
```text
function run(input, i, state, count):
    while i < len(input):
        [state, count] = step(state, input[i], count)
        i += 1
    return count
// 6.6x (47x with wide vectors) when the frames stay, 4,000 items; the same when the compiler makes a loop of it
// the real gain is safety: a long input can no longer overflow the stack
```

### curl 59f07ddf28 2010-10-20 · `lib/ftp.c` · `wc_statemach`
Signal: a state machine function that advances by calling itself recursively, keeps all per-state locals at function scope so every frame carries them, and stores the recursive result before falling through to a common return so the call is not in tail position
Source: https://github.com/curl/curl/commit/59f07ddf28 (curl)
Before:
```c
static CURLcode wc_statemach(struct connectdata *conn)
{
  struct ftp_conn *ftpc = &conn->proto.ftpc;
  struct WildcardData *wildcard = &(conn->data->wildcard);
  struct ftp_wc_tmpdata *ftp_tmp = wildcard->tmp;
  char *tmp_path;
  CURLcode ret = CURLE_OK;
  long userresponse = 0;
  switch (wildcard->state) {
  case CURLWC_MATCHING:
    ftp_tmp = wildcard->tmp;
    /* ... */
    wildcard->state = CURLWC_DOWNLOADING;
    /* ... */
    ret = wc_statemach(conn);
    break;
  case CURLWC_DOWNLOADING: {
    tmp_path = malloc(/* ... */);
    /* ... */
    userresponse = conn->data->set.chunk_bgn(/* ... */);
    /* ... */
  } break;
  case CURLWC_SKIP: {
    /* ... */
    wildcard->state = (wildcard->filelist->size == 0) ?
                      CURLWC_CLEAN : CURLWC_DOWNLOADING;
    ret = wc_statemach(conn);
  } break;
  /* ... */
  }
  return ret;
}
```
After:
```c
/* This is called recursively */
static CURLcode wc_statemach(struct connectdata *conn)
{
  struct WildcardData * const wildcard = &(conn->data->wildcard);
  CURLcode ret = CURLE_OK;

  switch (wildcard->state) {
  case CURLWC_MATCHING: {
    struct ftp_wc_tmpdata *ftp_tmp = wildcard->tmp;
    /* ... */
    wildcard->state = CURLWC_DOWNLOADING;
    /* ... */
    return wc_statemach(conn);
  } break;
  case CURLWC_DOWNLOADING: {
    struct ftp_conn *ftpc = &conn->proto.ftpc;
    char *tmp_path = malloc(/* ... */);
    /* ... */
    long userresponse = conn->data->set.chunk_bgn(/* ... */);
    /* ... */
  } break;
  case CURLWC_SKIP: {
    /* ... */
    wildcard->state = (wildcard->filelist->size == 0) ?
                      CURLWC_CLEAN : CURLWC_DOWNLOADING;
    return wc_statemach(conn);
  } break;
  /* ... */
  }
  return ret;
}
```

## curl-020 — Drive many operations from one thread with resumable state machines

### Generic form
Before:
```text
function fetch(url):                     // needs a thread for each transfer
    s = connect(url.host)                // waits
    write_all(s, request(url))           // waits
    return read_to_end(s)                // waits
```
After:
```text
function step(t):                        // one transfer; never waits. t.at: 0 at first
    repeat:
        if t.at == 0:
            t.s = start_connect(t.host)
            t.at = 1
        else if t.at == 1:
            if not connected(t.s):
                return "wants write"
            t.at = 2
        else if t.at == 2:
            t.sent += try_write(t.s, t.request, t.sent)    // 0 if there is no room
            if t.sent < len(t.request):
                return "wants write"
            t.at = 3
        else:
            b = try_read(t.s)            // none: nothing there; "": the other side has closed
            if b == none:
                return "wants read"
            if b == "":
                return "done"
            t.data = t.data + b
function run_all(list):
    live = []
    for t in list:
        t.wants = step(t)
        append(live, t)
    while len(live) > 0:
        for t in wait_for_any(live):     // a single wait, for what each one wants
            t.wants = step(t)
            if t.wants == "done":
                remove(live, t)
// simulated, 200 runs with up to 8 transfers and random short reads and writes: all complete, with
// one thread instead of one for each transfer
// errors need a state of their own; name look-up and file access can still block the thread
```

### curl c5fdeef41d 2001-10-01 · `lib/connect.c` · `Curl_connecthost`
Signal: a loop over candidate addresses calls connect() on a blocking socket, so the thread stalls for the full OS connect timeout on each unreachable address and no caller-defined timeout can be enforced
Source: https://github.com/curl/curl/commit/c5fdeef41d (curl)
Before:
```c
/* url.c, ConnectPlease */
  conn->firstsocket = -1;
  for (ai = conn->hp; ai; ai = ai->ai_next) {
    conn->firstsocket = socket(ai->ai_family, ai->ai_socktype,
                               ai->ai_protocol);
    if (conn->firstsocket < 0)
      continue;
    if (connect(conn->firstsocket, ai->ai_addr, ai->ai_addrlen) < 0) {
      sclose(conn->firstsocket);
      conn->firstsocket = -1;
      continue;
    }
    break;
  }
```
After:
```c
static int waitconnect(int sockfd, int timeout_msec)
{
  fd_set fd;
  struct timeval interval;
  FD_ZERO(&fd);
  FD_SET(sockfd, &fd);
  interval.tv_sec = timeout_msec/1000;
  interval.tv_usec = (timeout_msec%1000)*1000;
  rc = select(sockfd+1, NULL, &fd, NULL, &interval);
  if(-1 == rc) return -1;   /* error */
  if(0 == rc)  return 1;    /* timeout */
  return 0;                 /* connected */
}

/* Curl_connecthost */
  for (ai = conn->hp; ai; ai = ai->ai_next) {
    sockfd = socket(ai->ai_family, ai->ai_socktype, ai->ai_protocol);
    if (sockfd < 0)
      continue;
    nonblock(sockfd, TRUE);
    rc = connect(sockfd, ai->ai_addr, ai->ai_addrlen);
    if(0 == rc)
      break;
    rc = waitconnect(sockfd, timeout);
    if(0 != rc) {
      sclose(sockfd);
      sockfd = -1;
      continue;
    }
    nonblock(sockfd, FALSE);
    break;
  }
```

## curl-022 — Keep running the state machine until it would actually block

### Generic form
Before:
```text
function on_ready(op):                       // called by the event loop
    step(op)                                 // one state, then wait for the next event
```
After:
```text
function on_ready(op):
    loop:
        before = op.state
        step(op)
        if op.state == DONE or op.would_block:
            break
        if op.state == before:
            break                            // no progress: never spin here
// simulated, 5 states and one real wait: 2 turns of the loop instead of 6
// a long run of ready states holds up the others: give it a limit where that can happen
```

### curl 55f1e787f3 2010-02-01 · `lib/multi.c` · `curl_multi_perform`
Signal: a step function that returns "call me again" to the event loop after an internal transition that needed no I/O, and arms a near-immediate timer so the loop comes back to it, instead of the caller re-running the step at once
Source: https://github.com/curl/curl/commit/55f1e787f3 (curl)
Before:
```c
/* end of multi_runsingle() */
  if(CURLM_CALL_MULTI_PERFORM == result)
    /* make this handle expire really soon so it is taken care of */
    Curl_expire(easy->easy_handle, 1);
  return result;

/* curl_multi_perform */
  while(easy != &multi->easy) {
    CURLMcode result;
    result = multi_runsingle(multi, easy);
    if(result)
      returncode = result;
    easy = easy->next;
  }

/* multi_socket */
      result = multi_runsingle(multi, data->set.one_easy);
```
After:
```c
/* end of multi_runsingle() */
  return result;

/* curl_multi_perform */
  while(easy != &multi->easy) {
    CURLMcode result;
    do
      result = multi_runsingle(multi, easy);
    while (CURLM_CALL_MULTI_PERFORM == result);
    if(result)
      returncode = result;
    easy = easy->next;
  }

/* multi_socket */
      do
        result = multi_runsingle(multi, data->set.one_easy);
      while (CURLM_CALL_MULTI_PERFORM == result);
```

## curl-024 — Arm timers only when they change, can matter, and are not for yourself

### Generic form
Before:
```text
function update_deadline(tree, x, deadline): // called for every chunk of data
    if x.deadline != none:
        tree_remove(tree, x)
    x.deadline = deadline
    if deadline != none:
        tree_insert(tree, x)
```
After:
```text
function update_deadline(tree, x, deadline):
    if x.deadline == deadline:               // usually nothing has changed
        return
    if x.deadline != none:
        tree_remove(tree, x)
    x.deadline = deadline
    if deadline != none:
        tree_insert(tree, x)
// 36-41x when 1 of 50 calls brings a new deadline
// do not set one for the transfer that is running now: it looks at the clock itself before it returns
```

### curl 296b246b9c 2010-09-14 · `lib/connect.c` · `Curl_is_connected`
Signal: a connect-progress check that re-arms the owner's timer on every call, including after the work is already complete and with a zero value that wipes out any other pending deadlines, although the deadline was already set when the phase began
Source: https://github.com/curl/curl/commit/296b246b9c (curl)
Before:
```c
  if(conn->bits.tcpconnect) {
    /* we are connected already! */
    long allow_total = 0;
    if(data->set.timeout)
      allow_total = data->set.timeout;
    Curl_expire(data, allow_total);
    *connected = TRUE;
    return CURLE_OK;
  }

  allow = Curl_timeleft(conn, NULL, TRUE);
  if(allow < 0) {
    failf(data, "Connection time-out");
    return CURLE_OPERATION_TIMEDOUT;
  }

  Curl_expire(data, allow);

  rc = waitconnect(conn, sockfd, 0);
```
After:
```c
  if(conn->bits.tcpconnect) {
    /* we are connected already! */
    *connected = TRUE;
    return CURLE_OK;
  }

  allow = Curl_timeleft(conn, NULL, TRUE);
  if(allow < 0) {
    failf(data, "Connection time-out");
    return CURLE_OPERATION_TIMEDOUT;
  }

  rc = waitconnect(conn, sockfd, 0);
```

### curl cacdc27f52 2014-08-25 · `lib/multi.c` · `Curl_expire_latest`
Signal: periodic "check again in X ms" requests that each insert a new timer entry every time the code runs, even when an earlier pending timer would already wake the task, so repeated calls flood the timer queue
Source: https://github.com/curl/curl/commit/cacdc27f52 (curl)
Before:
```c
/* speedcheck */
      Curl_expire(data, data->set.low_speed_time*1000);
/* threaded resolver poll */
    Curl_expire(conn->data, td->poll_interval);
/* rate limiting */
        timeout_ms = Curl_sleep_time(data->set.max_recv_speed,
                                     data->progress.dlspeed, buffersize);
        Curl_expire(data, timeout_ms);
```
After:
```c
void Curl_expire_latest(struct SessionHandle *data, long milli)
{
  struct timeval *exp = &data->state.expiretime;
  struct timeval set;

  set = Curl_tvnow();
  set.tv_sec += milli/1000;
  set.tv_usec += (milli%1000)*1000;
  /* ... normalize usec ... */

  if(exp->tv_sec || exp->tv_usec) {
    long diff = curlx_tvdiff(set, *exp);
    if(diff > 0)
      /* the new expire time was later than the top time, so just skip this */
      return;
  }
  Curl_expire(data, milli);
}

/* speedcheck */
      Curl_expire_latest(data, data->set.low_speed_time*1000);
/* threaded resolver poll */
    Curl_expire_latest(conn->data, td->poll_interval);
/* rate limiting */
        Curl_expire_latest(data, timeout_ms);
```

## curl-025 — Match timer precision to what the loop can act on

### Generic form
Before:
```text
function wait_time(deadline, now):       // times in us, the wait in ms
    return floor((deadline - now) / 1000)      // 0 for the last 999 us: the loop spins
```
After:
```text
function wait_time(deadlines, now):
    if len(deadlines) == 0:
        return -1                        // no limit
    d = min(deadlines)                   // of the caller and of the library itself
    if d <= now:
        return 0
    return ceil((d - now) / 1000)        // up to 1 ms late, but only one wake-up
// simulated, 200 deadlines, 3 us for a turn: 200 instead of 33875 turns; at most 1.0 ms late
```

### curl eb68aa38e3 2008-05-07 · `lib/multi.c` · `multi_timeout`
Signal: timer deadlines stored in a priority structure keyed by whole seconds, truncating the sub-second part, so expiry checks and "time until next deadline" are only accurate to a second
Source: https://github.com/curl/curl/commit/eb68aa38e3 (curl)
Before:
```c
/* expiring timers */
    struct timeval now = Curl_tvnow();
    int key = now.tv_sec; /* drop the usec part */
    multi->timetree = Curl_splaygetbest(key, multi->timetree, &t);

/* multi_timeout */
    multi->timetree = Curl_splay(0, multi->timetree);
    /* the splay key is a time_t for the expire time */
    *timeout_ms = (multi->timetree->key - now.tv_sec) * 1000 -
      now.tv_usec/1000;
    if(*timeout_ms < 0)
      *timeout_ms = 0;

/* Curl_expire */
    multi->timetree = Curl_splayinsert((int)nowp->tv_sec,
                                       multi->timetree,
                                       &data->state.timenode);
```
After:
```c
/* expiring timers */
    struct timeval now = Curl_tvnow();
    multi->timetree = Curl_splaygetbest(now, multi->timetree, &t);

/* multi_timeout */
    multi->timetree = Curl_splay(tv_zero, multi->timetree);
    if(Curl_splaycomparekeys(multi->timetree->key, now) > 0)
      /* some time left before expiration */
      *timeout_ms = curlx_tvdiff(multi->timetree->key, now);
    else
      /* 0 means immediately */
      *timeout_ms = 0;

/* Curl_expire */
    multi->timetree = Curl_splayinsert(*nowp,
                                       multi->timetree,
                                       &data->state.timenode);
```

### curl ffd08df863 2008-12-19 · `lib/multi.c` · `multi_timeout`
Signal: a "milliseconds until next deadline" calculation from a finer-resolution clock that truncates a still-future sub-millisecond remainder to 0, telling the caller to wake immediately and spin until the deadline actually passes
Source: https://github.com/curl/curl/commit/ffd08df863 (curl)
Before:
```c
    if(Curl_splaycomparekeys(multi->timetree->key, now) > 0)
      /* some time left before expiration */
      *timeout_ms = curlx_tvdiff(multi->timetree->key, now);
    else
      /* 0 means immediately */
      *timeout_ms = 0;
```
After:
```c
    if(Curl_splaycomparekeys(multi->timetree->key, now) > 0) {
      /* some time left before expiration */
      *timeout_ms = curlx_tvdiff(multi->timetree->key, now);
      if(!*timeout_ms)
        /* diff below one millisecond: don't return zero, it may cause
           short bursts of busyloops; return 1 until the time is ripe */
        *timeout_ms=1;
    }
    else
      /* 0 means immediately */
      *timeout_ms = 0;
```

## curl-026 — Report only changes in socket interest, combined per socket

### Generic form
Before:
```text
function before_poll(poller, sockets):
    for s in sockets:                        // tells the kernel everything again in each round
        register(poller, s.fd, s.want)
```
After:
```text
function on_touched(poller, s):              // only sockets that were worked on in this round
    want = 0
    for t in s.transfers:                    // several streams share one connection
        want = want | t.want
    if want != s.registered:                 // s.registered = 0 for a new socket
        register(poller, s.fd, want)
        s.registered = want
// 130-180x with 10 of 1,000 sockets touched and no change, without counting the system calls saved
// set registered to 0 when the socket closes: the next one may get the same number
```

### curl 4c35574bb7 2019-01-08 · `lib/multi.c` · `singlesocket`
Signal: a per-socket registration record that stores the readiness interest of only the last logical user to update it, so when several streams share a socket the event loop is told whatever the most recent one wanted and the entry is removed when any one of them stops using it
Source: https://github.com/curl/curl/commit/4c35574bb7 (curl)
Before:
```c
struct Curl_sh_entry {
  struct Curl_easy *easy;
  int action;  /* what action READ/WRITE this socket waits for */
  curl_socket_t socket;
  void *socketp;
};

    int action = CURL_POLL_NONE;
    /* ... action from this transfer's getsock bits ... */
    if(entry) {
      if(entry->action == action)
        continue;
    }
    else
      entry = sh_addentry(&multi->sockhash, s, data);

    if(multi->socket_cb)
      multi->socket_cb(data, s, action, multi->socket_userp, entry->socketp);
    entry->action = action;

  /* socket no longer used by this transfer */
    if(entry) {
      /* ... pipeline special cases ... */
      if(remove_sock_from_hash) {
        multi->socket_cb(data, s, CURL_POLL_REMOVE, /* ... */);
        sh_delentry(&multi->sockhash, s);
      }
    }
```
After:
```c
struct Curl_sh_entry {
  struct curl_llist list; /* easy handles using this socket */
  unsigned int action;    /* combined action READ/WRITE */
  void *socketp;
  unsigned int users;     /* number of transfers using this */
  unsigned int readers;   /* this many transfers want to read */
  unsigned int writers;   /* this many transfers want to write */
};

    unsigned int action = CURL_POLL_NONE;
    /* ... action from this transfer's getsock bits ... */
    if(sincebefore && (prevaction != action)) {
      if(prevaction & CURL_POLL_IN)  entry->readers--;
      if(prevaction & CURL_POLL_OUT) entry->writers--;
      if(action & CURL_POLL_IN)      entry->readers++;
      if(action & CURL_POLL_OUT)     entry->writers++;
    }
    else if(!sincebefore) {
      entry->users++;
      if(action & CURL_POLL_IN)  entry->readers++;
      if(action & CURL_POLL_OUT) entry->writers++;
      Curl_llist_insert_next(&entry->list, entry->list.tail,
                             data, &data->sh_queue);
    }
    comboaction = (entry->writers? CURL_POLL_OUT : 0) |
      (entry->readers ? CURL_POLL_IN : 0);
    if(entry->action == comboaction)
      continue;
    if(multi->socket_cb)
      multi->socket_cb(data, s, comboaction, multi->socket_userp,
                       entry->socketp);
    entry->action = comboaction;

  /* socket no longer used by this transfer */
    if(entry) {
      entry->users--;
      if(oldactions & CURL_POLL_OUT) entry->writers--;
      if(oldactions & CURL_POLL_IN)  entry->readers--;
      if(!entry->users) {
        multi->socket_cb(data, s, CURL_POLL_REMOVE, /* ... */);
        sh_delentry(&multi->sockhash, s);
      }
      else
        Curl_llist_remove(&entry->list, &data->sh_queue, NULL);
    }
```

## curl-027 — Consume data buffered above the socket before waiting on the socket

### Generic form
Before:
```text
function on_turn(c):
    if poll(c.socket, c.timeout):        // but the rest may lie in the buffer of the TLS library
        m = read_message(c)
        if m != none:
            handle(m)                    // one message per wait
```
After:
```text
function on_turn(c):
    left = c.timeout
    if has_buffered(c):                  // must ask each layer that keeps data
        left = 0                         // look at the socket, but do not wait
    if poll(c.socket, left):
        fill_buffer(c)
    repeat:                              // all complete messages; at most the size of the buffer
        m = read_message(c)              // none if the rest is not complete
        if m == none:
            return
        handle(m)
// simulated, 30 packets with 3 messages each: all 90 handled after 30 waits; the version before
// handled 88, then waited while the last 2 lay in its buffer
```

### curl 779043f7a3 2001-12-03 · `lib/ftp.c` · `Curl_GetFTPResponse`
Signal: a line-oriented response reader that reads a chunk from the socket, stops at the first terminating line, drops any bytes after it, and on the next call blocks in select() on the socket even though the following response may already have been read
Source: https://github.com/curl/curl/commit/779043f7a3 (curl)
Before:
```c
    switch (select (sockfd+1, &readfd, NULL, NULL, &interval)) {
    case -1: /* select() error */
      /* ... */
      break;
    case 0: /* timeout */
      /* ... */
      break;
    default:
      if(CURLE_OK != Curl_read(conn, sockfd, ptr, BUFSIZE-nread, &gotbytes))
        keepon = FALSE;
      /* ... scan lines; on end-of-response line: keepon=FALSE; break;
         remaining bytes in this read are discarded ... */
      break;
    }
```
After:
```c
    if(!ftp->cache)
      switch (select (sockfd+1, &readfd, NULL, NULL, &interval)) {
      case -1: /* ... */ break;
      case 0:  /* ... */ break;
      default:
        error = SELECT_OK;
        break;
      }
    if(SELECT_OK == error) {
      if(ftp->cache) {
        /* data in the "cache": copy that instead of doing an actual read */
        memcpy(ptr, ftp->cache, ftp->cache_size);
        gotbytes = ftp->cache_size;
        free(ftp->cache);
        ftp->cache = NULL;
        ftp->cache_size = 0;
      }
      else if(CURLE_OK != Curl_read(conn, sockfd, ptr,
                                    BUFSIZE-nread, &gotbytes))
        keepon = FALSE;
      /* ... scan lines; on end-of-response line:
             keepon=FALSE; line_start = ptr+1; i++; break; ... */
      if(!keepon && (i != gotbytes)) {
        /* keep the unparsed rest for the next invoke */
        ftp->cache_size = gotbytes - i;
        ftp->cache = (char *)malloc(ftp->cache_size);
        if(ftp->cache)
          memcpy(ftp->cache, line_start, ftp->cache_size);
      }
    }
```

### curl 24726a437e 2023-03-30 · `lib/cf-socket.c` · `cf_socket_recv`
Signal: a socket receive path that issues one recv system call per caller read, so a caller that reads a small header then the body pays two system calls, and a readiness check that looks only at the socket
Source: https://github.com/curl/curl/commit/24726a437e (curl)
Before:
```c
static bool cf_socket_data_pending(struct Curl_cfilter *cf,
                                   const struct Curl_easy *data)
{
  struct cf_socket_ctx *ctx = cf->ctx;
  int readable;
  readable = SOCKET_READABLE(ctx->sock, 0);
  return (readable > 0 && (readable & CURL_CSELECT_IN));
}

static ssize_t cf_socket_recv(/* ... */ char *buf, size_t len, CURLcode *err)
{
  /* ... */
  nread = sread(ctx->sock, buf, len);
  if(-1 == nread) {
    /* ... EWOULDBLOCK -> CURLE_AGAIN, else CURLE_RECV_ERROR ... */
  }
  /* ... */
}
```
After:
```c
#define NW_RECV_CHUNK_SIZE    (64 * 1024)
#define NW_RECV_CHUNKS         1
#define NW_SMALL_READS        (1024)
/* ctx: struct bufq recvbuf; BIT(buffer_recv); */

static bool cf_socket_data_pending(struct Curl_cfilter *cf,
                                   const struct Curl_easy *data)
{
  struct cf_socket_ctx *ctx = cf->ctx;
  int readable;
  if(!Curl_bufq_is_empty(&ctx->recvbuf))
    return TRUE;
  readable = SOCKET_READABLE(ctx->sock, 0);
  return (readable > 0 && (readable & CURL_CSELECT_IN));
}

static ssize_t cf_socket_recv(/* ... */ char *buf, size_t len, CURLcode *err)
{
  /* ... */
  if(ctx->buffer_recv && !Curl_bufq_is_empty(&ctx->recvbuf)) {
    nread = Curl_bufq_read(&ctx->recvbuf, (unsigned char *)buf, len, err);
  }
  else {
    /* "small" reads fill the buffer, large reads go direct */
    if(ctx->buffer_recv && len < NW_SMALL_READS) {
      ssize_t nwritten;
      nwritten = Curl_bufq_slurp(&ctx->recvbuf, nw_in_read, &rctx, err);
      /* ... error / eof handling ... */
      nread = Curl_bufq_read(&ctx->recvbuf, (unsigned char *)buf, len, err);
    }
    else
      nread = nw_in_read(&rctx, (unsigned char *)buf, len, err);
  }
  /* ... */
}
```

## curl-028 — When there is nothing to wait on, sleep sensibly instead of spinning

### Generic form
Before:
```text
while not done(): sleep(100 ms)
```
After:
```text
delay = 2 ms
while not done():
    sleep(delay)
    delay = min(delay * 2, 100 ms)
```

### curl 0feeab7802 2013-06-13 · `lib/easy.c` · `curl_easy_perform`
Signal: an event loop that calls a wait-for-descriptors function which returns instantly when there is nothing to wait on, and immediately loops again, spinning the CPU.
Source: https://github.com/curl/curl/commit/0feeab7802 (curl)
Before:
```c
while(!done && !mcode) {
  int still_running;
  int ret;

  mcode = curl_multi_wait(multi, NULL, 0, 1000, &ret);

  if(mcode == CURLM_OK) {
    if(ret == -1) {
      code = CURLE_RECV_ERROR;
      break;
    }

    mcode = curl_multi_perform(multi, &still_running);
  }
  /* ... */
}
```
After:
```c
int without_fds = 0;  /* consecutive instant returns without fds */
struct timeval before;

while(!done && !mcode) {
  int still_running;
  int ret;

  before = curlx_tvnow();
  mcode = curl_multi_wait(multi, NULL, 0, 1000, &ret);

  if(mcode == CURLM_OK) {
    if(ret == -1) {
      code = CURLE_RECV_ERROR;
      break;
    }
    else if(ret == 0) {
      struct timeval after = curlx_tvnow();
      if(curlx_tvdiff(after, before) <= 10) {
        without_fds++;
        if(without_fds > 2) {
          int sleep_ms = without_fds * 50;
          if(sleep_ms > 1000)
            sleep_ms = 1000;
          Curl_wait_ms(sleep_ms);
        }
      }
      else
        without_fds = 0;
    }
    else
      without_fds = 0;

    mcode = curl_multi_perform(multi, &still_running);
  }
  /* ... */
}
```

### curl 3ef67c6861 2018-06-26 · `lib/easy.c` · `easy_transfer`
Signal: a loop that, when the wait call returns with no descriptors, guesses how long to sleep by counting consecutive instant returns and backing off, instead of asking the scheduler when the next deadline is.
Source: https://github.com/curl/curl/commit/3ef67c6861 (curl)
Before:
```c
struct curltime before;
int without_fds = 0;

while(!done && !mcode) {
  before = Curl_now();
  mcode = curl_multi_wait(multi, NULL, 0, 1000, &rc);

  if(!mcode) {
    if(!rc) {
      struct curltime after = Curl_now();
      if(Curl_timediff(after, before) <= 10) {
        without_fds++;
        if(without_fds > 2) {
          int sleep_ms = without_fds < 10 ? (1 << (without_fds - 1)) : 1000;
          Curl_wait_ms(sleep_ms);
        }
      }
      else
        without_fds = 0;
    }
    else
      without_fds = 0;

    mcode = curl_multi_perform(multi, &still_running);
  }
}
```
After:
```c
while(!done && !mcode) {
  mcode = curl_multi_wait(multi, NULL, 0, 1000, &rc);

  if(!mcode) {
    if(!rc) {
      long sleep_ms;

      curl_multi_timeout(multi, &sleep_ms);
      if(sleep_ms) {
        if(sleep_ms > 1000)
          sleep_ms = 1000;
        Curl_wait_ms((int)sleep_ms);
      }
    }

    mcode = curl_multi_perform(multi, &still_running);
  }
}
```

## curl-030 — Mark tasks dirty instead of faking timers or events

### Generic form
Before:
```text
function wake(loop, id):
    if not loop.armed[id]:
        loop.armed[id] = true
        tree_insert(loop.timers, 0, id)      // a timer that is due at once
function run_ready(loop):
    while tree_min(loop.timers) == 0:
        id = tree_pop(loop.timers)
        loop.armed[id] = false
        run_task(id)
```
After:
```text
function wake(loop, id):                     // no check needed, twice does no harm
    loop.dirty[id >> 5] = loop.dirty[id >> 5] | (1 << (id & 31))
function run_ready(loop):
    for w in 0..len(loop.dirty):
        m = loop.dirty[w]
        loop.dirty[w] = 0                    // tasks woken from here on run in the next round
        while m != 0:
            i = lowest_bit(m)
            m = m & (m - 1)
            run_task(w * 32 + i)
// 45-48x for 200 wake-ups next to 500 real timers
// poll with timeout 0 while a bit is set; never mark a paused task, or the loop spins
```

### curl 24badd29f5 2025-09-02 · `lib/multi.c` · `state_performing`
Signal: a task that has been deliberately parked on a timer (for rate limiting) is still marked as runnable in the "run again now" set, so the scheduler keeps waking it with a zero timeout only for it to find it must wait.
Source: https://github.com/curl/curl/commit/24badd29f5 (curl)
Before:
```c
/* in Curl_multi_pollset(): */
if(!Curl_xfer_is_blocked(data) &&
   (Curl_pollset_want_read(data, ps, data->conn->sock[FIRSTSOCKET]) &&
    Curl_conn_data_pending(data, FIRSTSOCKET)))
  Curl_multi_mark_dirty(data);

/* in state_performing(): */
if(send_timeout_ms || recv_timeout_ms) {
  Curl_ratelimit(data, *nowp);
  multistate(data, MSTATE_RATELIMITING);
  if(send_timeout_ms >= recv_timeout_ms)
    Curl_expire(data, send_timeout_ms, EXPIRE_TOOFAST);
  else
    Curl_expire(data, recv_timeout_ms, EXPIRE_TOOFAST);
  return CURLM_OK;
}
```
After:
```c
/* in Curl_multi_pollset(): */
if(!Curl_xfer_is_blocked(data) && !Curl_xfer_is_too_fast(data) &&
   (Curl_pollset_want_read(data, ps, data->conn->sock[FIRSTSOCKET]) &&
    Curl_conn_data_pending(data, FIRSTSOCKET)))
  Curl_multi_mark_dirty(data);

/* in mspeed_check(), called from state_performing(): */
if(send_wait_ms || recv_wait_ms) {
  if(data->mstate != MSTATE_RATELIMITING) {
    Curl_ratelimit(data, *nowp);
    multistate(data, MSTATE_RATELIMITING);
  }
  Curl_expire(data, CURLMAX(send_wait_ms, recv_wait_ms), EXPIRE_TOOFAST);
  Curl_multi_clear_dirty(data);
  return CURLE_AGAIN;
}

void Curl_multi_clear_dirty(struct Curl_easy *data)
{
  if(data->multi && data->mid != UINT_MAX)
    Curl_uint_bset_remove(&data->multi->dirty, data->mid);
}
```

## curl-031 — When capacity frees up, wake one waiter, not all

### Generic form
Before:
```text
function on_finished(pool):
    pool.active -= 1
    for op in pool.waiting:                  // 1,000 tasks run, 999 go back to sleep
        make_runnable(op)
    clear(pool.waiting)
```
After:
```text
function on_finished(pool):
    pool.active -= 1
    wake_next(pool)
function wake_next(pool):                    // also when a woken task cannot use the slot
    while len(pool.waiting) > 0:
        op = pop_front(pool.waiting)
        if not op.cancelled:
            make_runnable(op)
            return
// simulated, 100 waiting tasks: 86 runs instead of 3,755 for the same work
// a woken task that does not take the slot must call wake_next, or the slot stays empty
```

### curl 85e18a5b9a 2025-07-28 · `lib/multi.c` · `process_pending_handles`
Signal: when one unit of capacity frees up, a loop moves every waiting task from the pending set to the runnable set, so all of them wake and compete for the single slot.
Source: https://github.com/curl/curl/commit/85e18a5b9a (curl)
Before:
```c
static void process_pending_handles(struct Curl_multi *multi)
{
  unsigned int mid;
  if(Curl_uint_bset_first(&multi->pending, &mid)) {
    do {
      struct Curl_easy *data = Curl_multi_get_easy(multi, mid);
      if(data)
        move_pending_to_connect(multi, data);
    }
    while(Curl_uint_bset_next(&multi->pending, mid, &mid));
  }
}
```
After:
```c
static void process_pending_handles(struct Curl_multi *multi)
{
  unsigned int mid;
  if(Curl_uint_bset_first(&multi->pending, &mid)) {
    do {
      struct Curl_easy *data = Curl_multi_get_easy(multi, mid);
      if(data) {
        move_pending_to_connect(multi, data);
        break;
      }
      /* transfer no longer known, should not happen */
      Curl_uint_bset_remove(&multi->pending, mid);
    }
    while(Curl_uint_bset_next(&multi->pending, mid, &mid));
  }
}
```

## curl-039 — Reset logically and skip teardown that frees nothing

### Generic form
Before:
```text
function reset(b):
    b.count = 0
    for i in 0..b.capacity: b.slot[i] = 0
function push(b, v):
    b.slot[b.count] = v
    b.count += 1
```
After:
```text
function reset(b):
    b.count = 0                              // slots at or past count are never read
function push(b, v):
    b.slot[b.count] = v
    b.count += 1
// fill and sum of 4 of 512 slots 4x, 64 of 512 1.8x, all 512 1.06x
// old data stays in memory: clear buffers that held secrets
```

### curl 921a0c22a6 2014-09-08 · `lib/vtls/polarssl.c` · `polarssl_connect_step1`
Signal: a stack string buffer is fully zeroed with memset just to make it an empty string, when only its first byte is ever relied on.
Source: https://github.com/curl/curl/commit/921a0c22a6 (curl)
Before:
```c
char errorbuf[128];
memset(errorbuf, 0, sizeof(errorbuf));
```
After:
```c
char errorbuf[128];
errorbuf[0]=0;
```

## curl-040 — Move maintenance sweeps out of the per-item path

### Generic form
Before:
```text
function insert(cache, e, now):
    remove_expired(cache, now)            // walks the whole list for every insert
    append(cache, e)
function load_all(cache, entries, now):
    for e in entries: insert(cache, e, now)
    remove_expired(cache, now)
```
After:
```text
function insert(cache, e):
    append(cache, e)
function load_all(cache, entries, now):
    for e in entries: insert(cache, e)
    remove_expired(cache, now)            // once after the load
// load of 2,048 entries: 112x; 256: 7.6-7.9x; 16: 1.1x
// a lookup must still check the entry it hits; cap the size if sweeps can be far apart
```

### curl 4073cd83b2 2018-03-30 · `lib/cookie.c` · `Curl_cookie_init`
Signal: a bulk loader calls a per-item insert function that runs a full linear sweep of the whole collection (pruning expired entries) on every insert, making the load quadratic.
Source: https://github.com/curl/curl/commit/4073cd83b2 (curl)
Before:
```c
struct Cookie *Curl_cookie_add(struct Curl_easy *data,
                               struct CookieInfo *c, bool httpheader,
                               char *lineptr, const char *domain,
                               const char *path)
{
  /* ... parse line ... */
  /* at first, remove expired cookies */
  remove_expired(c);
  /* ... insert ... */
}

/* in Curl_cookie_init(): */
while(get_line(line, MAX_COOKIE_LINE, fp)) {
  /* ... */
  Curl_cookie_add(data, c, headerline, lineptr, NULL, NULL);
}
free(line);
```
After:
```c
struct Cookie *Curl_cookie_add(struct Curl_easy *data,
                               struct CookieInfo *c, bool httpheader,
                               bool noexpire, /* if TRUE, skip remove_expired() */
                               char *lineptr, const char *domain,
                               const char *path)
{
  /* ... parse line ... */
  if(!noexpire)
    remove_expired(c);
  /* ... insert ... */
}

/* in Curl_cookie_init(): */
while(get_line(line, MAX_COOKIE_LINE, fp)) {
  /* ... */
  Curl_cookie_add(data, c, headerline, TRUE, lineptr, NULL, NULL);
}
free(line);
remove_expired(c); /* run this once, not on every cookie */
```

## curl-044 — Batch tool invocations and detection work in the build and test pipeline

### curl 1b758b01c1 2011-04-22 · `lib/Makefile.am`
Signal: a build rule that loops over every source file and spawns the same interpreter-based checker process once per file.
Source: https://github.com/curl/curl/commit/1b758b01c1 (curl)
Before:
```
all-local:
	@for i in $(CSOURCES) $(HHEADERS); do @PERL@ $(top_srcdir)/lib/checksrc.pl $(top_srcdir)/lib/$$i; if test $$? != "0"; then exit 1; fi; done
```
After:
```
all-local:
	@@PERL@ $(top_srcdir)/lib/checksrc.pl -D$(top_srcdir)/lib $(CSOURCES) $(HHEADERS)
```

### curl 2100d9fde2 2023-10-05 · `CMake/Platforms/WindowsCache.cmake`
Signal: the build configuration step runs a compile-and-link feature probe for every header, function and type, even on a platform where the answers are fixed and well known, so each run pays seconds per probe
Source: https://github.com/curl/curl/commit/2100d9fde2 (curl)
Before:
```cmake
# CMakeLists.txt: probes run on Windows too
check_include_file_concat("windows.h"      HAVE_WINDOWS_H)
check_include_file_concat("ws2tcpip.h"     HAVE_WS2TCPIP_H)
check_include_file_concat("idn2.h"         HAVE_IDN2_H)
check_symbol_exists(getaddrinfo  "${CURL_INCLUDES}" HAVE_GETADDRINFO)
check_symbol_exists(inet_pton    "${CURL_INCLUDES}" HAVE_INET_PTON)
/* ... */

# WindowsCache.cmake: only a partial set pre-filled
if(MINGW)
  set(HAVE_SNPRINTF 1)
  set(HAVE_UNISTD_H 1)
  set(HAVE_INTTYPES_H 1)
endif()
```
After:
```cmake
# WindowsCache.cmake: known answers pre-filled, probes then skip them
if(MINGW)
  set(HAVE_SNPRINTF 1)
  set(HAVE_UNISTD_H 1)
  set(HAVE_LIBGEN_H 1)
  set(HAVE_STDINT_H 1)
  set(HAVE_STDBOOL_H 1)
  set(HAVE_STRCASECMP 1)
  set(HAVE_GETTIMEOFDAY 1)
  /* ... */
endif()
set(HAVE_SOCKETPAIR 0)
set(HAVE_PIPE 0)
set(HAVE_IF_NAMETOINDEX 0)
set(HAVE_GETPEERNAME 1)
/* ... */

# CMakeLists.txt: OS-version-dependent answers derived once
if(HAVE_WIN32_WINNT STRLESS "0x0600")
  set(HAVE_INET_NTOP 0)
  set(HAVE_INET_PTON 0)
else()
  set(HAVE_INET_NTOP 1)
  set(HAVE_INET_PTON 1)
endif()
# idn2.h only probed when the library was found
if(HAVE_LIBIDN2)
  check_include_file_concat("idn2.h" HAVE_IDN2_H)
endif()
```

## curl-048 — Drop per-node pointers no operation needs; store small indices or tags instead

### Generic form
Before:
```text
function unlink(slot, node):                 // node: {key, value, prev, next, list}, all pointers
    if node.prev == none:
        slot.head = node.next
    else:
        node.prev.next = node.next
    if node.next == none:
        slot.tail = node.prev
    else:
        node.next.prev = node.prev
function remove_expired(slot):
    n = slot.head
    while n != none:
        following = n.next
        if n.value == EXPIRED:
            unlink(slot, n)
        n = following
```
After:
```text
function remove_expired(slot, nodes):        // node: {key, value, next}; next is a 32-bit index, -1 ends
    previous = -1                            // the walk knows its predecessor, so no node stores it
    n = slot.head
    while n != -1:
        following = nodes[n].next
        if nodes[n].value == EXPIRED:
            if previous == -1:
                slot.head = following
            else:
                nodes[previous].next = following
        else:
            previous = n
        n = following
// a walk over nodes of 16 instead of 48 bytes ran 2.2-2.5x faster (1,000 and 200,000 nodes)
// keep the back link where a node is removed by handle, without a walk
```

### curl 069f9d066e 2025-02-16 · `lib/hash.c` · `Curl_hash_pick`
Signal: hash table buckets are generic doubly linked lists with head, tail, destructor and size per bucket, and each entry embeds a node carrying back-pointers to its list and previous node, although lookups only ever walk forward.
Source: https://github.com/curl/curl/commit/069f9d066e (curl)
Before:
```c
struct Curl_llist_node {
  struct Curl_llist *_list;
  void *_ptr;
  struct Curl_llist_node *_prev;
  struct Curl_llist_node *_next;
};
struct Curl_hash_element {
  struct Curl_llist_node list;
  void   *ptr;
  Curl_hash_elem_dtor dtor;
  size_t key_len;
  char   key[1];
};
struct Curl_hash {
  struct Curl_llist *table;  /* one list (head, tail, dtor, size) per slot */
  /* ... */
};

l = FETCH_LIST(h, key, key_len);
for(le = Curl_llist_head(l); le; le = Curl_node_next(le)) {
  struct Curl_hash_element *he = Curl_node_elem(le);
  if(h->comp_func(he->key, he->key_len, key, key_len))
    return he->ptr;
}
```
After:
```c
struct Curl_hash_element {
  struct Curl_hash_element *next;
  void   *ptr;
  Curl_hash_elem_dtor dtor;
  size_t key_len;
  char   key[1];
};
struct Curl_hash {
  struct Curl_hash_element **table;  /* one head pointer per slot */
  /* ... */
};

he = CURL_HASH_SLOT(h, key, key_len);
while(he) {
  if(h->comp_func(he->key, he->key_len, key, key_len))
    return he->ptr;
  he = he->next;
}
```

## curl-049 — Store timestamps as a base plus small integer offsets, or as one absolute deadline

### Generic form
Before:
```text
function count_expired(entries, now):          // {start_sec, start_usec, life_ms}; now is {sec, usec}
    n = 0
    for e in entries:
        age = (now.sec - e.start_sec) * 1000000 + (now.usec - e.start_usec)
        if age >= e.life_ms * 1000: n += 1
    return n
```
After:
```text
function deadline(e):                          // once, when the entry is stored (microseconds)
    return e.start_sec * 1000000 + e.start_usec + e.life_ms * 1000
function count_expired(deadlines, now_usec):
    n = 0
    for d in deadlines:
        if now_usec >= d: n += 1
    return n
// 2.5-2.7x, 3.6-4.4x with AVX-512; use signed 64-bit values
// a lifetime that can change later must be stored as well
```

### curl 2f897694d8 2026-09-02 · `lib/splay.c` · `Curl_timeouts_offset_us`
Signal: a structure stores a full seconds-plus-microseconds timestamp as the base for computing relative offsets, although the sub-second part cancels out in every difference taken from it.
Source: https://github.com/curl/curl/commit/2f897694d8 (curl)
Before:
```c
struct Curl_timeouts {
  struct Curl_tree *tree;
  struct curltime time_base;
};

void Curl_timeouts_init(struct Curl_timeouts *timeouts,
                        const struct curltime *ptime_base)
{
  timeouts->tree = NULL;
  timeouts->time_base = ptime_base ? *ptime_base : curlx_now();
}

timediff_t Curl_timeouts_offset_us(struct Curl_timeouts *timeouts,
                                   const struct curltime *pts)
{
  return curlx_ptimediff_us(pts, &timeouts->time_base);
}
```
After:
```c
struct Curl_timeouts {
  struct Curl_tree *tree;
  time_t time_base_sec;
};

void Curl_timeouts_init(struct Curl_timeouts *timeouts,
                        const struct curltime *ptime_base)
{
  struct curltime time_base = ptime_base ? *ptime_base : curlx_now();
  timeouts->tree = NULL;
  timeouts->time_base_sec = time_base.tv_sec;
}

timediff_t Curl_timeouts_offset_us(struct Curl_timeouts *timeouts,
                                   const struct curltime *pts)
{
  struct curltime time_base;
  time_base.tv_sec = timeouts->time_base_sec;
  time_base.tv_usec = 0;
  return curlx_ptimediff_us(pts, &time_base);
}
```

## curl-050 — Use fixed slot arrays for small closed key spaces

### Generic form
Before:
```text
timers = []                          // {kind, when}, at most one per kind
function set_timer(kind, when):
    for i in 0..len(timers):
        if timers[i].kind == kind:
            timers[i].when = when
            return
    timers.append({kind: kind, when: when})    // may allocate
function earliest():
    m = INF
    for t in timers: m = min(m, t.when)
    return m
```
After:
```text
when_of = array(12, INF)             // one slot per kind; INF means not set
function set_timer(kind, when):
    when_of[kind] = when
function earliest():
    m = INF
    for w in when_of: m = min(m, w)
    return m
// 3.7-4.5x with 12 kinds, against a sorted list with one allocated node per timer
// every instance pays for all kinds, set or not
```

### curl e9fd794a61 2017-05-09 · `lib/multi.c` · `Curl_expire`
Signal: a per-object list of pending timers where every re-arm appends a new node, so timers for the same purpose pile up as duplicates that later fire in vain.
Source: https://github.com/curl/curl/commit/e9fd794a61 (curl)
Before:
```c
struct time_node {
  struct curl_llist_element list;
  struct timeval time;
};

void Curl_expire(struct Curl_easy *data, time_t milli)
{
  /* ... compute 'set' ... */
  if(nowp->tv_sec || nowp->tv_usec) {
    time_t diff = curlx_tvdiff(set, *nowp);
    if(diff > 0) {
      multi_addtimeout(&data->state.timeoutlist, &set);
      return;
    }
    multi_addtimeout(&data->state.timeoutlist, nowp);
    /* ... */
  }
}
```
After:
```c
typedef enum {
  EXPIRE_SPEEDCHECK,
  EXPIRE_H2DATA,
  /* ... */
  EXPIRE_TIMEOUT,
  EXPIRE_CONNECTTIMEOUT,
  EXPIRE_LAST
} expire_id;

struct time_node {
  struct curl_llist_element list;
  struct timeval time;
  expire_id id;
};

static void multi_deltimeout(struct Curl_easy *data, expire_id id)
{
  struct curl_llist_element *e;
  struct curl_llist *timeoutlist = &data->state.timeoutlist;
  for(e = timeoutlist->head; e; e = e->next) {
    struct time_node *node = (struct time_node *)e->ptr;
    if(node->id == id) {
      Curl_llist_remove(timeoutlist, e, NULL);
      return;
    }
  }
}

void Curl_expire(struct Curl_easy *data, time_t milli, expire_id id)
{
  /* ... compute 'set' ... */
  if(nowp->tv_sec || nowp->tv_usec) {
    time_t diff = curlx_tvdiff(set, *nowp);
    /* remove the previous timer first, if there */
    multi_deltimeout(data, id);
    if(diff > 0) {
      multi_addtimeout(data, &set, id);
      return;
    }
    multi_addtimeout(data, nowp, id);
    /* ... */
  }
}
```

## curl-060 — Retain capacity across uses; release on idle only when memory, not CPU, is the constraint

### Generic form
Before:
```text
capacity = 0
for n in result_sizes:
    capacity = last_length            // real capacity is lost
    while capacity < n:
        capacity = capacity == 0 ? 16 : capacity * 2
        reallocs += 1
    last_length = n
```
After:
```text
capacity = 0
for n in result_sizes:                // capacity is kept
    while capacity < n:
        capacity = capacity == 0 ? 16 : capacity * 2
        reallocs += 1
    last_length = n
```

### curl a46944a599 2025-08-08 · `src/tool_cb_wrt.c` · `win_console`
Signal: a per-chunk output routine mallocs a temporary conversion buffer, uses it once and frees it on every call.
Source: https://github.com/curl/curl/commit/a46944a599 (curl)
Before:
```c
wchar_t *wc_buf;
DWORD wc_len, chars_written;

wc_len = (DWORD)MultiByteToWideChar(CP_UTF8, 0, (LPCSTR)rbuf, (int)rlen,
                                    NULL, 0);
wc_buf = (wchar_t*) malloc(wc_len * sizeof(wchar_t));
if(!wc_buf)
  return CURL_WRITEFUNC_ERROR;

wc_len = (DWORD)MultiByteToWideChar(CP_UTF8, 0, (LPCSTR)rbuf, (int)rlen,
                                    wc_buf, (int)wc_len);
if(!WriteConsoleW((HANDLE) fhnd, wc_buf, wc_len, &chars_written, NULL)) {
  free(wc_buf);
  return CURL_WRITEFUNC_ERROR;
}
free(wc_buf);
```
After:
```c
struct termout {
  wchar_t *buf;
  DWORD len;
};  /* lives in the global config for the whole process */

DWORD len = (DWORD)MultiByteToWideChar(CP_UTF8, 0, (LPCSTR)rbuf,
                                       (int)rlen, NULL, 0);
/* grow the buffer if needed */
if(len > global->term.len) {
  wchar_t *buf = (wchar_t *) realloc(global->term.buf,
                                     len * sizeof(wchar_t));
  if(!buf)
    return CURL_WRITEFUNC_ERROR;
  global->term.len = len;
  global->term.buf = buf;
}

len = (DWORD)MultiByteToWideChar(CP_UTF8, 0, (LPCSTR)rbuf, (int)rlen,
                                 global->term.buf, (int)len);
if(!WriteConsoleW((HANDLE) fhnd, global->term.buf,
                  len, &chars_written, NULL))
  return CURL_WRITEFUNC_ERROR;
```

## curl-064 — Stage small writes in a fixed buffer and emit them in runs

### Generic form
Before:
```text
function escape(out, text):          // out is a growable buffer; each append checks its capacity
    for c in text:
        if c == 38: append(out, [38, 97, 109, 112, 59])      // & becomes &amp;
        else: append(out, [c])
```
After:
```text
function escape(out, text):
    buf = array(256, 0); n = 0
    for c in text:
        if n > 251:                  // room for the longest piece, 5 bytes
            append(out, buf[0..n])
            n = 0
        if c == 38:
            copy(buf, n, [38, 97, 109, 112, 59], 0, 5)
            n += 5
        else:
            buf[n] = c
            n += 1
    append(out, buf[0..n])
// 7-11x when pieces are a few bytes each
// send what is staged at every boundary where the reader waits
```

### curl 06e16167d6 2025-11-28 · `lib/memdebug.c` · `curl_dbg_log`
Signal: a logging function formats each line and immediately writes it to the output file with its own fwrite call.
Source: https://github.com/curl/curl/commit/06e16167d6 (curl)
Before:
```c
void curl_dbg_log(const char *format, ...)
{
  char buf[1024];
  int nchars;
  /* ... nchars = vsnprintf(buf, ...) ... */

  if(nchars > 0)
    fwrite(buf, 1, (size_t)nchars, curl_dbg_logfile);
}
```
After:
```c
#define KEEPSIZE 10000
static char membuf[KEEPSIZE];
static size_t memwidx = 0; /* write index */

void curl_dbg_log(const char *format, ...)
{
  char buf[1024];
  size_t nchars;
  /* ... nchars = vsnprintf(buf, ...) ... */

  if(nchars > 0) {
    if(KEEPSIZE - nchars < memwidx) {
      /* flush */
      fwrite(membuf, 1, memwidx, curl_dbg_logfile);
      fflush(curl_dbg_logfile);
      memwidx = 0;
    }
    memcpy(&membuf[memwidx], buf, nchars);
    memwidx += nchars;
  }
}

/* at cleanup: */
if(memwidx)
  fwrite(membuf, 1, memwidx, curl_dbg_logfile);
```

### curl 939de90296 2026-10-27 · `lib/urlapi.c` · `dedotdotify`
Signal: a loop that copies input to a growable output buffer one byte per append call, although special handling only ever triggers at delimiter characters.
Source: https://github.com/curl/curl/commit/939de90296 (curl)
Before:
```c
while(clen && !result) {
  if(ISSLASH(*input)) {
    /* ... handle "/./" and "/../" segments ... */
  }

  result = curlx_dyn_addn(&out, input, 1);
  input++;
  clen--;
}
```
After:
```c
while(clen && !result) {
  const char *next;
  size_t seglen;
  if(ISSLASH(*input)) {
    /* ... handle "/./" and "/../" segments ... */
  }

  next = memchr(input + 1, '/', clen - 1);
  seglen = next ? (size_t)(next - input) : clen;
  result = curlx_dyn_addn(&out, input, seglen);
  input += seglen;
  clen -= seglen;
}
```

## curl-065 — Hold streaming data in a chunked queue with a spare-chunk pool, consumed by cursor

### Generic form
Before:
```text
function push(q, x): q.data.append(x)
function consume(q, n):              // the unread bytes slide to the front every time
    copy(q.data, 0, q.data, n, len(q.data) - n)
    truncate(q.data, len(q.data) - n)
```
After:
```text
CHUNK = 4096                         // q starts as {chunks: [], head: 0, tail: CHUNK, spare: []}
function push(q, x):
    if q.tail == CHUNK:
        if len(q.spare) > 0: q.chunks.append(pop_last(q.spare))
        else: q.chunks.append(array(CHUNK, 0))
        q.tail = 0
    q.chunks[len(q.chunks) - 1][q.tail] = x
    q.tail += 1
function consume(q, n):              // n is at most the number of bytes held
    q.head += n
    while q.head >= CHUNK:
        q.spare.append(pop_first(q.chunks))    // cap the pool in real code
        q.head -= CHUNK
    if len(q.chunks) == 0: q.tail = CHUNK
// 50x with 256 KB waiting, 1.2-1.3x with 2 KB
// a parser that needs contiguous bytes must handle data that crosses a chunk
```

### curl e9e894905c 2011-09-05 · `lib/pingpong.c` · `Curl_pp_vsendf`
Signal: after a partial send, the unsent remainder is memmoved to the front of the buffer so the next send can start at offset zero.
Source: https://github.com/curl/curl/commit/e9e894905c (curl)
Before:
```c
if(bytes_written != (ssize_t)write_len) {
  /* the whole chunk was not sent, store the rest of the data */
  write_len -= bytes_written;
  memmove(s, s + bytes_written, write_len + 1);
  pp->sendthis = s;
  pp->sendsize = pp->sendleft = write_len;
}
else {
  free(s);
  pp->sendthis = NULL;
  pp->sendleft = pp->sendsize = 0;
}
```
After:
```c
if(bytes_written != (ssize_t)write_len) {
  /* the whole chunk was not sent, keep it around and adjust sizes */
  pp->sendthis = s;
  pp->sendsize = write_len;
  pp->sendleft = write_len - bytes_written;
}
else {
  free(s);
  pp->sendthis = NULL;
  pp->sendleft = pp->sendsize = 0;
}
```

## curl-066 — Validate first, allocate later

### Generic form
Before:
```text
function parse(line):
    item = new Item
    c = index_of(line, ":")                  // len(line) when there is none
    item.name = copy(line[0..c])
    item.value = copy(line[min(c + 1, len(line))..len(line)])
    if not acceptable(line, c): return null  // three allocations for nothing
    return item
```
After:
```text
function parse(line):
    c = index_of(line, ":")
    if not acceptable(line, c): return null  // the test reads the line, it needs no copy
    item = new Item
    item.name = copy(line[0..c])
    item.value = copy(line[c + 1..len(line)])
    return item
// 7-11x for a rejected line of 38 bytes, 1.03x for an accepted one
// acceptable() must reject a line without ":", or c + 1 runs past the end
```

### curl f27b8dba73 2023-11-24 · `lib/fopen.c` · `Curl_fopen`
Signal: a function heap-allocates a derived string at entry, then takes an early-return shortcut that never uses it and has to free it again.
Source: https://github.com/curl/curl/commit/f27b8dba73 (curl)
Before:
```c
char *dir;

dir = dirslash(filename);          /* malloc */
if(!dir)
  goto fail;

*fh = fopen(filename, FOPEN_WRITETEXT);
if(!*fh)
  goto fail;
if(fstat(fileno(*fh), &sb) == -1 || !S_ISREG(sb.st_mode)) {
  free(dir);                       /* shortcut: dir never used */
  return CURLE_OK;
}
fclose(*fh);
*fh = NULL;

result = Curl_rand_alnum(data, randbuf, sizeof(randbuf));
if(result)
  goto fail;

tempstore = aprintf("%s%s.tmp", dir, randbuf);
/* ... */
```
After:
```c
char *dir = NULL;

*fh = fopen(filename, FOPEN_WRITETEXT);
if(!*fh)
  goto fail;
if(fstat(fileno(*fh), &sb) == -1 || !S_ISREG(sb.st_mode)) {
  return CURLE_OK;                 /* no allocation happened yet */
}
fclose(*fh);
*fh = NULL;

result = Curl_rand_alnum(data, randbuf, sizeof(randbuf));
if(result)
  goto fail;

dir = dirslash(filename);          /* allocate only when needed */
if(dir) {
  tempstore = aprintf("%s%s.tmp", dir, randbuf);
  free(dir);
}
/* ... */
```

## curl-068 — Borrow an idle or loop-owned scratch buffer instead of dedicating one

### Generic form
Before:
```text
function read_some(c):                   // c: one of many connections, served one at a time
    buffer = c.buffer                    // 16 KB in each connection, idle nearly always
    n = receive(c, buffer)
    handle(c, buffer[0..n])
```
After:
```text
function borrow(loop):
    if loop.buffer_in_use:
        fail("borrowed twice")           // a nested call: give it a buffer of its own
    loop.buffer_in_use = true
    return loop.buffer
function read_some(loop, c):
    buffer = borrow(loop)
    n = receive(c, buffer)
    handle(c, buffer[0..n])              // must copy what it wants to keep
    loop.buffer_in_use = false
// calculated, 10,000 idle connections: 16 KB instead of 160 MB
```

### curl d0688dcbdf 2021-01-19 · `lib/socks.c` · `Curl_SOCKS4`
Signal: a long-lived per-connection struct embeds a private fixed-size scratch array used only during a setup phase, while a larger buffer owned by the same transfer sits allocated but unused during that phase.
Source: https://github.com/curl/curl/commit/d0688dcbdf (curl)
Before:
```c
#define SOCKS_REQUEST_BUFSIZE 600

struct connstate {
  enum connect_t state;
  unsigned char socksreq[SOCKS_REQUEST_BUFSIZE];  /* in every connection */
  ssize_t outstanding;
  unsigned char *outp;
};

CURLproxycode Curl_SOCKS4(...)
{
  unsigned char *socksreq = &conn->cnnct.socksreq[0];
  /* ... */
  if(plen >= sizeof(sx->socksreq) - 8) {
    failf(data, "Too long SOCKS proxy user name, can't use!");
    return CURLPX_LONG_USER;
  }
```
After:
```c
struct connstate {
  enum connect_t state;
  ssize_t outstanding;
  unsigned char *outp;
};

CURLproxycode Curl_SOCKS4(...)
{
  /* download buffer is allocated but idle until the connection is up */
  unsigned char *socksreq = (unsigned char *)data->state.buffer;

  /* make sure that the buffer is at least 600 bytes */
  DEBUGASSERT(READBUFFER_MIN >= 600);
  /* ... */
  if(plen >= (size_t)data->set.buffer_size - 8) {
    failf(data, "Too long SOCKS proxy user name, can't use!");
    return CURLPX_LONG_USER;
  }
```

## curl-070 — Choose initial capacity from measured distributions

### Generic form
Before:
```text
function new_list():
    return {items: array(1), n: 0}
function add(l, x):
    if l.n == len(l.items):
        l.items = resized(l.items, l.n * 2)  // 1, 2, 4, 8: three moves for five items
    l.items[l.n] = x
    l.n += 1
```
After:
```text
function new_list():
    return {items: array(8), n: 0}           // measured: 99% of the lists hold at most 8
function add(l, x):
    if l.n == len(l.items):
        l.items = resized(l.items, l.n + floor(l.n / 2))     // rare, so grow gently
    l.items[l.n] = x
    l.n += 1
// 3.7x for 3 items, 3-4.6x for 8; measure the distribution again when the use changes
```

### curl 2f1dda9691 2026-08-21 · `lib/uint-hashset.h`
Signal: a small growable set starts with an initial capacity below what the common workload fills, so it reallocates early in nearly every run.
Source: https://github.com/curl/curl/commit/2f1dda9691 (curl)
Before:
```c
/* measured: 91% of tests set no more than 4 strings,
 * 99% set no more than 8 */
#define CURL_U8_STRSET_START_BITS   2
#define CURL_U8_STRSET_START_DIM    (1U << CURL_U8_STRSET_START_BITS)
```
After:
```c
/* measured: 91% of tests set no more than 4 strings,
 * 99% set no more than 8 */
#define CURL_U8_STRSET_START_BITS   3
#define CURL_U8_STRSET_START_DIM    (1U << CURL_U8_STRSET_START_BITS)
```

## curl-071 — Pool expensive-to-create resources by destination key and reuse them

### Generic form
Before:
```text
function run(p, dest, options, request):
    c = connect(dest, options)           // name lookup, round trips, handshake: every time
    answer = exchange(c, request)
    close(c)
    return answer
```
After:
```text
function run(p, dest, options, request): // p.idle: key -> idle connections
    key = pool_key(dest, options)        // all that makes two of them differ: user, proxy, TLS
    c = none
    if p.idle[key] != none:
        c = pop(p.idle[key])             // the newest; the others may time out
    if c == none:
        c = connect(dest, options)
    answer = exchange(c, request)
    if not c.reusable:                   // an error, or the peer closes it
        close(c)
        return answer
    if p.idle[key] == none:
        p.idle[key] = []
    append(p.idle[key], c)
    return answer
// counted, 2,000 requests to 20 hosts with 2 users: 139 instead of 2000 connections
// a part that is missing in the key hands out a wrong connection; bound the pool by count and age
```

### curl 9b6545c479 2001-11-01 · `lib/url.c` · `ConnectionExists`
Signal: a lookup over a cache whose keys are unique keeps scanning the remaining entries after finding the matching entry unusable, although no other entry can match.
Source: https://github.com/curl/curl/commit/9b6545c479 (curl)
Before:
```c
for(i = 0; i < data->state.numconnects; i++) {
  struct connectdata *check = data->state.connects[i];
  /* ... compare host, port, protocol; continue if different ... */
  dead = SocketIsDead(check->firstsocket);
  if(dead) {
    infof(data, "Connection %d seems to be dead!\n", i);
    Curl_disconnect(check);
    data->state.connects[i] = NULL;
    continue; /* try another one now */
  }
  *usethis = check;
  return TRUE;
}
return FALSE;
```
After:
```c
for(i = 0; i < data->state.numconnects; i++) {
  struct connectdata *check = data->state.connects[i];
  /* ... compare host, port, protocol; continue if different ... */
  dead = SocketIsDead(check->firstsocket);
  if(dead) {
    infof(data, "Connection %d seems to be dead!\n", i);
    Curl_disconnect(check);
    data->state.connects[i] = NULL;
    /* only one connection is stored per unique key: stop searching */
    return FALSE;
  }
  *usethis = check;
  return TRUE;
}
return FALSE;
```

## curl-073 — Memoize slow lookups with a TTL; check staleness on hit and sweep off the hot path

### Generic form
Before:
```text
function lookup(cache, key, now):
    for [k, e] in copy_entries(cache):       // every lookup pays for the whole cache
        if e.expires <= now: cache.delete(k)
    e = cache.get(key)
    if e == null: return null
    return e.value
```
After:
```text
function lookup(cache, key, now):
    if now >= next_sweep: sweep(cache, now)  // rare: nothing can have expired before
    e = cache.get(key)
    if e == null or e.expires <= now: return null
    return e.value
function sweep(cache, now):
    next_sweep = infinity
    for [k, e] in copy_entries(cache):
        if e.expires <= now: cache.delete(k)
        else: next_sweep = min(next_sweep, e.expires)
// every insert must do: next_sweep = min(next_sweep, e.expires); cap the number of entries too
// 1.6x with 16 entries, 16-18x with 256, 240-260x with 4,096. With one expiry after another
// at every step the sweep runs each time: then sweep at most once per interval
```

### curl 6de7dc5879 2002-01-03 · `lib/hostip.c` · `Curl_resolv`
Signal: every connection setup calls the blocking name resolver directly for the host name, even when the same name was resolved moments earlier.
Source: https://github.com/curl/curl/commit/6de7dc5879 (curl)
Before:
```c
/* CreateConnection() */
if(!conn->hostaddr) {
  conn->hostaddr = Curl_getaddrinfo(data, conn->name, conn->port,
                                    &conn->hostent_buf);
}

/* Curl_disconnect() */
if(conn->hostent_buf)
  Curl_freeaddrinfo(conn->hostent_buf);
```
After:
```c
static curl_hash hostname_cache;

Curl_addrinfo *Curl_resolv(struct SessionHandle *data, char *hostname,
                           int port, char **bufp)
{
  Curl_addrinfo *addr = NULL;
  size_t hostname_len = strlen(hostname) + 1;

  if(curl_hash_find(&hostname_cache, hostname, hostname_len, (void **)&addr))
    return addr;

  addr = Curl_getaddrinfo(data, hostname, port, bufp);
  if(!addr)
    return NULL;

  curl_hash_add(&hostname_cache, hostname, hostname_len, (const void *)addr);
  return addr;
}

/* CreateConnection() */
if(!conn->hostaddr) {
  conn->hostaddr = Curl_resolv(data, conn->name, conn->port,
                               &conn->hostent_buf);
}
```

### curl 92009181af 2006-02-16 · `lib/hostip.c` · `Curl_resolv`
Signal: a time-limited lookup cache returns whatever entry it finds without checking that entry's age, relying only on periodic sweeps, so entries can be served past their lifetime.
Source: https://github.com/curl/curl/commit/92009181af (curl)
Before:
```c
entry_id = create_hostcache_id(hostname, port);
entry_len = strlen(entry_id);

/* See if its already in our dns cache */
dns = Curl_hash_pick(data->hostcache, entry_id, entry_len+1);
free(entry_id);

if(!dns) {
  /* The entry was not in the cache. Resolve it to IP address */
  addr = Curl_getaddrinfo(conn, hostname, port, &wait);
  /* ... */
}
```
After:
```c
static int
remove_entry_if_stale(struct SessionHandle *data, struct Curl_dns_entry *dns)
{
  struct hostcache_prune_data user;
  if(!dns || (data->set.dns_cache_timeout == -1) || !data->hostcache)
    return 0;
  time(&user.now);
  user.cache_timeout = data->set.dns_cache_timeout;
  if(!hostcache_timestamp_remove(&user, dns))   /* check just this entry */
    return 0;
  Curl_hash_clean_with_criterium(data->hostcache, (void *)&user,
                                 hostcache_timestamp_remove);
  return 1;
}

/* Curl_resolv() */
dns = Curl_hash_pick(data->hostcache, entry_id, entry_len+1);
free(entry_id);

if(remove_entry_if_stale(data, dns))
  dns = NULL;

if(!dns) {
  addr = Curl_getaddrinfo(conn, hostname, port, &wait);
  /* ... */
}
```

## curl-074 — Cache handshake results (TLS sessions) and keep the cache honest

### Generic form
Before:
```text
function open_secure(s, peer):
    c = connect(peer)
    full_handshake(c)                    // key exchange and the check of the certificates
    return c
```
After:
```text
function open_secure(s, peer):           // peer includes the port and the TLS settings
    c = connect(peer)
    list = s.tickets[peer]
    while list != none and len(list) > 0:
        t = pop(list)                    // a ticket serves once
        if t.expires <= now():
            continue
        if resume(c, t):
            return c
        s.tickets[peer] = []             // refused: the others of this peer are no better
        break
    full_handshake(c)
    return c
function on_ticket(s, peer, t):          // the server sends new ones after each handshake
    if s.tickets[peer] == none:
        s.tickets[peer] = []
    append(s.tickets[peer], t)
    if len(s.tickets[peer]) > MAX_TICKETS:
        pop_front(s.tickets[peer])
// counted, 400 connections to 4 peers: 4 instead of 400 full handshakes; 20 when the server changes
// its key four times
// a session must not cross over to other checks of the certificate: they belong into the key
```

### curl 3c52c53ddd 2001-08-28 · `lib/ssluse.c` · `Curl_SSLConnect`
Signal: every new secure connection to a peer performs a full handshake from scratch, discarding the session state the previous connection to the same peer negotiated.
Source: https://github.com/curl/curl/commit/3c52c53ddd (curl)
Before:
```c
CURLcode Curl_SSLConnect(struct connectdata *conn)
{
  /* ... create ctx and handle ... */
  SSL_set_fd(conn->ssl.handle, conn->firstsocket);
  err = SSL_connect(conn->ssl.handle);
  /* ... */
  infof(data, "SSL connection using %s\n",
        SSL_get_cipher(conn->ssl.handle));
  /* ... */
}
```
After:
```c
static int Get_SSL_Session(struct connectdata *conn, SSL_SESSION **id)
{
  for(i = 0; i < data->ssl.numsessions; i++) {
    check = &data->ssl.session[i];
    if(!check->sessionid)
      continue;
    if(strequal(conn->name, check->name)) {
      data->ssl.sessionage++;
      check->age = data->ssl.sessionage;
      *id = check->sessionid;
      return FALSE;
    }
  }
  *id = NULL;
  return TRUE;
}

/* Store_SSL_Session(): SSL_get1_session(), take empty slot or evict oldest age */

CURLcode Curl_SSLConnect(struct connectdata *conn)
{
  SSL_SESSION *ssl_sessionid = NULL;
  /* ... */
  if(!conn->bits.reuse) {
    if(!Get_SSL_Session(conn, &ssl_sessionid))
      SSL_set_session(conn->ssl.handle, ssl_sessionid);
  }
  SSL_set_fd(conn->ssl.handle, conn->firstsocket);
  err = SSL_connect(conn->ssl.handle);
  /* ... */
  if(!ssl_sessionid)
    Store_SSL_Session(conn);
}
```

### curl a16cca7680 2009-05-04 · `lib/ssluse.c` · `ossl_connect_step3`
Signal: after a handshake, the session is stored only if none was cached for the peer, so when the server rejects the cached session and issues a new one, the stale entry stays and keeps being offered.
Source: https://github.com/curl/curl/commit/a16cca7680 (curl)
Before:
```c
void *ssl_sessionid = NULL;

if(Curl_ssl_getsessionid(conn, &ssl_sessionid, NULL)) {
  /* not a cached session ID: stash this one in the cache */
  SSL_SESSION *our_ssl_sessionid;
  our_ssl_sessionid = SSL_get1_session(connssl->handle);
  retcode = Curl_ssl_addsessionid(conn, our_ssl_sessionid, 0);
}
```
After:
```c
void *old_ssl_sessionid = NULL;
int incache;
SSL_SESSION *our_ssl_sessionid;

our_ssl_sessionid = SSL_get1_session(connssl->handle);

incache = !(Curl_ssl_getsessionid(conn, &old_ssl_sessionid, NULL));
if(incache) {
  if(old_ssl_sessionid != our_ssl_sessionid) {
    infof(data, "old SSL session ID is stale, removing\n");
    Curl_ssl_delsessionid(conn, old_ssl_sessionid);
    incache = FALSE;
  }
}
if(!incache)
  retcode = Curl_ssl_addsessionid(conn, our_ssl_sessionid, 0);
```

## curl-075 — Validate cached entries optimistically and rate-limit expensive liveness checks

### Generic form
Before:
```text
function take(p, dest):
    for c in copy_of(p.idle):
        if not probe(c):                 // a system call for each connection, on each request
            remove(p.idle, c)
    for c in p.idle:
        if c.dest == dest:
            remove(p.idle, c)
            return c
    return connect(dest)
```
After:
```text
function take(p, dest):
    if now() - p.pruned >= 1000:         // the full round at most once per second
        p.pruned = now()
        for c in copy_of(p.idle):
            if not probe(c):
                remove(p.idle, c)
    for c in copy_of(p.idle):
        if c.dest == dest:
            remove(p.idle, c)
            if not c.closing and probe(c):    // stray input on this one must still be noticed
                return c
    return connect(dest)
function run(p, dest, request):
    c = take(p, dest)
    if send(c, request) or not request.repeatable:
        return c
    c = connect(dest)                    // it died after the probe: once more, on a new one
    send(c, request)
    return c
// counted, 50 idle connections, 200 requests per second: 1.2 instead of 46 probes per request, as
// many new connections (2 and 2)
// what must not be sent twice needs another way out
```

### curl 542055074b 2001-10-31 · `lib/transfer.c` · `Curl_perform`
Signal: a request sent over a reused pooled connection fails outright when the peer has silently closed it, with no recovery path for the stale-connection case.
Source: https://github.com/curl/curl/commit/542055074b (curl)
Before:
```c
do {
  res = Curl_connect(data, &conn, port);
  if(res == CURLE_OK) {
    res = Curl_do(conn);
    if(res == CURLE_OK) {
      /* ... transfer ... */
    }
  }
} while(/* ... */);
```
After:
```c
do {
  res = Curl_connect(data, &conn, port);
  if(res == CURLE_OK) {
    res = Curl_do(conn);

    if((CURLE_WRITE_ERROR == res) && conn->bits.reuse) {
      /* re-used connection seems dead: close it and retry on a new one */
      infof(data, "The re-used connection seems dead, get a new one\n");
      conn->bits.close = TRUE;
      res = Curl_done(conn);
      if(CURLE_OK == res) {
        res = Curl_connect(data, &conn, port);
        if(CURLE_OK == res)
          res = Curl_do(conn);
      }
    }

    if(res == CURLE_OK) {
      /* ... transfer ... */
    }
  }
} while(/* ... */);
```

### curl 01368d395c 2014-08-11 · `lib/url.c` · `create_conn`
Signal: dead pooled connections are detected only incidentally when a lookup happens to visit their bucket, so stale entries accumulate; adding a full sweep on every new request would cost a socket probe per cached entry each time.
Source: https://github.com/curl/curl/commit/01368d395c (curl)
Before:
```c
static CURLcode create_conn(struct SessionHandle *data, ...)
{
  /* ... */
  /* Check the current list of connections to see if we can
     re-use an already existing one */
  reuse = ConnectionExists(data, conn, &conn_temp, &force_reuse);
  /* (ConnectionExists probes SocketIsDead() only on matching-bundle entries) */
}
```
After:
```c
static void prune_dead_connections(struct SessionHandle *data)
{
  struct timeval now = Curl_tvnow();
  long elapsed = Curl_tvdiff(now, data->state.conn_cache->last_cleanup);

  if(elapsed >= 1000L) {
    Curl_conncache_foreach(data->state.conn_cache, data,
                           call_disconnect_if_dead);
    data->state.conn_cache->last_cleanup = now;
  }
}

static CURLcode create_conn(struct SessionHandle *data, ...)
{
  /* ... */
  prune_dead_connections(data);   /* at most once per second */

  reuse = ConnectionExists(data, conn, &conn_temp, &force_reuse);
}
```

### curl 542055074b 2001-10-31 · `lib/transfer.c` · `Curl_perform`
Signal: a request issued on a reused pooled connection fails outright when the first write hits a dead peer, with no retry on a fresh connection
Source: https://github.com/curl/curl/commit/542055074b (curl)
Before:
```c
  do {
    res = Curl_connect(data, &conn, port);
    if(res == CURLE_OK) {
      res = Curl_do(conn);
      if(res == CURLE_OK) {
        res = Transfer(conn);
        /* ... */
      }
    }
  } while(/* ... */);
```
After:
```c
  do {
    res = Curl_connect(data, &conn, port);
    if(res == CURLE_OK) {
      res = Curl_do(conn);
      if((CURLE_WRITE_ERROR == res) && conn->bits.reuse) {
        /* reused connection seems dead: close it and retry once */
        conn->bits.close = TRUE;
        res = Curl_done(conn);
        if(CURLE_OK == res) {
          res = Curl_connect(data, &conn, port);
          if(CURLE_OK == res)
            res = Curl_do(conn);
        }
      }
      if(res == CURLE_OK) {
        res = Transfer(conn);
        /* ... */
      }
    }
  } while(/* ... */);
```

### curl 01368d395c 2014-08-11 · `lib/url.c` · `prune_dead_connections`
Signal: dead pooled connections are only detected when they happen to be inspected as reuse candidates for the same host, so stale entries for other hosts pile up in the pool and hold sockets open
Source: https://github.com/curl/curl/commit/01368d395c (curl)
Before:
```c
/* ConnectionExists: only candidates for this host are checked */
      pipeLen = check->send_pipe->size + check->recv_pipe->size;
      if(!pipeLen && !check->inuse) {
        bool dead = SocketIsDead(check->sock[FIRSTSOCKET]);
        if(dead) {
          Curl_disconnect(check, TRUE);
          continue;
        }
      }

/* create_conn */
  /* ... no pool-wide cleanup ... */
  reuse = ConnectionExists(data, conn, &conn_temp, &force_reuse);
```
After:
```c
static void prune_dead_connections(struct SessionHandle *data)
{
  struct timeval now = Curl_tvnow();
  long elapsed = Curl_tvdiff(now, data->state.conn_cache->last_cleanup);
  if(elapsed >= 1000L) {
    Curl_conncache_foreach(data->state.conn_cache, data,
                           call_disconnect_if_dead);
    data->state.conn_cache->last_cleanup = now;
  }
}

/* ConnectionExists */
      if(disconnect_if_dead(check, data))
        continue;

/* create_conn */
  prune_dead_connections(data);   /* walks whole pool at most once/second */
  reuse = ConnectionExists(data, conn, &conn_temp, &force_reuse);
```

## curl-076 — Shadow remote and OS state; skip commands and system calls that change nothing

### Generic form
Before:
```text
function begin_write(area): set_protection(area, READ_WRITE)
function end_write(area): set_protection(area, READ_EXECUTE)
```
After:
```text
function protect(area, mode):
    if area.mode != mode:
        set_protection(area, mode)    // system call
        area.mode = mode

function begin_write(area): protect(area, READ_WRITE)
function end_write(area): protect(area, READ_EXECUTE)
```

### curl bf51f05a50 2004-11-25 · `lib/ftp.c` · `ftp_cwd_and_create_path`
Signal: each request on a persistent session re-issues the full series of change-directory commands, and re-tries optional commands the server already rejected, without remembering the state left by the previous request.
Source: https://github.com/curl/curl/commit/bf51f05a50 (curl)
Before:
```c
/* ftp_cwd_and_create_path() */
if(conn->bits.reuse && ftp->entrypath) {
  /* go back to the entry dir, then CWD into each path part */
}

/* ftp_use_pasv() */
for(modeoff = (data->set.ftp_use_epsv ? 0 : 1); mode[modeoff]; modeoff++) {
  result = Curl_ftpsendf(conn, "%s", mode[modeoff]);
  /* ... read response ... */
  if(ftpcode == results[modeoff])
    break;
}
```
After:
```c
/* Curl_ftp_done(): remember the directory we are in */
ftp->prevpath = malloc(dlen + 1);
memcpy(ftp->prevpath, conn->path, dlen);
ftp->prevpath[dlen] = 0;

/* ftp_parse_url_path() */
ftp->cwddone = FALSE;
if(dlen && ftp->prevpath) {
  dlen -= ftp->file ? strlen(ftp->file) : 0;
  if((dlen == strlen(ftp->prevpath)) &&
     curl_strnequal(conn->path, ftp->prevpath, dlen))
    ftp->cwddone = TRUE;
}

/* ftp_cwd_and_create_path() */
if(ftp->cwddone)
  return CURLE_OK;

/* ftp_use_pasv() */
for(modeoff = (conn->bits.ftp_use_epsv ? 0 : 1); mode[modeoff]; modeoff++) {
  result = Curl_ftpsendf(conn, "%s", mode[modeoff]);
  /* ... read response ... */
  if(ftpcode == results[modeoff])
    break;
  if(modeoff == 0)
    conn->bits.ftp_use_epsv = FALSE;   /* not supported: don't retry */
}
```

### curl 1ce732e9d6 2007-09-11 · `lib/ftp.c` · `Curl_ftp_done`
Signal: the code that remembers remote state after a request records "unknown" when no state change was made, so the next request issues a redundant command to reach a state it is already in.
Source: https://github.com/curl/curl/commit/1ce732e9d6 (curl)
Before:
```c
size_t flen = ftp->file ? strlen(ftp->file) : 0;
size_t dlen = strlen(path) - flen;
if(dlen && !ftpc->cwdfail) {
  ftpc->prevpath = path;
  if(flen)
    ftpc->prevpath[dlen] = 0;
}
else {
  ftpc->prevpath = NULL;   /* no path: next transfer will CWD again */
  free(path);
}
```
After:
```c
size_t flen = ftp->file ? strlen(ftp->file) : 0;
size_t dlen = strlen(path) - flen;
if(!ftpc->cwdfail) {
  if(dlen) {
    ftpc->prevpath = path;
    if(flen)
      ftpc->prevpath[dlen] = 0;
  }
  else {
    /* we never changed dir */
    ftpc->prevpath = strdup("");
    free(path);
  }
}
else {
  ftpc->prevpath = NULL;
  free(path);
}
```

## curl-078 — Size pools and caches from demand, with headroom and burst tolerance

### Generic form
Before:
```text
function limit(p):
    return p.running                     // falls to 0 when many jobs end in the same moment
function put_back(p, c):
    append(p.idle, c)
    while len(p.idle) > limit(p):
        close(pop_front(p.idle))
```
After:
```text
function limit(p):
    return max(8, p.attached + 5)        // all clients of the pool, also those that are idle now
function put_back(p, c):
    c.since = now()
    append(p.idle, c)                    // so the one idle for longest stands first
    while len(p.idle) > limit(p) and now() - p.idle[0].since >= MIN_IDLE:
        close(pop_front(p.idle))
// counted, 40 clients that all finish in the same moment, 50 rounds: 40 instead of 2000 connections
// opened
// costs sockets on both sides while idle; add a limit in absolute terms
```

### curl 8a2bb9ca24 2026-08-29 · `lib/conncache.c` · `Curl_cpool_conn_now_idle`
Signal: a pool's retention limit is computed as a multiple of the number of currently active consumers, so when many finish at once the limit collapses and idle entries are evicted just before the next wave needs them.
Source: https://github.com/curl/curl/commit/8a2bb9ca24 (curl)
Before:
```c
if(!data->multi->maxconnects) {
  unsigned int running = Curl_multi_xfers_running(data->multi);
  maxconnects = (running <= UINT_MAX / 4) ? running * 4 : UINT_MAX;
}
else {
  maxconnects = data->multi->maxconnects;
}
```
After:
```c
if(!data->multi->maxconnects) {
  uint32_t running = Curl_multi_xfers_running(data->multi);
  running = CURLMAX(running, 128);   /* floor */
  maxconnects = (running <= UINT_MAX / 4) ? running * 4 : UINT_MAX;
}
else {
  maxconnects = data->multi->maxconnects;
}
```

## curl-079 — On a cache hit, skip every step the cached object already embodies

### Generic form
Before:
```text
function start(p, url):
    address = resolve(url.host)          // also when an open connection is waiting
    handler = find_handler(url.scheme)
    c = find_idle(p, url)
    if c == none:
        c = connect(address, handler)
        c.info = describe(c)
    else:
        c.info = describe(c)
    return c
```
After:
```text
function start(p, url):
    c = find_idle(p, url)
    if c != none:
        return c                         // address, handler and info are those of its first use
    c = connect(resolve(url.host), find_handler(url.scheme))
    c.info = describe(c)
    return c
// counted, 300 requests on 3 connections: 9 instead of 900 setup steps
// an address that changed is noticed only when the connection is closed: limit its age
```

### curl 00e4f81446 2002-04-25 · `lib/url.c` · `CreateConnection`
Signal: connection setup resolves the host name unconditionally, even on the path where an already-established connection from the cache is being reused.
Source: https://github.com/curl/curl/commit/00e4f81446 (curl)
Before:
```c
/* Resolve the name of the server or proxy */
if(!data->change.proxy) {
  conn->port = conn->remote_port;
  hostaddr = Curl_resolv(data, conn->name, conn->port);
  /* ... */
}
else {
  hostaddr = Curl_resolv(data, conn->proxyhost, conn->port);
  /* ... */
}
```
After:
```c
/* Resolve the name of the server or proxy */
if(conn->bits.reuse) {
  /* re-used connection, no resolving is necessary */
  hostaddr = NULL;
}
else if(!data->change.proxy) {
  conn->port = conn->remote_port;
  hostaddr = Curl_resolv(data, conn->name, conn->port);
  /* ... */
}
else {
  hostaddr = Curl_resolv(data, conn->proxyhost, conn->port);
  /* ... */
}
```

### curl 35944744f8 2004-12-05 · `lib/ftp.c` · `ftp_use_pasv`
Signal: opening a secondary connection to the same peer resolves the peer's host name again instead of using the address the existing connection already reached.
Source: https://github.com/curl/curl/commit/35944744f8 (curl)
Before:
```c
char newhost[48];
char *newhostp = NULL;
/* ... 229 EPSV response ... */
if(ptr) {
  newport = num;
  /* we should use the same host we already are connected to */
  newhostp = conn->host.name;
}
/* ... */
rc = Curl_resolv(conn, newhostp, newport, &addr);
```
After:
```c
#define NEWHOST_BUFSIZE 48
char newhost[NEWHOST_BUFSIZE];
/* ... 229 EPSV response ... */
if(ptr) {
  newport = num;
  /* We must use the same IP we are already connected to */
  Curl_printable_address(conn->ip_addr, newhost, NEWHOST_BUFSIZE);
}
/* ... */
rc = Curl_resolv(conn, newhost, newport, &addr);   /* numeric, no DNS query */
```

### curl 00e4f81446 2002-04-25 · `lib/url.c` · `CreateConnection`
Signal: a connection setup path that resolves the host name every time, even when the connection object was taken from a pool of already-connected, reused connections.
Source: https://github.com/curl/curl/commit/00e4f81446 (curl)
Before:
```c
/* Resolve the name of the server or proxy */
if(!data->change.proxy) {
  conn->port = conn->remote_port;

  /* Resolve target host right on */
  hostaddr = Curl_resolv(data, conn->name, conn->port);
  /* ... */
}
else {
  /* resolve proxy */
  /* ... */
}
```
After:
```c
/* Resolve the name of the server or proxy */
if(conn->bits.reuse) {
  /* re-used connection, no resolving is necessary */
  hostaddr = NULL;
}
else if(!data->change.proxy) {
  conn->port = conn->remote_port;

  /* Resolve target host right on */
  hostaddr = Curl_resolv(data, conn->name, conn->port);
  /* ... */
}
else {
  /* resolve proxy */
  /* ... */
}
```

### curl feecf63a96 2010-06-08 · `lib/connect.c` · `Curl_updateconninfo`
Signal: a per-request function queries socket peer and local addresses with system calls every time, even when the connection is a reused one whose address info was already collected.
Source: https://github.com/curl/curl/commit/feecf63a96 (curl)
Before:
```c
void Curl_updateconninfo(struct connectdata *conn, curl_socket_t sockfd)
{
  curl_socklen_t len;
  struct Curl_sockaddr_storage ssrem;
  struct Curl_sockaddr_storage ssloc;

  len = sizeof(struct Curl_sockaddr_storage);
  if(getpeername(sockfd, (struct sockaddr*) &ssrem, &len)) {
    /* ... */
    return;
  }
  /* ... getsockname(), address formatting ... */
}
```
After:
```c
void Curl_updateconninfo(struct connectdata *conn, curl_socket_t sockfd)
{
  curl_socklen_t len;
  struct Curl_sockaddr_storage ssrem;
  struct Curl_sockaddr_storage ssloc;

  if(conn->bits.reuse)
    /* reusing same connection */
    return;

  len = sizeof(struct Curl_sockaddr_storage);
  if(getpeername(sockfd, (struct sockaddr*) &ssrem, &len)) {
    /* ... */
    return;
  }
  /* ... getsockname(), address formatting ... */
}
```

## curl-083 — Seed the cache and hard-wire well-known answers

### Generic form
Before:
```text
function resolve(r, name):
    if r.cache[name] == none:
        r.cache[name] = {addresses: ask_server(name), expires: now() + TTL}
    return r.cache[name].addresses
```
After:
```text
function seed(r, name, addresses):       // known from the configuration; its owner updates it
    r.cache[name] = {addresses: addresses, expires: NEVER}
function resolve(r, name):
    if name == "localhost" or ends_with(name, ".localhost"):
        return LOOPBACK                  // fixed by the standard
    e = r.cache[name]
    if e == none or e.expires <= now():
        e = {addresses: ask_server(name), expires: now() + TTL}
        r.cache[name] = e
    return e.addresses
// counted: no question to a server for seeded and fixed names instead of one per name and process
// the after version also lets entries expire, which the before version forgot
```

### curl a4458c7ee3 2024-12-03 · `lib/hostip.c` · `Curl_resolv`
Signal: a name lookup answers a fixed well-known name locally only in some spellings, so an equivalent spelling (here with a trailing dot) still goes to the external resolver.
Source: https://github.com/curl/curl/commit/a4458c7ee3 (curl)
Before:
```c
if(strcasecompare(hostname, "localhost") ||
   tailmatch(hostname, ".localhost"))
  addr = get_localhost(port, hostname);
#ifndef CURL_DISABLE_DOH
else if(allowDOH && data->set.doh && !ipnum)
  addr = Curl_doh(data, hostname, port, &respwait);
#endif
else {
  /* real resolver */
}
```
After:
```c
if(strcasecompare(hostname, "localhost") ||
   strcasecompare(hostname, "localhost.") ||
   tailmatch(hostname, ".localhost") ||
   tailmatch(hostname, ".localhost."))
  addr = get_localhost(port, hostname);
#ifndef CURL_DISABLE_DOH
else if(allowDOH && data->set.doh && !ipnum)
  addr = Curl_doh(data, hostname, port, &respwait);
#endif
else {
  /* real resolver */
}
```

## curl-085 — Cache the iterator position so sequential enumeration is linear

### Generic form
Before:
```text
function next_after(list, name):             // none = give the first; names are unique
    if name is none: return list.head
    e = list.head
    while e is not none and e.name != name: e = e.next
    return e.next if e is not none else none
```
After:
```text
function next_after(list, name):
    if name is none: e = none
    else if list.last is not none and list.last.name == name: e = list.last
    else:
        e = list.head
        while e is not none and e.name != name: e = e.next
        if e is none: return none
    list.last = e.next if e is not none else list.head     // removing an entry must clear list.last
    return list.last
// reading a whole list: 222x with 1,000 entries, 1.7-1.8x with 8
```

### curl a15c4a7f8c 2026-09-09 · `lib/headers.c` · `curl_easy_nextheader`
Signal: an iterator API that returns one item per call rescans the whole list from the head on every call, doing a string compare per entry to recompute a count and index for the returned item, making full enumeration quadratic.
Source: https://github.com/curl/curl/commit/a15c4a7f8c (curl)
Before:
```c
hs = Curl_node_elem(pick);

/* count occurrences of this name and find the index of the selected one */
for(e = Curl_llist_head(&data->state.httphdrs); e; e = Curl_node_next(e)) {
  struct Curl_header_store *check = Curl_node_elem(e);
  if(curl_strequal(hs->name, check->name) &&
     (check->request == request) &&
     (check->type & origin))
    amount++;
  if(e == pick)
    index = amount - 1;
}
copy_header_external(hs, index, amount, pick, &data->state.headerout[1]);
```
After:
```c
/* nextheader_cache_build(): once, collect matching headers, qsort by name,
   and store per-header nh_amount/nh_index; remember origin/request/count */

hs = Curl_node_elem(pick);
count = Curl_llist_count(&data->state.httphdrs);

if(((data->state.nh_count == count) &&
    (data->state.nh_origin == origin) &&
    (data->state.nh_request == request)) ||
   nextheader_cache_build(data, origin, request, count)) {
  amount = hs->nh_amount;
  index = hs->nh_index;
}
else {
  /* fallback: original full scan */
  for(e = Curl_llist_head(&data->state.httphdrs); e; e = Curl_node_next(e)) {
    /* ... same as before ... */
  }
}
copy_header_external(hs, index, amount, pick, &data->state.headerout[1]);
```

## curl-088 — Move data in runs, not one byte at a time

### Generic form
Before:
```text
while src < end:
  b = read_byte(src)
  write_byte(dst, b)
  if b == MARKER: handle_escape()
```
After:
```text
run_start = src
while src < end:
  if peek(src) == MARKER:
    src += 1
    copy_block(dst, run_start, src - run_start)   # run includes the marker
    handle_escape(); run_start = src
  else: src += 1
copy_block(dst, run_start, src - run_start)
```

### curl 48e196426b 2026-09-01 · `lib/escape.c` · `curl_easy_escape`
Signal: a string encode/decode loop handles one byte per iteration, appending each byte through a growable-buffer call even when long stretches need no transformation.
Source: https://github.com/curl/curl/commit/48e196426b (curl)
Before:
```c
/* encode */
curlx_dyn_init(&d, (len * 3) + 1);
while(len--) {
  unsigned char in = (unsigned char)*string++;
  if(ISUNRESERVED(in)) {
    if(curlx_dyn_addn(&d, &in, 1))
      return NULL;
  }
  else {
    unsigned char out[3] = { '%' };
    Curl_hexbyte(&out[1], in);
    if(curlx_dyn_addn(&d, out, 3))
      return NULL;
  }
}
return curlx_dyn_ptr(&d);

/* decode */
while(alloc) {
  unsigned char in = (unsigned char)*string;
  if(('%' == in) && (alloc > 2) &&
     ISXDIGIT(string[1]) && ISXDIGIT(string[2])) {
    in = (curlx_hexval(string[1]) << 4) | curlx_hexval(string[2]);
    string += 3; alloc -= 3;
  }
  else {
    string++; alloc--;
  }
  /* ... reject check ... */
  *ns++ = (char)in;
}
```
After:
```c
/* encode */
encoded = target = curlx_malloc((len * 3) + 1);
while(len--) {
  uint8_t in = (uint8_t)*string++;
  if(!(hextable[in] & 0x80))
    nappend++;                       /* extend the unreserved run */
  else {
    if(nappend) {
      memcpy(target, f, nappend);
      target += nappend;
      nappend = 0;
    }
    f = string;
    target[0] = '%';
    target[1] = Curl_udigits[in >> 4];
    target[2] = Curl_udigits[in & 0x0F];
    target += 3;
  }
}
if(nappend) {
  memcpy(target, f, nappend);
  target += nappend;
}
*target = '\0';

/* decode */
while(alloc) {
  if(*string == '%') {
    /* ... decode %XX via hextable, one output byte ... */
    continue;
  }
  else {
    const char *p = memchr(string + 1, '%', alloc - 1);
    size_t n = p ? (size_t)(p - string) : alloc;
    /* ... reject check over the run ... */
    memcpy(ns, string, n);
    ns += n; string += n; alloc -= n;
  }
}
```

### curl 939de90296 2026-10-27 · `lib/urlapi.c` · `dedotdotify`
Signal: a loop over an input string that appends to a growable output buffer one byte per iteration, even though the special handling only triggers at a delimiter character
Source: https://github.com/curl/curl/commit/939de90296 (curl)
Before:
```c
while(clen && !result) { /* until end of path content */
  if(ISSLASH(*input)) {
    /* ... handle "/./" and "/../" prefixes ... */
  }
  /* move the first path segment to the output buffer */
  result = curlx_dyn_addn(&out, input, 1);
  input++;
  clen--;
}
```
After:
```c
while(clen && !result) { /* until end of path content */
  const char *next;
  size_t seglen;
  if(ISSLASH(*input)) {
    /* ... handle "/./" and "/../" prefixes ... */
  }
  /* move the first path segment to the output buffer */
  next = memchr(input + 1, '/', clen - 1);
  seglen = next ? (size_t)(next - input) : clen;
  result = curlx_dyn_addn(&out, input, seglen);
  input += seglen;
  clen -= seglen;
}
```

## curl-090 — Byte-indexed decode tables that carry validity in spare bits

### Generic form
Before:
```text
function decode(s):                  // hex text; none if any character is not a digit
    out = []
    for i in 0..length(s) div 2:
        hi = digit_by_compares(s[2 * i])       // three range tests; -1 if invalid
        if hi < 0: return none
        lo = digit_by_compares(s[2 * i + 1])
        if lo < 0: return none
        out.append((hi << 4) | lo)
    return out
```
After:
```text
// V = array(256, 0x80), then 0..=15 at '0'-'9', 'a'-'f', 'A'-'F'; index with an unsigned byte
function decode(V, s):
    out = []
    for i in 0..length(s) div 2:
        hi = V[s[2 * i]]
        lo = V[s[2 * i + 1]]
        if ((hi | lo) & 0x80) != 0: return none      // one well-predicted test per output byte
        out.append((hi << 4) | lo)
    return out
// 13x when digits and letters mix unpredictably, 2.6-3x when predicted; base64 the same
// 32 digits with the table evicted: still 1.2-1.6x
```

### curl f1f8acb3b9 2023-01-31 · `lib/escape.c` · `Curl_urldecode`
Signal: a per-escape decode that copies two hex characters into a temporary NUL-terminated string and calls a general string-to-integer parser on it
Source: https://github.com/curl/curl/commit/f1f8acb3b9 (curl)
Before:
```c
while(--alloc > 0) {
  unsigned char in = *string;
  if(('%' == in) && (alloc > 2) &&
     ISXDIGIT(string[1]) && ISXDIGIT(string[2])) {
    char hexstr[3];
    char *ptr;
    hexstr[0] = string[1];
    hexstr[1] = string[2];
    hexstr[2] = 0;
    hex = strtoul(hexstr, &ptr, 16);
    in = curlx_ultouc(hex);
    string += 2;
    alloc -= 2;
  }
  /* ... */
  ns[strindex++] = in;
  string++;
}
```
After:
```c
static const unsigned char hextable[] = {
  0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 0, 0, 0, 0, 0, 0,       /* 0x30 - 0x3f */
  0, 10, 11, 12, 13, 14, 15, 0, 0, 0, 0, 0, 0, 0, 0, 0, /* 0x40 - 0x4f */
  0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0,       /* 0x50 - 0x5f */
  0, 10, 11, 12, 13, 14, 15                             /* 0x60 - 0x66 */
};
#define onehex2dec(x) hextable[x - '0']

while(alloc) {
  unsigned char in = *string;
  if(('%' == in) && (alloc > 2) &&
     ISXDIGIT(string[1]) && ISXDIGIT(string[2])) {
    in = (unsigned char)(onehex2dec(string[1]) << 4) | onehex2dec(string[2]);
    string += 3;
    alloc -= 3;
  }
  else {
    string++;
    alloc--;
  }
  /* ... */
  *ns++ = in;
}
```

### curl 48e196426b 2026-09-01 · `lib/escape.c` · `Curl_urldecode`
Signal: a decoder that tests each escaped byte with separate character-class predicates and then converts each digit with its own helper call, processing every input byte individually
Source: https://github.com/curl/curl/commit/48e196426b (curl)
Before:
```c
while(alloc) {
  unsigned char in = (unsigned char)*string;
  if(('%' == in) && (alloc > 2) &&
     ISXDIGIT(string[1]) && ISXDIGIT(string[2])) {
    in = (unsigned char)((curlx_hexval(string[1]) << 4) |
                         curlx_hexval(string[2]));
    string += 3;
    alloc -= 3;
  }
  else {
    string++;
    alloc--;
  }
  /* ... reject check per byte ... */
  *ns++ = (char)in;
}
```
After:
```c
#define NOPE 0xff
#define _OK_ 0x1f
static const unsigned char hextable[256] = {
  /* ... */
  0,    1,    2,    3,    4,    5,    6,    7,    /* 30 */
  8,    9,    NOPE, NOPE, NOPE, NOPE, NOPE, NOPE, /* 38 */
  NOPE, 0x0a, 0x0b, 0x0c, 0x0d, 0x0e, 0x0f, _OK_, /* 40 */
  /* ... every other byte is NOPE or _OK_ ... */
};

while(alloc) {
  if(*string == '%') {
    if(alloc > 2) {
      uint8_t h1 = hextable[(uint8_t)string[1]];
      uint8_t h2 = hextable[(uint8_t)string[2]];
      if(!((h1 | h2) & 0xf0)) {
        uint8_t in = (uint8_t)((h1 << 4) | h2);
        string += 3;
        alloc -= 3;
        /* ... reject check ... */
        *ns++ = (char)in;
        continue;
      }
    }
    /* ... literal '%' ... */
  }
  else {
    const char *p = memchr(string + 1, '%', alloc - 1);
    size_t n = p ? (size_t)(p - string) : alloc;
    memcpy(ns, string, n);
    ns += n;
    string += n;
    alloc -= n;
  }
}
```

## curl-091 — Branch-light digit loops: one table, combined bounds, hoisted overflow checks

### Generic form
Before:
```text
function parse(s, base):             // unsigned 64-bit; none on overflow
    v = 0
    for c in s:
        d = digit_by_compares(c)     // a letter or digit value, or 99
        if d >= base: break
        if v > (MAX64 - d) div base: return none     // a division per digit
        v = v * base + d
    return v
```
After:
```text
// D = array(256, 99), then the value of each digit and letter
function parse(D, s, base):
    safe = (MAX64 - (base - 1)) div base       // once: no digit can overflow up to here
    v = 0
    for c in s:
        d = D[c]
        if d >= base: break
        if v > safe and v > (MAX64 - d) div base: return none  // exact test only near the limit
        v = v * base + d
    return v
// 2.2-3.9x for a base known at run time
// for a fixed base 10 the limit alone gave 1.0-1.3x
```

### curl ad700a0917 2025-02-17 · `lib/strparse.c` · `str_num_base`
Signal: an integer-parsing loop that, for each digit, evaluates a chain of base-dependent character-class tests, converts the digit through a conditional macro with a case-fold call, and performs both a division-based overflow check against the type maximum and a separate comparison against the caller's limit
Source: https://github.com/curl/curl/commit/ad700a0917 (curl)
Before:
```c
#define HEXDIGIT2NUM(x) \
  (((x) > '9') ? Curl_raw_tolower(x) - 'a' + 10 : x - '0')
#define valid_digit(digit, base) \
  (((base == 10) && ISDIGIT(digit)) || \
   ((base == 16) && ISXDIGIT(digit)) || \
   ((base == 8) && ISODIGIT(digit)))
#define num_digit(digit, base) \
  ((base != 16) ? digit - '0' : HEXDIGIT2NUM(digit))

if(!valid_digit(**linep, base))
  return STRE_NO_NUM;
do {
  int n = num_digit(**linep, base);
  if(num > ((CURL_OFF_T_MAX - n) / base))
    return STRE_OVERFLOW;
  num = num * base + n;
  if(num > max)
    return STRE_BIG;
  (*linep)++;
} while(valid_digit(**linep, base));
*nump = num;
```
After:
```c
#define valid_digit(x,m) \
  (((x) >= '0') && ((x) <= m) && hexasciitable[(x)-'0'])

static const unsigned char hexasciitable[] = {
  16, 1, 2, 3, 4, 5, 6, 7, 8, 9, /* 0x30: 0 - 9 (16 so '0' is non-zero) */
  0, 0, 0, 0, 0, 0, 0,
  10, 11, 12, 13, 14, 15,       /* 0x41: A - F */
  /* ... zeros ... */
  10, 11, 12, 13, 14, 15        /* 0x61: a - f */
};
const char *p = *linep;
int m = (base == 10) ? '9' : (base == 16) ? 'f' : '7';

if(!valid_digit(*p, m))
  return STRE_NO_NUM;
if(max < base) {
  do {
    int n = hexasciitable[*p++ - '0'] & 0x0f;
    num = num * base + n;
    if(num > max)
      return STRE_OVERFLOW;
  } while(valid_digit(*p, m));
}
else {
  do {
    int n = hexasciitable[*p++ - '0'] & 0x0f;
    if(num > ((max - n) / base))
      return STRE_OVERFLOW;
    num = num * base + n;
  } while(valid_digit(*p, m));
}
*nump = num;
*linep = p;
```

## curl-092 — Prefer integer and shift arithmetic over floating point and division

### Generic form
Before:
```text
function average(samples):
    e = 0.0
    for x in samples: e = e * 0.875 + x * 0.125       // floating point, 1/8 weight
    return floor(e)
```
After:
```text
function average(samples):                   // samples below 2^28 with 32-bit integers
    e = 0                                    // holds eight times the average
    for x in samples: e = e - (e >> 3) + x
    return e >> 3
// 2.0x for the moving average, 6.6-8.2x for taking 3/4 of a value with a multiply and a shift
// a rate (bytes * 1000000 / microseconds) lost to doubles with wide vectors: 0.6x, 1.3x without them
```

### curl caf7854a3c 2004-05-05 · `lib/progress.c` · `Curl_pgrsUpdate`
Signal: a periodic rate computation that converts a millisecond interval to floating point and divides a byte count by it on every update, even when the values fit comfortably in integer arithmetic
Source: https://github.com/curl/curl/commit/caf7854a3c (curl)
Before:
```c
/* Calculate the average speed the last 'countindex' seconds */
data->progress.current_speed = (curl_off_t)
  (data->progress.speeder[nowindex]-
   data->progress.speeder[checkindex])/((double)span_ms/1000);
```
After:
```c
{
  curl_off_t amount = data->progress.speeder[nowindex]-
    data->progress.speeder[checkindex];

  if(amount > 0xffffffff/1000)
    /* too big to multiply by 1000 in 32 bits, use double math */
    data->progress.current_speed = (curl_off_t)
      (amount/(span_ms/1000.0));
  else
    data->progress.current_speed = amount*1000/span_ms;
}
```

## curl-095 — Strip redundant branches from comparison loops; try the exact match first

### Generic form
Before:
```text
function same(a, b):                 // byte strings, ASCII case ignored
    if length(a) != length(b): return false
    for i in 0..length(a):
        if lower(a[i]) != lower(b[i]): return false
    return true
```
After:
```text
function same(a, b):
    if a == b: return true           // library compare, many bytes at a time
    if length(a) != length(b): return false
    for i in 0..length(a):
        if lower(a[i]) != lower(b[i]): return false
    return true
// 2x at 8 equal bytes, 12x at 64
// costs up to 7% when strings differ only in case
```

### curl 9ebcfe9dff 2002-04-12 · `lib/hash.c` · `_hash_key_compare`
Signal: a hash-table key comparison that dispatches on a key-type tag stored in each entry and then compares strings over the shorter of the two lengths, without first rejecting keys of different length
Source: https://github.com/curl/curl/commit/9ebcfe9dff (curl)
Before:
```c
#define MIN(a, b) (a > b ? b : a)

static int
curl_hash_key_compare(curl_hash_key *key1, curl_hash_key *key2)
{
  if (key1->type == CURL_HASH_KEY_IS_NUM) {
    if (key2->type == CURL_HASH_KEY_IS_STRING)
      return 0;
    if (key1->value.num == key2->value.num)
      return 1;
  } else {
    if (key2->type == CURL_HASH_KEY_IS_NUM)
      return 0;
    if (memcmp(key1->value.str.val, key2->value.str.val,
               MIN(key1->value.str.len, key2->value.str.len)) == 0)
      return 1;
  }
  return 0;
}
```
After:
```c
static int
_hash_key_compare (char *key1, size_t key1_len, char *key2, size_t key2_len)
{
  if (key1_len == key2_len &&
      *key1 == *key2 &&
      memcmp(key1, key2, key1_len) == 0) {
    return 1;
  }
  return 0;
}
```

### curl b2ea1bfcd6 2015-04-28 · `lib/hash.c` · `Curl_str_key_compare`
Signal: an equality test that checks lengths, then separately compares the first byte, then calls a block compare that would also cover that first byte
Source: https://github.com/curl/curl/commit/b2ea1bfcd6 (curl)
Before:
```c
size_t Curl_str_key_compare(void*k1, size_t key1_len, void*k2, size_t key2_len)
{
  char *key1 = (char *)k1;
  char *key2 = (char *)k2;

  if(key1_len == key2_len &&
      *key1 == *key2 &&
      memcmp(key1, key2, key1_len) == 0) {
    return 1;
  }
  return 0;
}
```
After:
```c
size_t Curl_str_key_compare(void *k1, size_t key1_len,
                            void *k2, size_t key2_len)
{
  if((key1_len == key2_len) && !memcmp(k1, k2, key1_len))
    return 1;
  return 0;
}
```

## curl-097 — Parse a format once into segments, and stop as soon as the sink is full

### Generic form
Before:
```text
function format(f, args, room):              // f is a list of characters, "%" marks one number
    out = []
    full = false
    k = 0
    for c in f:
        piece = [c]
        if c == "%":
            piece = digits(args[k])
            k += 1
        for d in piece:                      // the sink is asked for every character
            if len(out) < room: out.append(d)
            else: full = true
    return [out, not full]
```
After:
```text
function format(f, args, room):
    segments = []                            // literal text before each "%"
    start = 0
    for i in 0..len(f):
        if f[i] == "%":
            segments.append([start, i])
            start = i + 1
    segments.append([start, len(f)])
    out = []
    for k in 0..len(segments):
        a, b = segments[k]
        left = room - len(out)
        out.extend(f[a..min(b, a + left)])   // one block copy
        if b - a > left: return [out, false]
        if k + 1 < len(segments):
            d = digits(args[k])
            left = room - len(out)
            out.extend(d[0..min(len(d), left)])
            if len(d) > left: return [out, false]
    return [out, true]
// 2.1-2.2x when the sink fills after 20 bytes of 110, 1.05-1.08x when all of it fits
// 0.95x when the format is almost all numbers and has no literal text
```

### curl 1d7ce36791 2004-05-12 · `lib/mprintf.c` · `dprintf_formatf`
Signal: a formatting routine that emits output one character at a time through a callback and, when the callback reports the sink is full, merely stops counting but keeps formatting and calling it for the rest of the input
Source: https://github.com/curl/curl/commit/1d7ce36791 (curl)
Before:
```c
#define OUTCHAR(x) done+=(stream(x, (FILE *)data)==-1?0:1)

/* in the formatting loop */
if (*f != '%') {
  do {
    OUTCHAR(*f);
  } while(*++f && ('%' != *f));
  continue;
}
```
After:
```c
#define OUTCHAR(x) \
  do{ \
    if(stream((unsigned char)(x), (FILE *)data) != -1) \
      done++; \
    else \
     return done; /* return immediately on failure */ \
  } while(0)

/* in the formatting loop */
if (*f != '%') {
  do {
    OUTCHAR(*f);
  } while(*++f && ('%' != *f));
  continue;
}
```

## curl-098 — Reset by count, and clear only bytes that will be read

### Generic form
Before:
```text
function reuse(slots, values):
    for i in 0..len(slots): slots[i] = 0     // empty the container by rewriting it
    for i in 0..len(values): slots[i] = values[i]
    s = 0
    for i in 0..len(values): s += slots[i]
    return s
```
After:
```text
function reuse(slots, values):
    count = 0                                // slots at and after count are never read
    for v in values:
        slots[count] = v
        count += 1
    s = 0
    for i in 0..count: s += slots[i]
    return s
// 7.3-8.3x with 8 of 1,024 slots used, 1.6-2.1x with 4 of 64, 1.4x with all in use
// old contents stay in memory: wipe the slots when they held secrets
```

### curl 8bd7197a8f 2007-05-26 · `lib/select.c` · `Curl_select`
Signal: a zero-initializing allocation for an array whose used entries are all assigned afterwards, followed by a fill loop that keeps scanning all candidates after the known number of entries has been filled
Source: https://github.com/curl/curl/commit/8bd7197a8f (curl)
Before:
```c
poll_fds = calloc((size_t)poll_nfds, sizeof(struct pollfd));
/* ... */
ix = 0;
fd = nfds;
while (fd--) {
  poll_fds[ix].events = 0;
  if (fds_read && (0 != FD_ISSET(fd, fds_read)))
    poll_fds[ix].events |= (POLLRDNORM|POLLIN);
  if (fds_write && (0 != FD_ISSET(fd, fds_write)))
    poll_fds[ix].events |= (POLLWRNORM|POLLOUT);
  if (fds_excep && (0 != FD_ISSET(fd, fds_excep)))
    poll_fds[ix].events |= (POLLRDBAND|POLLPRI);
  if (poll_fds[ix].events) {
    poll_fds[ix].fd = fd;
    poll_fds[ix].revents = 0;
    ix++;
  }
}
```
After:
```c
poll_fds = malloc(poll_nfds * sizeof(struct pollfd));
/* ... */
ix = 0;
fd = nfds;
while (fd--) {
  events = 0;
  if (fds_read && (0 != FD_ISSET(fd, fds_read)))
    events |= (POLLRDNORM|POLLIN);
  if (fds_write && (0 != FD_ISSET(fd, fds_write)))
    events |= (POLLWRNORM|POLLOUT);
  if (fds_excep && (0 != FD_ISSET(fd, fds_excep)))
    events |= (POLLRDBAND|POLLPRI);
  if (events) {
    poll_fds[ix].events = events;
    poll_fds[ix].fd = fd;
    poll_fds[ix].revents = 0;
    ix++;
    if(ix == poll_nfds)
      break; /* all interesting descriptors found */
  }
}
```

## curl-100 — Strip intermediate structs and wrapper layers from hot conversions

### Generic form
Before:
```text
function to_epoch(sec, min, hour, day, month, year):
    t = {sec: sec, min: min, hour: hour, day: day, month: month, year: year}
    return struct_to_epoch(t)
function struct_to_epoch(t):                 // general entry: any month number is allowed
    m = t.month; y = t.year
    if m < 0:
        a = floor((11 - m) / 12)
        y -= a
        m += 12 * a
    else if m >= 12:
        y += floor(m / 12)
        m = m % 12
    return ((days(y, m, t.day) * 24 + t.hour) * 60 + t.min) * 60 + t.sec
```
After:
```text
// the parser already guarantees 0 <= month < 12: assert it in debug builds
function to_epoch(sec, min, hour, day, month, year):
    return ((days(year, month, day) * 24 + hour) * 60 + min) * 60 + sec
// 1.2x per conversion; the day count itself costs the rest
// only for callers that keep the guarantee. External input still needs the general entry
```

### curl 46133aa536 2016-10-08 · `lib/file.c` · `file_connect`
Signal: internal code calling a public compatibility wrapper that narrows sizes to int and collapses detailed error codes to NULL, when an internal routine with size_t lengths and a status result is available
Source: https://github.com/curl/curl/commit/46133aa536 (curl)
Before:
```c
/* public wrapper */
char *curl_easy_unescape(struct Curl_easy *data, const char *string,
                         int length, int *olen)
{
  char *str = NULL;
  if(length >= 0) {
    size_t outputlen;
    CURLcode res = Curl_urldecode(data, string, length, &str, &outputlen,
                                  FALSE);
    if(res)
      return NULL;
    if(olen) {
      if(outputlen <= (size_t) INT_MAX)
        *olen = curlx_uztosi(outputlen);
      else
        Curl_safefree(str);
    }
  }
  return str;
}

/* internal caller */
int real_path_len;
real_path = curl_easy_unescape(data, data->state.path, 0, &real_path_len);
if(!real_path)
  return CURLE_OUT_OF_MEMORY;
```
After:
```c
/* internal caller */
size_t real_path_len;
CURLcode result = Curl_urldecode(data, data->state.path, 0, &real_path,
                                 &real_path_len, FALSE);
if(result)
  return result;
```

## curl-101 — Write byte assembly in a form the compiler turns into one instruction

### curl dda418266c 2019-09-13 · `lib/doh.c` · `get32bit`
Signal: a big-endian 32-bit read written as shifts of base[index], base[index+1], base[index+2], base[index+3] on signed-promoted bytes, a form compilers do not recognise as a single byte-swapping load
Source: https://github.com/curl/curl/commit/dda418266c (curl)
Before:
```c
static unsigned int get32bit(unsigned char *doh, int index)
{
  return (doh[index] << 24) | (doh[index + 1] << 16) |
    (doh[index + 2] << 8) | doh[index + 3];
}
```
After:
```c
static unsigned int get32bit(unsigned char *doh, int index)
{
  /* incrementing the pointer first lets gcc and clang emit bswap */
  doh += index;
  return ( (unsigned)doh[0] << 24) | (doh[1] << 16) |(doh[2] << 8) | doh[3];
}
```

## curl-102 — Call the platform's modern primitive for CPU-heavy work

### curl dd0b6809e8 2026-11-17 · `lib/md5.c` · `my_md5_init`
Signal: hashing implemented through a legacy, deprecated operating-system crypto API that requires acquiring a provider context per hash and querying the digest length before fetching it
Source: https://github.com/curl/curl/commit/dd0b6809e8 (curl)
Before:
```c
#include <wincrypt.h>
struct md5_ctx {
  HCRYPTPROV hCryptProv;
  HCRYPTHASH hHash;
};

static CURLcode my_md5_init(void *pctx)
{
  struct md5_ctx *ctx = pctx;
  if(!CryptAcquireContext(&ctx->hCryptProv, NULL, NULL, PROV_RSA_FULL,
                          CRYPT_VERIFYCONTEXT | CRYPT_SILENT))
    return CURLE_OUT_OF_MEMORY;
  if(!CryptCreateHash(ctx->hCryptProv, CALG_MD5, 0, 0, &ctx->hHash)) {
    /* ... */
  }
  return CURLE_OK;
}
/* update: CryptHashData(ctx->hHash, bytes, ilen, 0) */
/* final:  CryptGetHashParam(... HP_HASHVAL, NULL, &length ...) then
           CryptGetHashParam(... HP_HASHVAL, digest, &length ...) */
```
After:
```c
#include <bcrypt.h>
struct md5_ctx {
  BCRYPT_ALG_HANDLE hAlg;
  BCRYPT_HASH_HANDLE hHash;
};

static CURLcode my_md5_init(void *pctx)
{
  struct md5_ctx *ctx = pctx;
  ctx->hAlg = ctx->hHash = NULL;
  if(!BCRYPT_SUCCESS(BCryptOpenAlgorithmProvider(&ctx->hAlg,
                                                 BCRYPT_MD5_ALGORITHM,
                                                 NULL, 0)))
    return CURLE_FAILED_INIT;
  if(!BCRYPT_SUCCESS(BCryptCreateHash(ctx->hAlg, &ctx->hHash,
                                      NULL, 0, NULL, 0, 0))) {
    /* ... */
  }
  return CURLE_OK;
}
/* update: BCryptHashData(ctx->hHash, bytes, ilen, 0) */
/* final:  BCryptFinishHash(ctx->hHash, digest, CURL_MD5_DIGEST_LEN, 0) */
```

## curl-105 — Do check, modify and clean-up in one critical section

### Generic form
Before:
```text
function acquire(pool, key, now):
    lock(pool.mutex)
    c = get(pool.items, key)
    unlock(pool.mutex)
    if c == none:
        return none
    lock(pool.mutex)                         // c may be gone or taken by now
    stale = c.expires <= now
    unlock(pool.mutex)
    lock(pool.mutex)
    if stale:
        remove(pool.items, key)
    else:
        c.users += 1
    unlock(pool.mutex)
    if stale:
        close(c)
        return none
    return c
```
After:
```text
function acquire(pool, key, now):
    dead = none
    lock(pool.mutex)
    c = get(pool.items, key)
    if c != none:
        if c.expires <= now:
            remove(pool.items, key)
            dead = c
            c = none
        else:
            c.users += 1
    unlock(pool.mutex)
    if dead != none:
        close(dead)                          // slow work stays outside
    return c
// 1.7-1.9x with one thread, 2.8x with four; it also closes the gaps between the three locks
// differs: with the gaps, two threads could both find c stale and close it twice
```

## curl-109 — Export only the public API and give internals internal linkage

### Generic form
Before:
```text
cc -shared -fPIC a.c b.c -o lib.so
# every global function is exported and may be replaced
```
After:
```text
# in the public header or source files:
#   EXPORT int api_call(...);
# where EXPORT marks default visibility
cc -shared -fPIC -fvisibility=hidden a.c b.c -o lib.so
nm -D lib.so                          # lists only the public calls
```

### curl 5d4e5593d5 2011-06-03 · `lib/http.c` · `copy_header_value`
Signal: helper functions used only within one source file but declared in a shared header with external linkage
Source: https://github.com/curl/curl/commit/5d4e5593d5 (curl)
Before:
```c
/* http.h */
char *Curl_copy_header_value(const char *h);
int Curl_http_should_fail(struct connectdata *conn);

/* http.c */
char *Curl_copy_header_value(const char *h)
{
  /* ... */
}
int Curl_http_should_fail(struct connectdata *conn)
{
  /* ... */
}
```
After:
```c
/* http.h: declarations removed */

/* http.c */
static int http_should_fail(struct connectdata *conn);

static char *copy_header_value(const char *h)
{
  /* ... */
}
static int http_should_fail(struct connectdata *conn)
{
  /* ... */
}
```

## curl-110 — Compile out diagnostic strings and the work that only feeds them

### Generic form
Before:
```text
log(ctx, format, args):
  if not ctx.logging: return
  ...
log(ctx, "bad size %d", compute_size(x))   // still computed
```
After:
```text
if BUILD_LOGGING:
  log(ctx, format, args) = real implementation
else:
  macro log(...) = nothing        // arguments vanish
  default_callback = null
// arguments must have no side effects
```

### curl 710e370c34 2004-11-11 · `lib/sendf.h` · `curl_easy_strerror`
Signal: verbose logging calls and large error-message switch tables compiled into every build, with no option to drop the strings and argument evaluation in minimal builds
Source: https://github.com/curl/curl/commit/710e370c34 (curl)
Before:
```c
/* sendf.h */
#define infof Curl_infof

/* strerror.c */
const char *
curl_easy_strerror(CURLcode error)
{
  switch (error) {
  case CURLE_OK:
    return "no error";
  /* ... one case and message per error code ... */
  }
  return "unknown error";
}
```
After:
```c
/* sendf.h */
#if defined(CURL_DISABLE_VERBOSE_STRINGS)
#if defined(__GNUC__)
#define infof(...) /*ignore*/
#else
#define infof (void)
#endif
#else
#define infof Curl_infof
#endif

/* strerror.c */
const char *
curl_easy_strerror(CURLcode error)
{
#ifndef CURL_DISABLE_VERBOSE_STRINGS
  switch (error) {
  case CURLE_OK:
    return "no error";
  /* ... one case and message per error code ... */
  }
  return "unknown error";
#else
  if (error == CURLE_OK)
    return "no error";
  else
    return "error";
#endif
}
```

## curl-111 — Make disabled features remove their fields, table entries and slots too

### curl e26c362544 2024-02-09 · `lib/urldata.h`
Signal: a per-handle settings struct that embeds a large object for an optional feature unconditionally, so it is present even in builds where that feature is compiled out
Source: https://github.com/curl/curl/commit/e26c362544 (curl)
Before:
```c
struct UserDefined {
  /* ... */
  struct curl_httppost *httppost;  /* linked list of old POST data */
  curl_mimepart mimepost;  /* MIME/POST data. */
  /* ... */
};

struct UrlState {
  /* ... */
  curl_mimepart *mimepost;
  curl_mimepart *formp; /* storage for old API form-posting */
  /* ... */
};
```
After:
```c
struct UserDefined {
  /* ... */
  struct curl_httppost *httppost;  /* linked list of old POST data */
#if !defined(CURL_DISABLE_MIME) || !defined(CURL_DISABLE_FORM_API)
  curl_mimepart mimepost;  /* MIME/POST data. */
#endif
  /* ... */
};

struct UrlState {
  /* ... */
  curl_mimepart *mimepost;
#ifndef CURL_DISABLE_FORM_API
  curl_mimepart *formp; /* storage for old API form-posting */
#endif
  /* ... */
};
```

## curl-113 — Use what the platform or a dependency already ships instead of bundling a copy

### curl 4e2c45110c 2024-05-29 · `lib/vtls/sectransp.c` · `sectransp_set_selected_ciphers`
Signal: a large hand-maintained static table that duplicates data the platform library can report at run time, scanned linearly per entry to classify or validate items the library already enumerates
Source: https://github.com/curl/curl/commit/4e2c45110c (curl)
Before:
```c
static const struct st_cipher ciphertable[] = {
  CIPHER_DEF(SSL_RSA_WITH_NULL_MD5, CIPHER_WEAK_NOT_ENCRYPTED),
  CIPHER_DEF(SSL_RSA_WITH_NULL_SHA, CIPHER_WEAK_NOT_ENCRYPTED),
  /* ... several hundred entries ... */
};

static bool is_cipher_suite_strong(SSLCipherSuite suite_num)
{
  size_t i;
  for(i = 0; i < NUM_OF_CIPHERS; ++i) {
    if(ciphertable[i].num == suite_num)
      return !ciphertable[i].weak;
  }
  return true;
}

/* selected ciphers */
SSLCipherSuite selected[NUM_OF_CIPHERS];
for(ptr = ciphers; ptr[0] != '\0' && count < NUM_OF_CIPHERS; ptr = end) {
  uint16_t id = sectransp_cipher_suite_walk_str(&ptr, &end);
  if(id) {
    for(i = 0; i < NUM_OF_CIPHERS && ciphertable[i].num != id; i++);
    if(i == NUM_OF_CIPHERS)
      id = 0;
  }
  /* ... */
}
```
After:
```c
static const uint16_t default_ciphers[] = {
  TLS_RSA_WITH_3DES_EDE_CBC_SHA,
  TLS_RSA_WITH_AES_128_CBC_SHA,
  /* ... short allow-list ... */
};

supported = sectransp_get_supported_ciphers(ssl_ctx, &supported_len);
/* -> SSLGetNumberSupportedCiphers() + SSLGetSupportedCiphers() */
selected = malloc(supported_len * sizeof(SSLCipherSuite));
for(ptr = ciphers; ptr[0] != '\0' && count < supported_len; ptr = end) {
  uint16_t id = sectransp_cipher_suite_walk_str(&ptr, &end);
  if(id) {
    for(i = 0; i < supported_len && supported[i] != id; i++);
    if(i == supported_len)
      id = 0;
  }
  /* ... */
}
```

## curl-115 — Keep debug instrumentation opt-in and cheap even in debug builds

### curl 31a1af5ebb 2011-08-17 · `lib/memdebug.c` · `curl_domalloc`
Signal: a debug allocation wrapper that unconditionally fills every allocated and every freed block with a byte pattern via memset
Source: https://github.com/curl/curl/commit/31a1af5ebb (curl)
Before:
```c
mem = (Curl_cmalloc)(size);
if(mem) {
  /* fill memory with junk */
  memset(mem->mem, 0xA5, wantedsize);
  mem->size = wantedsize;
}
/* ... in curl_dofree ... */
memset(mem->mem, 0x13, mem->size);
(Curl_cfree)(mem);
```
After:
```c
#ifdef CURL_MT_MALLOC_FILL
#  define mt_malloc_fill(buf,len) memset((buf), CURL_MT_MALLOC_FILL, (len))
#else
#  define mt_malloc_fill(buf,len)
#endif
#ifdef CURL_MT_FREE_FILL
#  define mt_free_fill(buf,len) memset((buf), CURL_MT_FREE_FILL, (len))
#else
#  define mt_free_fill(buf,len)
#endif

mem = (Curl_cmalloc)(size);
if(mem) {
  mt_malloc_fill(mem->mem, wantedsize);
  mem->size = wantedsize;
}
/* ... in curl_dofree ... */
mt_free_fill(mem->mem, mem->size);
(Curl_cfree)(mem);
```

### curl 06e16167d6 2025-11-28 · `lib/memdebug.c` · `curl_dbg_log`
Signal: a trace logger that formats each line into a local buffer and writes it to a file immediately, one write call per logged event
Source: https://github.com/curl/curl/commit/06e16167d6 (curl)
Before:
```c
void curl_dbg_log(const char *format, ...)
{
  char buf[1024];
  int nchars;
  va_list ap;
  /* ... */
  va_start(ap, format);
  nchars = curl_mvsnprintf(buf, sizeof(buf), format, ap);
  va_end(ap);
  /* ... clamp ... */
  if(nchars > 0)
    fwrite(buf, 1, (size_t)nchars, curl_dbg_logfile);
}
```
After:
```c
#define KEEPSIZE 10000
static char membuf[KEEPSIZE];
static size_t memwidx = 0; /* write index */

void curl_dbg_log(const char *format, ...)
{
  char buf[1024];
  size_t nchars;
  va_list ap;
  /* ... */
  va_start(ap, format);
  nchars = curl_mvsnprintf(buf, sizeof(buf), format, ap);
  va_end(ap);
  /* ... clamp ... */
  if(nchars > 0) {
    if(KEEPSIZE - nchars < memwidx) {
      fwrite(membuf, 1, memwidx, curl_dbg_logfile);
      fflush(curl_dbg_logfile);
      memwidx = 0;
    }
    memcpy(&membuf[memwidx], buf, nchars);
    memwidx += nchars;
  }
}
/* at exit: if(memwidx) fwrite(membuf, 1, memwidx, curl_dbg_logfile); */
```

## curl-116 — Compress or compact large embedded text, and keep it out of builds that don't need it

### curl 96843f4ef7 2025-01-21 · `src/tool_operate.c` · `operate`
Signal: a large generated embedded-text source (manual pages, certificate bundle) compiled and referenced in every build variant, including test-only libraries that never display it
Source: https://github.com/curl/curl/commit/96843f4ef7 (curl)
Before:
```c
#include "tool_hugehelp.h"
/* ... */
#ifdef CURL_CA_EMBED
/* ... embedded CA bundle ... */
#endif
/* ... */
else if(res == PARAM_MANUAL_REQUESTED)
  hugehelp();
```
After:
```c
#ifndef UNITTESTS
#include "tool_hugehelp.h"
#endif
/* ... */
#ifdef UNITTESTS
#undef CURL_CA_EMBED
#endif
#ifdef CURL_CA_EMBED
/* ... embedded CA bundle ... */
#endif
/* ... */
else if(res == PARAM_MANUAL_REQUESTED) {
#ifndef UNITTESTS
  hugehelp();
#endif
}
```

## curl-117 — NULL function pointers instead of do-nothing stub implementations

### Generic form
Before:
```text
f.cleanup = doNothing
destroy(f): f.cleanup(f.storage)
```
After:
```text
f.cleanup = null
destroy(f): if f.cleanup != null: f.cleanup(f.storage)
```

### curl 2bf48b48b3 2024-12-18 · `lib/vtls/vtls.c` · `Curl_ssl_set_engine`
Signal: a function-pointer operations table where backends that lack an operation are filled with shared do-nothing stub functions that only return a constant, each called unconditionally through the pointer
Source: https://github.com/curl/curl/commit/2bf48b48b3 (curl)
Before:
```c
CURLcode Curl_none_set_engine(struct Curl_easy *data, const char *engine)
{
  (void)data;
  (void)engine;
  return CURLE_NOT_BUILT_IN;
}
/* ... Curl_none_init, Curl_none_close_all, Curl_none_false_start ... */

const struct Curl_ssl Curl_ssl_rustls = {
  /* ... */
  Curl_none_close_all,             /* close_all */
  Curl_none_set_engine,            /* set_engine */
  /* ... */
};

CURLcode Curl_ssl_set_engine(struct Curl_easy *data, const char *engine)
{
  return Curl_ssl->set_engine(data, engine);
}
```
After:
```c
const struct Curl_ssl Curl_ssl_rustls = {
  /* ... */
  NULL,                            /* close_all */
  NULL,                            /* set_engine */
  /* ... */
};

CURLcode Curl_ssl_set_engine(struct Curl_easy *data, const char *engine)
{
  if(Curl_ssl->set_engine)
    return Curl_ssl->set_engine(data, engine);
  return CURLE_NOT_BUILT_IN;
}
```

## curl-118 — Link system libraries directly once every supported OS has them

### curl 0d71b18153 2025-05-21 · `lib/curl_sspi.c` · `Curl_sspi_global_init`
Signal: at startup the code loads a system library by name at run time, looks up an entry point by string and calls it through a function pointer, even though every supported OS version ships that symbol and it could be linked directly
Source: https://github.com/curl/curl/commit/0d71b18153 (curl)
Before:
```c
typedef PSecurityFunctionTable (APIENTRY *INITSECURITYINTERFACE_FN)(VOID);
HMODULE Curl_hSecDll = NULL;
PSecurityFunctionTable Curl_pSecFn = NULL;

CURLcode Curl_sspi_global_init(void)
{
  INITSECURITYINTERFACE_FN pInitSecurityInterface;
  if(!Curl_hSecDll) {
    if(curlx_verify_windows_version(4, 0, 0, PLATFORM_WINNT, VERSION_EQUAL))
      Curl_hSecDll = Curl_load_library(TEXT("security.dll"));
    else
      Curl_hSecDll = Curl_load_library(TEXT("secur32.dll"));
    if(!Curl_hSecDll)
      return CURLE_FAILED_INIT;
    pInitSecurityInterface = (INITSECURITYINTERFACE_FN)
        GetProcAddress(Curl_hSecDll, SECURITYENTRYPOINT);
    if(!pInitSecurityInterface)
      return CURLE_FAILED_INIT;
    Curl_pSecFn = pInitSecurityInterface();
    if(!Curl_pSecFn)
      return CURLE_FAILED_INIT;
  }
  return CURLE_OK;
}
/* cleanup: FreeLibrary(Curl_hSecDll); */
```
After:
```c
/* secur32 is linked at build time */
PSecurityFunctionTable Curl_pSecFn = NULL;

CURLcode Curl_sspi_global_init(void)
{
  if(!Curl_pSecFn) {
    Curl_pSecFn = InitSecurityInterface();
    if(!Curl_pSecFn)
      return CURLE_FAILED_INIT;
  }
  return CURLE_OK;
}
/* cleanup: Curl_pSecFn = NULL; */
```

## curl-119 — Choose the optimization level per deployment target

### curl 51083a197c 2022-09-06 · `m4/curl-compilers.m4` · `CURL_CHECK_COMPILER_CLANG`
Signal: the build configuration picks a size-oriented optimization level as the default for a general-purpose compiler target, trading run-time speed for smaller binaries
Source: https://github.com/curl/curl/commit/51083a197c (curl)
Before:
```m4
    flags_dbg_yes="-g"
    flags_opt_all="-O -O0 -O1 -O2 -Os -O3 -O4"
    flags_opt_yes="-Os"
    flags_opt_off="-O0"
```
After:
```m4
    flags_dbg_yes="-g"
    flags_opt_all="-O -O0 -O1 -O2 -Os -O3 -O4"
    flags_opt_yes="-O2"
    flags_opt_off="-O0"
```

## curl-121 — Profile and fix the test harness like production code

### curl 62a018762e 2014-12-26 · `tests/server/sockfilt.c` · `select_ws_wait_thread`
Signal: a test helper thread polls a pipe or file for available data in a loop and sleeps a fixed 100 ms between checks, adding up to that delay to every test interaction
Source: https://github.com/curl/curl/commit/62a018762e (curl)
Before:
```c
while(WaitForMultipleObjectsEx(2, handles, FALSE, INFINITE, FALSE)
      == WAIT_OBJECT_0 + 1) {
  length = 0;
  if(PeekNamedPipe(handle, NULL, 0, NULL, &length, NULL)) {
    if(length == 0) {
      SleepEx(100, FALSE);
      continue;
    }
  }
  else if(GetLastError() == ERROR_BROKEN_PIPE) {
    SleepEx(100, FALSE);
    continue;
  }
  break;  /* data available */
}
```
After:
```c
while(WaitForMultipleObjectsEx(2, handles, FALSE, INFINITE, FALSE)
      == WAIT_OBJECT_0 + 1) {
  length = 0;
  if(PeekNamedPipe(handle, NULL, 0, NULL, &length, NULL)) {
    if(length == 0) {
      SleepEx(0, FALSE);   /* yield rest of time slice */
      continue;
    }
  }
  else if(GetLastError() == ERROR_BROKEN_PIPE) {
    SleepEx(0, FALSE);
    continue;
  }
  break;  /* data available */
}
```

## curl-123 — Trust readiness: read until EAGAIN instead of probing before each read

### Generic form
Before:
```text
function on_readable(c):
    while bytes_pending(c.fd) > 0:       // asks the kernel before every read
        take(c, try_read(c.fd, SIZE))
```
After:
```text
function on_readable(c, later):          // the poller has just said that there is something
    for i in 0..MAX_READS:               // a budget: one busy sender must not own the loop
        b = try_read(c.fd, SIZE)
        if b == WOULD_BLOCK:
            return
        take(c, b)
        if len(b) == 0:
            return                       // the end of the stream
    append(later, c)                     // not drained: call again after the next poll
// counted: 1.8x fewer system calls than asking first
// data in a TLS or other user-space layer is invisible to the poller: look there before you wait
```

### curl 21ecc7e376 2025-06-30 · `lib/cf-socket.c` · `cf_socket_data_pending`
Signal: before reading from a descriptor that an outer event loop already reported ready, the code issues a zero-timeout readiness syscall to ask whether data is pending and returns early if it says no
Source: https://github.com/curl/curl/commit/21ecc7e376 (curl)
Before:
```c
static bool cf_socket_data_pending(struct Curl_cfilter *cf,
                                   const struct Curl_easy *data)
{
  struct cf_socket_ctx *ctx = cf->ctx;
  int readable;
  readable = SOCKET_READABLE(ctx->sock, 0);   /* poll with 0 timeout */
  return readable > 0 && (readable & CURL_CSELECT_IN);
}

/* caller, proxy CONNECT response reader */
  if(!Curl_conn_data_pending(data, cf->sockindex))
    return CURLE_OK;
  while(ts->keepon) {
    /* recv ... until CURLE_AGAIN */
  }
```
After:
```c
/* socket filter uses the default: only reports bytes buffered in filters */
struct Curl_cftype Curl_cft_tcp = {
  /* ... */
  Curl_cf_def_data_pending,
  cf_socket_send,
  cf_socket_recv,
  /* ... */
};

/* caller, proxy CONNECT response reader: just try to receive */
  while(ts->keepon) {
    /* recv ... until CURLE_AGAIN */
  }
```

## curl-125 — Fill the caller's buffer instead of returning one record per call

### Generic form
Before:
```text
loop:
    r = source.next_record()                 // a call through every layer per record
    if r is none: break
    consume(r)
```
After:
```text
buf[64]
loop:
    n = source.fill(buf)                     // decodes until buf is full or no more data is ready
    if n == 0: break                         // end of stream; would-block is reported separately
    for i in 0..n: consume(buf[i])
// 6-8x for small records and a call that cannot be inlined
// return what is there instead of waiting for a full buffer
```

### curl b74bba9aad 2023-03-10 · `lib/vtls/vtls.c` · `ssl_cf_recv`
Signal: a decoding layer's read function makes a single call to the underlying decoder and returns whatever one record yields, even though the caller's buffer has room for much more and more input is already available
Source: https://github.com/curl/curl/commit/b74bba9aad (curl)
Before:
```c
static ssize_t ssl_cf_recv(struct Curl_cfilter *cf, struct Curl_easy *data,
                           char *buf, size_t len, CURLcode *err)
{
  ssize_t nread;
  *err = CURLE_OK;
  nread = Curl_ssl->recv_plain(cf, data, buf, len, err);
  return nread;
}
```
After:
```c
static ssize_t ssl_cf_recv(struct Curl_cfilter *cf, struct Curl_easy *data,
                           char *buf, size_t len, CURLcode *err)
{
  ssize_t nread, n;
  *err = CURLE_OK;
  nread = 0;
  while(len) {
    n = Curl_ssl->recv_plain(cf, data, buf, len, err);
    if(n < 0) {
      if(*err != CURLE_AGAIN) {
        nread = -1;
        goto out;
      }
      /* would block: report partial data as success */
      if(nread == 0)
        nread = -1;
      else
        *err = CURLE_OK;
      goto out;
    }
    else if(n == 0)
      break;  /* eof */
    nread += n;
    buf += n;
    len -= n;
  }
out:
  return nread;
}
```

### curl 9a90c9dd64 2024-01-26 · `lib/vtls/vtls.c` · `ssl_cf_recv`
Signal: a decoding layer's read function calls the underlying decoder once per invocation and returns one record's worth of data, leaving most of the caller's buffer unused
Source: https://github.com/curl/curl/commit/9a90c9dd64 (curl)
Before:
```c
static ssize_t ssl_cf_recv(struct Curl_cfilter *cf, struct Curl_easy *data,
                           char *buf, size_t len, CURLcode *err)
{
  ssize_t nread;
  *err = CURLE_OK;
  nread = Curl_ssl->recv_plain(cf, data, buf, len, err);
  if(nread == 0) {
    /* eof */
    *err = CURLE_OK;
  }
  return nread;
}
```
After:
```c
static ssize_t ssl_cf_recv(struct Curl_cfilter *cf, struct Curl_easy *data,
                           char *buf, size_t len, CURLcode *err)
{
  ssize_t nread;
  size_t ntotal = 0;
  *err = CURLE_OK;
  /* receive until the buffer is somewhat full, or EAGAIN, error, EOF */
  while(!ntotal || (len - ntotal) > (4*1024)) {
    *err = CURLE_OK;
    nread = Curl_ssl->recv_plain(cf, data, buf + ntotal, len - ntotal, err);
    if(nread < 0) {
      if(*err == CURLE_AGAIN && ntotal > 0) {
        *err = CURLE_OK;   /* return what we got */
        break;
      }
      goto out;
    }
    else if(nread == 0)
      break;  /* eof */
    ntotal += (size_t)nread;
  }
  nread = (ssize_t)ntotal;
out:
  return nread;
}
```

## curl-130 — Rate-limit expensive tuning calls, per shared resource

### Generic form
Before:
```text
function on_send(stream, now):
    tune_send_buffer(stream.conn.fd)     // two system calls per send of each stream
```
After:
```text
function on_send(stream, now):           // conn.next_tune starts at 0
    c = stream.conn                      // the limit belongs to the socket, not to the stream
    if now >= c.next_tune:
        c.next_tune = now + 1000         // once per second
        tune_send_buffer(c.fd)
// counted, a send every ms: 1,000x fewer system calls
// the setting follows a change of the network up to a second later
```

### curl 5691a6cf36 2024-02-09 · `lib/transfer.c` · `readwrite_upload`
Signal: a time-based rate limit on an OS tuning syscall for a socket is tracked per logical request, so many requests multiplexed over the same socket each re-run the syscall within the interval
Source: https://github.com/curl/curl/commit/5691a6cf36 (curl)
Before:
```c
struct SingleRequest {          /* one per transfer */
  /* ... */
  struct curltime last_sndbuf_update;
};

  {
    struct curltime n = Curl_now();
    if(Curl_timediff(n, k->last_sndbuf_update) > 1000) {
      win_update_buffer_size(conn->writesockfd);
      k->last_sndbuf_update = n;
    }
  }
```
After:
```c
struct connectdata {            /* one per connection/socket */
  /* ... */
  struct curltime last_sndbuf_update;
};

  {
    struct curltime n = Curl_now();
    if(Curl_timediff(n, conn->last_sndbuf_update) > 1000) {
      win_update_buffer_size(conn->writesockfd);
      conn->last_sndbuf_update = n;
    }
  }
```

## curl-131 — Keep liveness probes cheap: zero timeout, only where needed, cached briefly

### Generic form
Before:
```text
function is_usable(c, now):
    return wait_readable(c.fd, 1) == false   // 1 ms, or a whole time slice
```
After:
```text
function is_usable(c, now):              // only on the path that is about to use c
    if len(c.in_buffer) > 0:
        return false                     // checked each time: bytes that nobody asked for
    if now - c.checked_at < 1000:
        return true                      // may be out of date: a failed request is sent again
    if peek_byte(c.fd) != WOULD_BLOCK:   // does not wait: data or the end has arrived
        return false
    c.checked_at = now                   // starts at -1000
    return true
// no wait instead of 1 ms or more, and one call per second for a busy connection
// a peer that vanished without a word looks alive in any case
```

### curl 2b34d4e1f7 2002-06-14 · `lib/url.c` · `SocketIsDead`
Signal: a liveness check calls select() on a socket with a tiny non-zero timeout (one microsecond) instead of a pure zero-timeout poll, which on some platforms makes the call sleep for a scheduler tick
Source: https://github.com/curl/curl/commit/2b34d4e1f7 (curl)
Before:
```c
static bool SocketIsDead(int sock)
{
  int sval;
  bool ret_val = TRUE;
  fd_set check_set;
  struct timeval to;
  FD_ZERO(&check_set);
  FD_SET(sock, &check_set);
  to.tv_sec = 0;
  to.tv_usec = 1;
  sval = select(sock + 1, &check_set, 0, 0, &to);
  if(sval == 0)
    ret_val = FALSE;   /* timeout: not readable, alive */
  return ret_val;
}
```
After:
```c
static bool SocketIsDead(int sock)
{
  int sval;
  bool ret_val = TRUE;
  fd_set check_set;
  struct timeval to;
  FD_ZERO(&check_set);
  FD_SET(sock, &check_set);
  to.tv_sec = 0;
  to.tv_usec = 0;
  sval = select(sock + 1, &check_set, 0, 0, &to);
  if(sval == 0)
    ret_val = FALSE;   /* timeout: not readable, alive */
  return ret_val;
}
```

### curl 82245eaa56 2016-12-07 · `lib/connect.c` · `Curl_getconnectinfo`
Signal: a general-purpose getter that just returns a connection's socket also performs a peek-recv or TLS-level probe to detect whether the peer closed, so every caller pays a syscall even when it does not need a liveness answer
Source: https://github.com/curl/curl/commit/82245eaa56 (curl)
Before:
```c
curl_socket_t Curl_getconnectinfo(struct Curl_easy *data,
                                  struct connectdata **connp)
{
  /* ... find connection c ... */
    sockfd = c->sock[FIRSTSOCKET];
    if(c->ssl[FIRSTSOCKET].use) {
      if(!Curl_ssl_check_cxn(c))
        return CURL_SOCKET_BAD;   /* FIN received */
    }
    else if(sockfd != CURL_SOCKET_BAD) {
      char buf;
      if(recv(sockfd, &buf, 1, MSG_PEEK) == 0)
        return CURL_SOCKET_BAD;   /* FIN received */
    }
  return sockfd;
}

/* rtsp: liveness check */
  else if((sval & CURL_CSELECT_IN) && check->data) {
    curl_socket_t connectinfo = Curl_getconnectinfo(check->data, &check);
    if(connectinfo != CURL_SOCKET_BAD)
      ret_val = FALSE;
  }
```
After:
```c
curl_socket_t Curl_getconnectinfo(struct Curl_easy *data,
                                  struct connectdata **connp)
{
  /* ... find connection c ... */
    sockfd = c->sock[FIRSTSOCKET];
  return sockfd;
}

/* separate probe, called only where liveness matters */
bool Curl_connalive(struct connectdata *conn)
{
  if(conn->ssl[FIRSTSOCKET].use) {
    if(!Curl_ssl_check_cxn(conn))
      return false;
  }
  else if(conn->sock[FIRSTSOCKET] == CURL_SOCKET_BAD)
    return false;
  else {
    char buf;
    if(recv(conn->sock[FIRSTSOCKET], &buf, 1, MSG_PEEK) == 0)
      return false;
  }
  return true;
}

/* rtsp: liveness check */
  else if(sval & CURL_CSELECT_IN) {
    ret_val = !Curl_connalive(check);
  }
```

## curl-132 — Use poll() with a compact, deduplicated descriptor list instead of select()

### Generic form
Before:
```text
function wait(items, timeout):           // items: list of {fd, events}; the same fd can occur twice
    sets = [new_bits(1024), new_bits(1024)]              // a descriptor of 1,024 or more does not fit
    top = 0
    for i in items:
        set_bits(sets, i.fd, i.events)
        top = max(top, i.fd)
    n = select(top + 1, sets, timeout)   // the system looks at every number up to top
    return n
```
After:
```text
function wait(items, timeout, list, place):              // place[fd]: index in list, starts as none
    clear(list)
    for i in items:
        k = place[i.fd]
        if k == none:
            place[i.fd] = len(list)
            append(list, {fd: i.fd, events: i.events, got: 0})
        else:
            list[k].events = list[k].events | i.events
    n = poll(list, timeout)              // got can also have the bits for an error or a hang-up
    for e in list:
        place[e.fd] = none               // ready for the next call
    return n
// counted, 20 descriptors with numbers up to 1,000: 20 entries for the system to look at instead of 953
// thousands of descriptors that stay the same: epoll or kqueue, which remember the list
```

### curl eed47311f8 2007-03-27 · `lib/select.c` · `Curl_select`
Signal: an event loop waits with select() on fd_set bitmaps sized by the highest descriptor number, which is bounded by FD_SETSIZE and makes the kernel scan every bit up to maxfd
Source: https://github.com/curl/curl/commit/eed47311f8 (curl)
Before:
```c
/* easy.c, curl_easy_perform */
    curl_multi_fdset(multi, &fdread, &fdwrite, &fdexcep, &maxfd);
    rc = select(maxfd+1, &fdread, &fdwrite, &fdexcep, &timeout);
```
After:
```c
#define SMALL_POLLNFDS  0X20

int Curl_select(int nfds, fd_set *fds_read, fd_set *fds_write,
                fd_set *fds_excep, struct timeval *timeout)
{
  struct pollfd small_fds[SMALL_POLLNFDS];
  struct pollfd *poll_fds;
  int ix, fd, poll_nfds = 0;
  /* ... count fds that are set in any set -> poll_nfds ... */
  if(poll_nfds <= SMALL_POLLNFDS)
    poll_fds = small_fds;
  else
    poll_fds = calloc((size_t)poll_nfds, sizeof(struct pollfd));
  ix = 0;
  fd = nfds;
  while(fd--) {
    poll_fds[ix].events = 0;
    if(fds_read && FD_ISSET(fd, fds_read))
      poll_fds[ix].events |= (POLLRDNORM|POLLIN);
    if(fds_write && FD_ISSET(fd, fds_write))
      poll_fds[ix].events |= (POLLWRNORM|POLLOUT);
    if(fds_excep && FD_ISSET(fd, fds_excep))
      poll_fds[ix].events |= (POLLRDBAND|POLLPRI);
    if(poll_fds[ix].events) {
      poll_fds[ix].fd = fd;
      poll_fds[ix].revents = 0;
      ix++;
    }
  }
  r = poll(poll_fds, poll_nfds, pending_ms);
  /* ... map revents back into the fd_sets ... */
  if(poll_nfds > SMALL_POLLNFDS)
    free(poll_fds);
}

/* easy.c */
    rc = Curl_select(maxfd+1, &fdread, &fdwrite, &fdexcep, &timeout);
```

### curl 519b1cf97b 2023-09-04 · `lib/multi.c` · `multi_wait`
Signal: when building a poll() descriptor array, a socket interested in both reading and writing gets two separate entries, one with POLLIN and one with POLLOUT, doubling the array size and kernel work
Source: https://github.com/curl/curl/commit/519b1cf97b (curl)
Before:
```c
for(i = 0; i < MAX_SOCKSPEREASYHANDLE; i++) {
  curl_socket_t s = CURL_SOCKET_BAD;
  if((bitmap & GETSOCK_READSOCK(i)) && VALID_SOCK(sockbunch[i])) {
    s = sockbunch[i];
    ufds[nfds].fd = s;
    ufds[nfds].events = POLLIN;
    ++nfds;
  }
  if((bitmap & GETSOCK_WRITESOCK(i)) && VALID_SOCK(sockbunch[i])) {
    s = sockbunch[i];
    ufds[nfds].fd = s;
    ufds[nfds].events = POLLOUT;
    ++nfds;
  }
  if(s == CURL_SOCKET_BAD)
    break;
}
```
After:
```c
for(i = 0; i < MAX_SOCKSPEREASYHANDLE; i++) {
  if((bitmap & GETSOCK_MASK_RW(i)) && VALID_SOCK(sockbunch[i])) {
    struct pollfd *ufd = &ufds[nfds++];
    ufd->fd = sockbunch[i];
    ufd->events = 0;
    if(bitmap & GETSOCK_READSOCK(i))
      ufd->events |= POLLIN;
    if(bitmap & GETSOCK_WRITESOCK(i))
      ufd->events |= POLLOUT;
  }
  else
    break;
}
```

## curl-136 — Block on readiness with a real timeout, never sleep-poll or zero-poll

### Generic form
Before:
```text
function wait_for_answer(s):
    while not readable(s):
        sleep(1)                         // ms; found out up to one sleep too late
    return read(s)
```
After:
```text
function wait_for_answer(s, deadline):
    repeat:
        left = deadline - now()
        if poll(s, max(left, 0)):        // sleeps until data arrives; true also for a closed socket
            return read(s)
        if left <= 0:                    // looked once more after the time was up
            return "timeout"
// timed: noticed 1-20 us after the arrival instead of 750-930 us; each wake-up costs processor time
// (12% of a core for an item every 30 us)
```

### curl 62a018762e 2014-12-26 · `tests/server/sockfilt.c` · `select_ws_wait_thread`
Signal: a wait loop checks whether input is available and, if not, sleeps a fixed 100 ms before checking again, so every arrival of data waits up to the full sleep
Source: https://github.com/curl/curl/commit/62a018762e (curl)
Before:
```c
  if(PeekNamedPipe(handle, NULL, 0, NULL, &length, NULL)) {
    if(length == 0) {
      SleepEx(100, FALSE);
      continue;
    }
  }
  /* file handle: */
  if(size.QuadPart == pos.QuadPart) {
    SleepEx(100, FALSE);
    continue;
  }
```
After:
```c
  if(PeekNamedPipe(handle, NULL, 0, NULL, &length, NULL)) {
    if(length == 0) {
      SleepEx(0, FALSE);   /* yield */
      continue;
    }
  }
  /* file handle: */
  if(size.QuadPart == pos.QuadPart) {
    SleepEx(0, FALSE);
    continue;
  }
```

### curl 83baac43a8 2025-06-10 · `src/tool_cb_rea.c` · `tool_readbusy_cb`
Signal: when a non-blocking input has no data, the code sleeps a fixed interval (throttled by a rolling-average heuristic) before retrying, instead of blocking in select/poll on the input descriptor with a timeout
Source: https://github.com/curl/curl/commit/83baac43a8 (curl)
Before:
```c
  if(config->readbusy) {
    static timediff_t rate = 500;
    static struct curltime prev;
    static curl_off_t ulprev;
    if(ulprev == ulnow) {
      struct curltime now = curlx_now();
      if(prev.tv_sec)
        rate -= rate/4 - curlx_timediff(now, prev)/4;  /* rolling average */
      prev = now;
    }
    else {
      rate = 50;
      ulprev = ulnow;
    }
    if(rate >= 50) {
      config->readbusy = FALSE;
      curl_easy_pause(per->curl, CURLPAUSE_CONT);
    }
    else
      curlx_wait_ms(25);   /* sleep half a period */
  }
```
After:
```c
  static curl_off_t ulprev;
  if(config->readbusy) {
    if(ulprev == ulnow) {
      fd_set bits;
      struct timeval timeout;
      timeout.tv_sec = 0;
      timeout.tv_usec = 1000;
      FD_ZERO(&bits);
      FD_SET(per->infd, &bits);
      select(per->infd + 1, &bits, NULL, NULL, &timeout);
    }
    config->readbusy = FALSE;
    curl_easy_pause(per->curl, CURLPAUSE_CONT);
  }
  ulprev = ulnow;
```

## curl-138 — Keep exactly one buffering layer on file output

### Generic form
Before:
```text
function put_bytes(w, data):             // w.buf holds up to w.capacity bytes
    at = 0
    while at < len(data):
        n = min(w.capacity - len(w.buf), len(data) - at)
        append_bytes(w.buf, view(data, at, at + n))      // large blocks are copied twice
        at += n
        if len(w.buf) == w.capacity:
            flush(w)
function flush(w):
    if len(w.buf) > 0:
        write_file(w.f, w.buf)
        clear(w.buf)
```
After:
```text
function put_bytes(w, data):
    if len(w.buf) + len(data) > w.capacity:
        flush(w)                         // first, to keep the order
    if len(data) >= w.capacity:
        write_file(w.f, data)            // large: straight from where it is
        return
    append_bytes(w.buf, data)
function flush(w):
    if len(w.buf) > 0:
        write_file(w.f, w.buf)
        clear(w.buf)
// 2.8-3.5x for pieces of 64 KB and more; 0.96x for pieces of 100 bytes
// without any buffer 100-byte pieces were 45x slower
```

### curl 38ed72cd37 2012-10-08 · `lib/file.c` · `file_upload`
Signal: data that already arrives in large blocks is written to a file through a buffered stdio stream (fopen/fwrite), adding a second buffer and an extra copy on top of the caller's own buffer
Source: https://github.com/curl/curl/commit/38ed72cd37 (curl)
Before:
```c
  FILE *fp;
  if(data->state.resume_from)
    fp = fopen(file->path, "ab");
  else {
    int fd = open(file->path, O_WRONLY|O_CREAT|O_TRUNC,
                  conn->data->set.new_file_perms);
    fp = fdopen(fd, "wb");
  }
  /* ... loop reading blocks into buf ... */
    nwrite = fwrite(buf2, 1, nread, fp);
    if(nwrite != nread) {
      res = CURLE_SEND_ERROR;
      break;
    }
  /* ... */
  fclose(fp);
```
After:
```c
  int fd;
  int mode;
  if(data->state.resume_from)
    mode = O_WRONLY|O_CREAT|O_APPEND;
  else
    mode = O_WRONLY|O_CREAT|O_TRUNC;
  fd = open(file->path, mode, conn->data->set.new_file_perms);
  /* ... loop reading blocks into buf ... */
    nwrite = write(fd, buf2, nread);
    if(nwrite != nread) {
      res = CURLE_SEND_ERROR;
      break;
    }
  /* ... */
  close(fd);
```

### curl 269d491b6a 2003-07-04 · `src/main.c` · `my_fwrite`
Signal: to get prompt output, a file stream is switched to fully unbuffered mode with setvbuf(_IONBF), so every small fwrite becomes its own write syscall
Source: https://github.com/curl/curl/commit/269d491b6a (curl)
Before:
```c
int my_fwrite(void *buffer, size_t size, size_t nmemb, void *stream)
{
  struct OutStruct *out = (struct OutStruct *)stream;
  if(out && !out->stream) {
    out->stream = fopen(out->filename, "wb");
    if(!out->stream)
      return -1;
    if(config->nobuffer)
      setvbuf(out->stream, NULL, _IONBF, 0);
  }
  /* ... */
  return fwrite(buffer, size, nmemb, out->stream);
}
```
After:
```c
int my_fwrite(void *buffer, size_t size, size_t nmemb, void *stream)
{
  int rc;
  struct OutStruct *out = (struct OutStruct *)stream;
  if(out && !out->stream) {
    out->stream = fopen(out->filename, "wb");
    if(!out->stream)
      return -1;
  }
  /* ... */
  rc = fwrite(buffer, size, nmemb, out->stream);
  if(config->nobuffer)
    fflush(out->stream);
  return rc;
}
```

## curl-139 — Read and compute only what you will use

### Generic form
Before:
```text
function read_small_file(path):
    f = open_file(path)
    out = []
    loop:
        b = read_file(f, 4096)           // a device or a pipe may never end
        if len(b) == 0:
            break
        append_bytes(out, b)
    close(f)
    return out
```
After:
```text
function read_small_file(path, limit):   // limit: from what the file is for
    f = open_file(path)
    out = []
    while len(out) <= limit:
        b = read_file(f, min(4096, limit + 1 - len(out)))
        if len(b) == 0:
            break
        append_bytes(out, b)
    close(f)
    if len(out) > limit:
        return none                      // say so: never cut it off in silence
    return out
// no gain for normal files: it bounds the time and memory for endless ones
// differs: a file above the limit is refused
```

### curl a61aafa325 2007-01-23 · `src/main.c` · `main_init`
Signal: file metadata calls such as stat() run with the platform's default behaviour of computing every field, including expensive ones (inode numbers, executable detection, directory sizes) the program never reads
Source: https://github.com/curl/curl/commit/a61aafa325 (curl)
Before:
```c
static CURLcode main_init(void)
{
  return curl_global_init(CURL_GLOBAL_DEFAULT);
}
```
After:
```c
static CURLcode main_init(void)
{
#ifdef __DJGPP__
  /* stop stat() wasting time */
  _djstat_flags |= _STAT_INODE | _STAT_EXEC_MAGIC | _STAT_DIRSIZE;
#endif
  return curl_global_init(CURL_GLOBAL_DEFAULT);
}
```

## curl-142 — Wait for an in-progress connection instead of opening a parallel one

### Generic form
Before:
```text
function start_request(pool, host, r):
    c = get(pool, host)
    if c != none and c.state == "open" and c.shared:
        send_on(c, r)
    else:
        put(pool, host, open_connection(host, [r]))      // a burst opens one for each
```
After:
```text
function start_request(pool, host, r):   // c.shared: carries many requests at once
    c = get(pool, host)
    if c != none and c.state == "open" and c.shared:
        send_on(c, r)
    else if c != none and c.state == "connecting":
        append(c.waiting, r)             // a part of a round trip, instead of a handshake
    else:
        put(pool, host, open_connection(host, [r]))
function on_connected(pool, host, c):    // c.state is "open" or "failed" by now
    waiting = c.waiting
    c.waiting = []
    if c.state == "failed":
        remove(pool, host)
        for r in waiting:
            fail_request(r)
        return
    for i in 0..len(waiting):
        if i == 0 or c.shared:
            send_on(c, waiting[i])
        else:
            open_connection(host, [waiting[i]])      // guessed wrong: one connection each
// counted, 20 requests to a new host: 1 handshake instead of 20
// if the host cannot share a connection, the 19 others have lost one handshake time
```

### curl a464f33843 2015-12-21 · `lib/url.c` · `ConnectionExists`
Signal: a connection-pool lookup skips candidates that are still connecting or handshaking and, finding no ready match, reports nothing usable so the caller opens a new parallel connection to the same origin
Source: https://github.com/curl/curl/commit/a464f33843 (curl)
Before:
```c
  for(each check in bundle) {
    if((check->sock[FIRSTSOCKET] == CURL_SOCKET_BAD) || check->bits.close) {
      /* not connected yet or closing */
      continue;
    }
    /* ... */
    if(check->ssl[FIRSTSOCKET].state != ssl_connection_complete) {
      /* TLS handshake not done */
      continue;
    }
    /* ... */
  }
  if(chosen) {
    *usethis = chosen;
    return TRUE;
  }
  return FALSE;   /* caller creates a new connection */
```
After:
```c
  bool foundPendingCandidate = FALSE;
  for(each check in bundle) {
    if((check->sock[FIRSTSOCKET] == CURL_SOCKET_BAD) || check->bits.close) {
      if(!check->bits.close)
        foundPendingCandidate = TRUE;
      continue;
    }
    /* ... */
    if(check->ssl[FIRSTSOCKET].state != ssl_connection_complete) {
      foundPendingCandidate = TRUE;
      continue;
    }
    /* ... */
  }
  if(chosen) {
    *usethis = chosen;
    return TRUE;
  }
  if(foundPendingCandidate && data->set.pipewait)
    *waitpipe = TRUE;   /* wait for the pending one instead */
  return FALSE;
```

### curl 821f6e2a89 2023-02-09 · `lib/url.c` · `ConnectionExists`
Signal: a connection-pool lookup records a "still connecting" candidate only on one branch (non-multiplexed lookups), so multiplex-capable requests never wait for a pending connection and each opens its own
Source: https://github.com/curl/curl/commit/821f6e2a89 (curl)
Before:
```c
      if(!canmultiplex) {
        if(multiplexed)
          continue;
        if(Curl_resolver_asynch() && !check->primary_ip[0])
          continue;   /* still resolving */
        if(!Curl_conn_is_connected(check, FIRSTSOCKET)) {
          foundPendingCandidate = TRUE;
          continue;
        }
      }
      /* ... */
  if(foundPendingCandidate && data->set.pipewait)
    *waitpipe = TRUE;
```
After:
```c
      if(!canmultiplex) {
        if(multiplexed)
          continue;
        if(Curl_resolver_asynch() && !check->primary_ip[0])
          continue;   /* still resolving */
      }
      if(!Curl_conn_is_connected(check, FIRSTSOCKET)) {
        foundPendingCandidate = TRUE;
        continue;
      }
      /* ... */
  if(foundPendingCandidate && data->set.pipewait)
    *waitpipe = TRUE;

/* http.c, http_setup_conn: new connections no longer default to close */
  connkeep(conn, "HTTP default");
```

## curl-144 — Disable Nagle (TCP_NODELAY) for request/response and multiplexed traffic

### Generic form
Before:
```text
function open_connection(address):
    return connect(address)              // a small write waits until the previous one is acknowledged
function send_request(s, r):
    write(s, r.head)
    write(s, r.body)
```
After:
```text
function open_connection(address):
    s = connect(address)
    set_option(s, "TCP_NODELAY", true)   // on the accepted side as well
    return s
function send_request(s, r):
    write_gather(s, [r.head, r.body])    // one call, so one packet: this gains more than the option
// timed on one machine, a request in two writes: 32 us with the option, 38-54 us without, 22 us as
// a single write; across a real network the delay is a round trip or 40 ms
// a program that still makes many tiny writes sends many tiny packets now
```

### curl 4732ca5724 2016-06-30 · `lib/url.c` · `Curl_init_userdefined`
Signal: a connection setup that leaves the Nagle algorithm on by default and only disables it (TCP_NODELAY) for one specific protocol path, so small request/handshake writes on other connections wait for the peer's ACK
Source: https://github.com/curl/curl/commit/4732ca5724 (curl)
Before:
```c
/* defaults */
set->tcp_keepintvl = 60;
set->tcp_keepidle = 60;
set->tcp_fastopen = FALSE;
/* tcp_nodelay left FALSE */

/* socket setup */
if(is_tcp && data->set.tcp_nodelay)
  Curl_tcpnodelay(conn, sockfd);

/* only once HTTP/2 is confirmed: */
CURLcode Curl_http2_setup(struct connectdata *conn)
{
  /* ... */
  /* switch on TCP_NODELAY as we need to send off packets without delay for
     maximum throughput */
  Curl_tcpnodelay(conn, conn->sock[FIRSTSOCKET]);
  return CURLE_OK;
}
```
After:
```c
/* defaults */
set->tcp_keepintvl = 60;
set->tcp_keepidle = 60;
set->tcp_fastopen = FALSE;
set->tcp_nodelay = TRUE;

/* socket setup: now applies to every TCP connection */
if(is_tcp && data->set.tcp_nodelay)
  Curl_tcpnodelay(conn, sockfd);

CURLcode Curl_http2_setup(struct connectdata *conn)
{
  /* ... */
  return CURLE_OK;
}
```

## curl-146 — Use flow control for back-pressure: close the window when paused, cap send buffers at what can be in flight

### Generic form
Before:
```text
function on_data(s, b):
    if s.paused:
        append_bytes(s.pile, b)          // grows for as long as the user is not ready
    else:
        take(s, b)
    grant(s, len(b))                     // "send me as much again"
```
After:
```text
function on_data(s, b):                  // the peer may send WINDOW bytes at first
    s.owed += len(b)                     // s.owed starts at 0: received and not granted again
    if s.paused:
        append_bytes(s.pile, b)          // at most WINDOW in all
    else:
        take(s, b)
        give_back(s)
function give_back(s):
    if s.owed >= WINDOW / 2:             // not a message for each small piece
        grant(s, s.owed)
        s.owed = 0
function on_resume(s):
    s.paused = false
    take(s, s.pile)
    s.pile = []
    give_back(s)
// simulated: a paused stream keeps at most 64 KB instead of 0.9 MB; 34x fewer grants
// a peer that ignores the window needs a hard limit here as well
```

### curl 15f51474c8 2020-02-27 · `lib/http2.c` · `Curl_http2_stream_pause`
Signal: a paused stream consumer that keeps accepting incoming data into a growing local buffer while the peer's flow-control window stays wide open (and very large)
Source: https://github.com/curl/curl/commit/15f51474c8 (curl)
Before:
```c
#define HTTP2_HUGE_WINDOW_SIZE (1 << 30)

static CURLcode pausewrite(struct Curl_easy *data, int type,
                           const char *ptr, size_t len)
{
  /* stream window untouched: peer keeps sending, data is buffered */
  if(s->tempcount) {
    /* ... realloc and append to tempwrite[i].buf ... */
  }
  else {
    dupl = Curl_memdup(ptr, len);
    /* ... */
  }
}
```
After:
```c
#define HTTP2_HUGE_WINDOW_SIZE (32 * 1024 * 1024) /* 32 MB */

CURLcode Curl_http2_stream_pause(struct Curl_easy *data, bool pause)
{
  struct HTTP *stream = data->req.protop;
  struct http_conn *httpc = &data->conn->proto.httpc;
  uint32_t window = !pause * HTTP2_HUGE_WINDOW_SIZE;
  int rv = nghttp2_session_set_local_window_size(httpc->h2,
                                                 NGHTTP2_FLAG_NONE,
                                                 stream->stream_id,
                                                 window);
  /* ... */
  /* make sure the window update gets sent */
  rv = h2_session_send(data, httpc->h2);
  return CURLE_OK;
}

static CURLcode pausewrite(struct Curl_easy *data, int type,
                           const char *ptr, size_t len)
{
  /* If this transfers over HTTP/2, pause the stream! */
  Curl_http2_stream_pause(data, TRUE);
  if(s->tempcount) {
    /* ... */
  }
}
```

### curl 849317ff5c 2026-06-08 · `lib/ws.c` · `ws_enc_add_cntrl`
Signal: an automatic reply to every incoming control message (ping) that is unconditionally encoded into the outgoing send buffer, so a peer that floods pings and does not read lets the send buffer grow without bound
Source: https://github.com/curl/curl/commit/849317ff5c (curl)
Before:
```c
static CURLcode ws_enc_add_cntrl(struct Curl_easy *data, struct websocket *ws,
                                 const uint8_t *payload, size_t plen,
                                 unsigned int frame_type)
{
  ws->pending.type = frame_type;
  ws->pending.payload_len = plen;
  memcpy(ws->pending.payload, payload, plen);

  if(!ws->enc.payload_remain) { /* not in the middle of another frame */
    CURLcode result = ws_enc_add_pending(data, ws);
    if(!result)
      (void)ws_flush(data, ws, Curl_is_in_callback(data));
    return result;
  }
  return CURLE_OK;
}
```
After:
```c
static CURLcode ws_enc_add_cntrl(struct Curl_easy *data, struct websocket *ws,
                                 const uint8_t *payload, size_t plen,
                                 unsigned int frame_type)
{
  ws->pending.type = frame_type;
  ws->pending.payload_len = plen;
  memcpy(ws->pending.payload, payload, plen);   /* overwrites older pending */
  return CURLE_OK;
}

static CURLcode ws_flush(struct Curl_easy *data, struct websocket *ws,
                         bool blocking)
{
  CURLcode result;
  /* If there is space, add any pending control frame */
  if(Curl_bufq_len(&ws->sendbuf) < ws->sendbuf.chunk_size) {
    result = ws_enc_add_pending(data, ws);
    if(result && (result != CURLE_AGAIN))
      return result;
  }
  if(!Curl_bufq_is_empty(&ws->sendbuf)) {
    /* ... send ... */
  }
}
```

## curl-148 — Race connection attempts across addresses and families (Happy Eyeballs)

### Generic form
Before:
```text
function connect_any(addresses):
    for a in addresses:
        s = connect_wait(a, 30000)       // a dead address costs the whole 30 seconds
        if s != none:
            return s
    return none
```
After:
```text
function start_race(r):                  // r.addresses: not empty, families in turn; r.next is 0
    r.running = []
    start_next(r)
function start_next(r):                  // also runs when the timer fires
    if r.winner == none and r.next < len(r.addresses):
        append(r.running, connect_start(r, r.addresses[r.next]))
        r.next += 1
        set_timer(r, 250)                // ms until the next one may start as well
function on_result(r, s, ok):
    remove(r.running, s)
    if r.winner != none:
        close(s)                         // the second to arrive
        return
    if ok:
        r.winner = s
        for x in copy_of(r.running):
            close(x)
        r.running = []
        r.on_done(s)
    else if r.next < len(r.addresses):
        start_next(r)                    // failed: do not wait for the timer
    else if len(r.running) == 0:
        r.on_done(none)
// simulated, 40% dead addresses: 33x less time until connected on average
// a few more connections are opened and closed again
```

### curl 7d7df83198 2013-10-26 · `lib/connect.c` · `Curl_connecthost`
Signal: a connect loop that walks the resolved address list strictly one address at a time, waiting for each attempt to succeed or time out before trying the next, regardless of address family
Source: https://github.com/curl/curl/commit/7d7df83198 (curl)
Before:
```c
ai = remotehost->addr;

/* attempts to connect to all IP-addresses we know for the given host.
 * One by one until one IP succeeds. */
for(curr_addr = ai; curr_addr; curr_addr = curr_addr->ai_next) {
  conn->timeoutms_per_addr = curr_addr->ai_next == NULL ?
                             timeout_ms : timeout_ms / 2;
  res = singleipconnect(conn, curr_addr, &sockfd, connected);
  if(res)
    return res;
  if(sockfd != CURL_SOCKET_BAD)
    break;
  /* ... */
}

/* later, Curl_is_connected(): one socket */
chk = checkconnect(conn->sock[sockindex]);
```
After:
```c
conn->tempaddr[0] = remotehost->addr;
conn->tempaddr[1] = remotehost->addr;

for(i=0; i<2; i++) {            /* one attempt per family, both started */
  Curl_addrinfo *ai = conn->tempaddr[i];
  int family = i ? AF_INET6 : AF_INET;
  while(ai && ai->ai_family != family)
    ai = ai->ai_next;
  while(ai) {
    res = singleipconnect(conn, ai, &sockfd, connected);
    if(sockfd != CURL_SOCKET_BAD)
      break;
    /* ... */
  }
  conn->tempsock[i] = sockfd;
  conn->tempaddr[i] = ai;
}

/* later, Curl_is_connected(): first to connect wins */
for(i=0; i<2; i++) {
  result = Curl_socket_ready(CURL_SOCKET_BAD, conn->tempsock[i], 0);
  if(result == CURL_CSELECT_OUT && verifyconnect(conn->tempsock[i], &error)) {
    int other = i ^ 1;
    conn->sock[sockindex] = conn->tempsock[i];
    if(conn->tempsock[other] != CURL_SOCKET_BAD)
      sclose(conn->tempsock[other]);
    /* ... */
  }
}
```

## curl-149 — Cut name-resolution latency: query in parallel, avoid hidden lookups, skip resolution when the answer is known

### Generic form
Before:
```text
function addresses_of(host):
    a = resolve(host, "A")
    b = resolve(host, "AAAA")            // starts when the first answer is there
    return a + b
```
After:
```text
function addresses_of(host):
    ip = parse_address(host)
    if ip != none:
        return [ip]                      // nothing to ask
    if host == "localhost" or ends_with(host, ".localhost"):
        return ["127.0.0.1", "::1"]
    a = start_resolve(host, "A")
    b = start_resolve(host, "AAAA")      // both are on their way
    return wait_for(a) + wait_for(b)
// simulated, answers after 20 and 30 ms: 30 instead of 50 ms for a name, and no query for addresses
// and names of this machine
// ask only for what is used: no names behind names, no reverse look-ups
```

### curl 3d5732d4e0 2002-02-18 · `lib/hostip.c` · `Curl_getaddrinfo`
Signal: a name lookup that asks the resolver for all address families even though only one family will be used, triggering extra queries (e.g. AAAA) whose answers are discarded
Source: https://github.com/curl/curl/commit/3d5732d4e0 (curl)
Before:
```c
memset(&hints, 0, sizeof(hints));
hints.ai_family = PF_UNSPEC;
hints.ai_socktype = SOCK_STREAM;
hints.ai_flags = AI_CANONNAME;
snprintf(sbuf, sizeof(sbuf), "%d", port);
error = getaddrinfo(hostname, sbuf, &hints, &res);
```
After:
```c
memset(&hints, 0, sizeof(hints));
hints.ai_family = PF_INET;
hints.ai_socktype = SOCK_STREAM;
hints.ai_flags = AI_CANONNAME;
snprintf(sbuf, sizeof(sbuf), "%d", port);
error = getaddrinfo(hostname, sbuf, &hints, &res);
```

### curl c8c47768c7 2004-08-19 · `lib/hostip6.c` · `Curl_getaddrinfo`
Signal: a resolver call that always requests the canonical name, even when the input is already a numeric address, so the library performs an unneeded reverse lookup
Source: https://github.com/curl/curl/commit/c8c47768c7 (curl)
Before:
```c
memset(&hints, 0, sizeof(hints));
hints.ai_family = pf;
hints.ai_socktype = SOCK_STREAM;
hints.ai_flags = AI_CANONNAME;
snprintf(sbuf, sizeof(sbuf), "%d", port);
error = getaddrinfo(hostname, sbuf, &hints, &res);
```
After:
```c
char addrbuf[128];
int ai_flags;

if(1 == inet_pton(pf, addrbuf, sizeof(addrbuf))) {
  /* the given address is numerical only, prevent a reverse lookup */
  ai_flags = AI_NUMERICHOST;
}
else
  ai_flags = AI_CANONNAME;

memset(&hints, 0, sizeof(hints));
hints.ai_family = pf;
hints.ai_socktype = SOCK_STREAM;
hints.ai_flags = ai_flags;
snprintf(sbuf, sizeof(sbuf), "%d", port);
error = getaddrinfo(hostname, sbuf, &hints, &res);
```

## curl-150 — Overlap local setup with the handshake round trip

### Generic form
Before:
```text
function open_secure(host):
    c = connect(host)
    store = parse_certificates()         // 20 ms, while nothing travels
    return handshake(c, store)
```
After:
```text
function open_secure(host):
    c = connect(host)
    send_hello(c)
    store = parse_certificates()         // the answer is on its way meanwhile
    a = read_answer(c)
    if not check(a, store):              // needs the store only here
        close(c)
        return none
    return finish(c, a)
// simulated, 20 ms for the certificates, a round trip of 50: 50 instead of 70 ms
```

### curl e8b00fcd6a 2023-02-08 · `lib/vtls/openssl.c` · `ossl_connect_step1`
Signal: an expensive local preparation step (loading and parsing a trust/certificate store) done synchronously before the first handshake message is sent, so it adds directly to connection latency instead of overlapping the network round trip
Source: https://github.com/curl/curl/commit/e8b00fcd6a (curl)
Before:
```c
static CURLcode ossl_connect_step1(struct Curl_cfilter *cf,
                                   struct Curl_easy *data)
{
  /* ... create SSL_CTX, set options ... */
  result = Curl_ssl_setup_x509_store(cf, data, backend->ctx);
  if(result)
    return result;
  /* ... create SSL handle ... */
}

static CURLcode ossl_connect_step2(struct Curl_cfilter *cf,
                                   struct Curl_easy *data)
{
  err = SSL_connect(backend->handle);   /* sends ClientHello */
  /* ... */
}
```
After:
```c
static CURLcode ossl_connect_step1(struct Curl_cfilter *cf,
                                   struct Curl_easy *data)
{
  /* ... create SSL_CTX, set options (no store setup here) ... */
}

static CURLcode ossl_connect_step2(struct Curl_cfilter *cf,
                                   struct Curl_easy *data)
{
  err = SSL_connect(backend->handle);   /* sends ClientHello */

  if(!backend->x509_store_setup) {
    /* After having send off the ClientHello, we prepare the x509
     * store to verify the coming certificate from the server */
    CURLcode result = Curl_ssl_setup_x509_store(cf, data, backend->ctx);
    if(result)
      return result;
    backend->x509_store_setup = TRUE;
  }
  /* ... */
}

static int bio_cf_in_read(BIO *bio, char *buf, int blen)
{
  /* ... read server bytes ... */
  if(!connssl->backend->x509_store_setup) {
    result = Curl_ssl_setup_x509_store(cf, data, connssl->backend->ctx);
    /* ... */
    connssl->backend->x509_store_setup = TRUE;
  }
  return (int)nread;
}
```

## curl-151 — Spend handshake round trips only when they can save more than they cost

### Generic form
Before:
```text
function upload(c, head, body):
    send(c, head + "Expect: 100-continue\r\n\r\n")
    if wait_for_go(c, 1000):             // a round trip, or a whole second if nobody answers
        send(c, body)
```
After:
```text
function upload(c, head, body):
    if len(body) <= SMALL:               // about bandwidth x round trip
        send(c, head + "\r\n")           // asking costs more than sending it in vain
        send(c, body)
        return
    send(c, head + "Expect: 100-continue\r\n\r\n")
    if wait_for_go(c, 1000):
        send(c, body)
// simulated, 30 ms round trip, 10% refused: 2.0x sooner for bodies of 10 KB
// large bodies that are often refused: do ask, it saves the upload
```

### curl 8ed44e8dfb 2004-04-06 · `lib/http.c` · `Curl_http`
Signal: a request that carries a large body (POST/PUT) is sent with its full payload while a multi-round authentication handshake is still in progress, so the body may have to be sent several times before the server accepts it
Source: https://github.com/curl/curl/commit/8ed44e8dfb (curl)
Before:
```c
request = data->set.customrequest?
  data->set.customrequest:
  (data->set.no_body?(char *)"HEAD":
   ((HTTPREQ_POST == data->set.httpreq) ||
    (HTTPREQ_POST_FORM == data->set.httpreq))?(char *)"POST":
   (HTTPREQ_PUT == data->set.httpreq)?(char *)"PUT":(char *)"GET");

result = http_auth_headers(conn, request, ppath, &authdone);
/* ... the POST/PUT body is sent with every auth round ... */
switch(data->set.httpreq) {
case HTTPREQ_POST_FORM:
  /* ... */
}
```
After:
```c
Curl_HttpReq httpreq = data->set.httpreq;
/* ... request string chosen from httpreq ... */

result = http_auth_headers(conn, request, ppath, &authdone);

if(!data->state.authdone && (httpreq != HTTPREQ_GET)) {
  /* Until we are authenticated, we switch over to HEAD. Unless its a GET
     we want to do. ... it can't be done otherwise without risking having to
     send the POST or PUT data multiple times. */
  httpreq = HTTPREQ_HEAD;
  request = (char *)"HEAD";
  conn->bits.no_body = TRUE;
}
/* ... */
switch(httpreq) {
case HTTPREQ_POST_FORM:
  /* ... */
}

/* in Curl_http_auth_act(): once auth is settled, redo the real request */
else if(!data->state.authdone && (data->info.httpcode < 400)) {
  if((data->set.httpreq != HTTPREQ_GET) &&
     (data->set.httpreq != HTTPREQ_HEAD)) {
    conn->newurl = strdup(data->change.url); /* clone URL */
    data->state.authdone = TRUE;
  }
}
```

## curl-152 — Stop waiting for what you don't need, and tell the peer at once

### Generic form
Before:
```text
function end_transfer(c, t):
    drain(c)                             // reads on until the server closes
    say_goodbye(c)                       // waits for an answer that may never come
```
After:
```text
function end_transfer(c, t):
    if c.broken:
        close(c)                         // no farewell on a dead connection
        return
    if t.missing == 0:                   // all announced bytes are here: ready for the next one
        put_back(c)
        return
    if c.has_streams:
        send(c, {reset: t.stream})       // only this one ends
        flush(c)                         // now, or the server goes on sending
        put_back(c)
    else:
        close(c)                         // the rest is not wanted
// counted: a finished transfer costs no further round trip, and a cancelled stream stops the server
// after half a round trip
```

### curl 29610e5f3d 2024-08-26 · `lib/transfer.c` · `sendrecv_dl`
Signal: a receive loop that, after all wanted data has already arrived, keeps waiting on a would-block read for an explicit end-of-stream marker from the peer before finishing the request
Source: https://github.com/curl/curl/commit/29610e5f3d (curl)
Before:
```c
nread = Curl_xfer_recv_resp(data, buf, bytestoread, is_multiplex, &result);
if(nread < 0) {
  if(CURLE_AGAIN == result) {
    result = CURLE_OK;
    break; /* get out of loop, wait for more */
  }
  goto out; /* real error */
}

/* We only get a 0-length read on EndOfStream */
```
After:
```c
nread = Curl_xfer_recv_resp(data, buf, bytestoread, is_multiplex, &result);
if(nread < 0) {
  if(CURLE_AGAIN != result)
    goto out; /* real error */
  result = CURLE_OK;
  if(data->req.download_done && data->req.no_body &&
     !data->req.resp_trailer) {
    /* EAGAIN, download done, no trailer announced, not waiting for EOS */
    nread = 0;
    /* continue as if we read the EOS */
  }
  else
    break; /* get out of loop */
}

/* We only get a 0-length read on EndOfStream */
```

## curl-153 — Put fewer bytes on the wire: negotiate compression, drop default junk headers

### curl 0790b27910 2011-04-05 · `lib/http.c` · `Curl_http_readwrite_headers`
Signal: a response header parser that recognises only one transfer coding (chunked) and has no path for compressed transfer codings, so payloads cannot be received compressed at the transfer layer
Source: https://github.com/curl/curl/commit/0790b27910 (curl)
Before:
```c
else if(Curl_compareheader(k->p, "Transfer-Encoding:", "chunked") &&
        !(conn->handler->protocol & CURLPROTO_RTSP)) {
  k->chunk = TRUE; /* chunks coming our way */
  /* init our chunky engine */
  Curl_httpchunk_init(conn);
}
```
After:
```c
else if(checkprefix("Transfer-Encoding:", k->p)) {
  /* One or more encodings. We check for chunked and/or a compression
     algorithm. */
  char *start = k->p + 18;
  do {
    /* skip whitespaces and commas */
    while(*start && (ISSPACE(*start) || (*start == ',')))
      start++;
    if(checkprefix("chunked", start)) {
      k->chunk = TRUE;
      Curl_httpchunk_init(conn);
      start += 7;
    }
    if(k->content_encoding)
      break;
    if(checkprefix("identity", start)) {
      k->content_encoding = IDENTITY; start += 8;
    }
    else if(checkprefix("deflate", start)) {
      k->content_encoding = DEFLATE; start += 7;
    }
    else if(checkprefix("gzip", start)) {
      k->content_encoding = GZIP; start += 4;
    }
    /* ... x-gzip, compress, x-compress ... */
    else
      break; /* unknown! */
  } while(1);
}
```

## curl-155 — Tune socket send buffers per platform, guided by the OS

### curl 5ed274d0b7 2009-10-01 · `lib/connect.c` · `Curl_sndbufset`
Signal: a socket setup that unconditionally sets the send buffer size to a fixed value, shrinking it when the operating system or administrator had already configured a larger one
Source: https://github.com/curl/curl/commit/5ed274d0b7 (curl)
Before:
```c
void Curl_sndbufset(curl_socket_t sockfd)
{
  int val = CURL_MAX_WRITE_SIZE + 32;
  setsockopt(sockfd, SOL_SOCKET, SO_SNDBUF, (const char *)&val, sizeof(val));
}
```
After:
```c
void Curl_sndbufset(curl_socket_t sockfd)
{
  int val = CURL_MAX_WRITE_SIZE + 32;
  int curval = 0;
  int curlen = sizeof(curval);

  if (getsockopt(sockfd, SOL_SOCKET, SO_SNDBUF, (char *)&curval, &curlen) == 0)
    if (curval > val)
      return;

  setsockopt(sockfd, SOL_SOCKET, SO_SNDBUF, (const char *)&val, sizeof(val));
}
```

### curl 1ba1dba76a 2018-07-19 · `lib/transfer.c` · `readwrite_upload`
Signal: an upload loop that writes to a socket with whatever static send buffer size it was created with, never adjusting it to the backlog the OS reports as ideal for the current path
Source: https://github.com/curl/curl/commit/1ba1dba76a (curl)
Before:
```c
result = Curl_write(conn, conn->writesockfd,
                    k->upload_fromhere, /* buffer pointer */
                    k->upload_present,  /* buffer size */
                    &bytes_written);    /* actually sent */
if(result)
  return result;
/* ... */
```
After:
```c
#if defined(WIN32) && defined(SIO_IDEAL_SEND_BACKLOG_QUERY)
static void win_update_buffer_size(curl_socket_t sockfd)
{
  int result;
  ULONG ideal;
  DWORD ideallen;
  result = WSAIoctl(sockfd, SIO_IDEAL_SEND_BACKLOG_QUERY, 0, 0,
                    &ideal, sizeof(ideal), &ideallen, 0, 0);
  if(result == 0) {
    setsockopt(sockfd, SOL_SOCKET, SO_SNDBUF,
               (const char *)&ideal, sizeof(ideal));
  }
}
#else
#define win_update_buffer_size(x)
#endif

result = Curl_write(conn, conn->writesockfd,
                    k->upload_fromhere, k->upload_present, &bytes_written);
if(result)
  return result;

win_update_buffer_size(conn->writesockfd);
/* ... */
```

## curl-157 — Jitter retry timeouts to avoid synchronized storms

### Generic form
Before:
```text
function retry_delay(attempt):
    return min(BASE * (1 << min(attempt, 16)), LONGEST)      // all clients come back together
```
After:
```text
function retry_delay(attempt):
    d = min(BASE * (1 << min(attempt, 16)), LONGEST)
    half = floor(d / 2)
    return half + random_below(d - half + 1)     // at least half, so that it still backs off
// simulated: at most 20 of 1,000 clients in the same 20 ms instead of all
// no gain in speed for the single client
```

### curl 35d8fb0501 2009-01-13 · `ares/ares_process.c` · `ares__send_query`
Signal: a retry timeout computed deterministically from the attempt number alone, so many requests started at the same moment all time out and retry at exactly the same moment
Source: https://github.com/curl/curl/commit/35d8fb0501 (curl)
Before:
```c
query->timeout = *now;
ares__timeadd(&query->timeout,
              channel->timeout << (query->try / channel->nservers));
```
After:
```c
int timeplus;
/* ... */
timeplus = channel->timeout << (query->try / channel->nservers);
timeplus = (timeplus * (9 + (rand () & 7))) / 16;
query->timeout = *now;
ares__timeadd(&query->timeout,
              timeplus);
```

## curl-159 — Measure each micro-step separately, and on several architectures

### curl b12c2b91df 2022-05-18 · `lib/strcase.c` · `Curl_strcasecompare`
Signal: a hot case-insensitive string compare that converts each character with range comparisons and branches, breaks out of the loop on mismatch and then repeats a full character comparison after the loop
Source: https://github.com/curl/curl/commit/b12c2b91df (curl)
Before:
```c
char Curl_raw_toupper(char in)
{
  if(in >= 'a' && in <= 'z')
    return (char)('A' + in - 'a');
  return in;
}

int Curl_strcasecompare(const char *first, const char *second)
{
  while(*first && *second) {
    if(Curl_raw_toupper(*first) != Curl_raw_toupper(*second))
      break;
    first++;
    second++;
  }
  return (Curl_raw_toupper(*first) == Curl_raw_toupper(*second));
}
```
After:
```c
/* step 1 (~1.5x): lookup table */
static const unsigned char touppermap[256] = {
0, 1, 2, /* ... */ 96, 65, 66, /* ... */ 90, 123, /* ... */ 255
};

char Curl_raw_toupper(char in)
{
  return touppermap[(unsigned char) in];
}

/* step 2 (~15% more): full early exit, simpler tail check */
int Curl_strcasecompare(const char *first, const char *second)
{
  while(*first && *second) {
    if(Curl_raw_toupper(*first) != Curl_raw_toupper(*second))
      return 0;
    first++;
    second++;
  }
  return !*first == !*second;
}
```

## curl-164 — Lock in footprint wins with size assertions

### curl 44312b4b11 2026-01-12 · `lib/urldata.h`
Signal: a large, rarely used sub-structure embedded by value inside a frequently allocated handle struct, inflating every instance, with a size limit test that allows the bloat
Source: https://github.com/curl/curl/commit/44312b4b11 (curl)
Before:
```c
struct UserDefined {
  /* ... */
  struct curl_httppost *httppost;  /* linked list of old POST data */
  curl_mimepart mimepost;  /* MIME/POST data. (~440 bytes) */
  /* ... */
};

/* init of every handle */
Curl_mime_initpart(&set->mimepost);

#define IS_MIME_POST(a) ((a)->set.mimepost.kind != MIMEKIND_NONE)

/* unit test */
#define MAX_CURL_EASY           5850
```
After:
```c
struct UserDefined {
  /* ... */
  struct curl_httppost *httppost;  /* linked list of old POST data */
  curl_mimepart *mimepostp;  /* MIME/POST data. */
  /* ... */
};

/* allocated only when the option is set */
static CURLcode setopt_mimepost(struct Curl_easy *data, curl_mime *mimep)
{
  struct UserDefined *s = &data->set;
  if(!s->mimepostp) {
    s->mimepostp = curlx_malloc(sizeof(*s->mimepostp));
    if(!s->mimepostp)
      return CURLE_OUT_OF_MEMORY;
    Curl_mime_initpart(s->mimepostp);
  }
  return Curl_mime_set_subparts(s->mimepostp, mimep, FALSE);
}

#define IS_MIME_POST(a) \
  ((a)->set.mimepostp && ((a)->set.mimepostp->kind != MIMEKIND_NONE))

/* unit test */
#define MAX_CURL_EASY           5370
```

## curl-165 — Measure with a high-resolution monotonic clock in integer units

### curl a8ce5efba9 2018-01-01 · `lib/progress.c` · `Curl_pgrsUpdate`
Signal: an average rate computed by dividing a byte count by elapsed time truncated to whole seconds, so short intervals are badly quantised (any sub-second run counts as one second)
Source: https://github.com/curl/curl/commit/a8ce5efba9 (curl)
Before:
```c
data->progress.timespent = Curl_timediff_us(now, data->progress.start);
timespent = (curl_off_t)data->progress.timespent/1000000; /* seconds */

data->progress.dlspeed = (curl_off_t)
  (data->progress.downloaded/
   (timespent>0?timespent:1));
data->progress.ulspeed = (curl_off_t)
  (data->progress.uploaded/
   (timespent>0?timespent:1));
```
After:
```c
curl_off_t dl = data->progress.downloaded;
curl_off_t ul = data->progress.uploaded;

data->progress.timespent = Curl_timediff_us(now, data->progress.start);
timespent = (curl_off_t)data->progress.timespent/1000000; /* seconds */
timespent_ms = (curl_off_t)data->progress.timespent/1000; /* ms */

if(dl < CURL_OFF_T_MAX/1000)
  data->progress.dlspeed = (dl * 1000 / (timespent_ms>0?timespent_ms:1));
else
  data->progress.dlspeed = (dl / (timespent>0?timespent:1));

if(ul < CURL_OFF_T_MAX/1000)
  data->progress.ulspeed = (ul * 1000 / (timespent_ms>0?timespent_ms:1));
else
  data->progress.ulspeed = (ul / (timespent>0?timespent:1));
```

## curl-166 — Decouple progress reporting from state updates and rate-limit it

### Generic form
Before:
```text
function on_data(p, n):
    p.done += n
    draw(p, floor(p.done * 100 / p.size))        // thousands of times per second
```
After:
```text
function on_data(p, n, now):             // p.drawn_at starts at -INFINITY, p.shown at -1
    p.done += n
    if now - p.drawn_at < 1000:          // ms; "now" from the event loop, not a new clock call
        return
    p.drawn_at = now
    show(p)
function show(p):
    v = 100
    if p.size > 0:
        v = floor(p.done * 100 / p.size)
    if v != p.shown:
        p.shown = v
        draw(p, v)
function on_end(p):
    show(p)                              // the last state always, or it stays at 97%
// simulated, 10 s with 5,000 pieces per second: 11 drawings instead of 50,000
```

### curl 072a8b2955 2007-03-19 · `lib/progress.c` · `Curl_pgrsUpdate`
Signal: a progress update function that returns early when called again within the same second, so one rate limit governs both the statistics recomputation and the notification of observers
Source: https://github.com/curl/curl/commit/072a8b2955 (curl)
Before:
```c
now = Curl_tvnow();
/* ... cheap average speeds ... */

if(data->progress.lastshow == Curl_tvlong(now))
  return 0; /* never update this more than once a second */
data->progress.lastshow = now.tv_sec;

/* ... current-speed window calculation ... */

if(data->progress.flags & PGRS_HIDE)
  return 0;
else if(data->set.fprogress) {
  result = data->set.fprogress(data->set.progress_client, /* ... */);
  return result;
}
/* ... internal meter output ... */
```
After:
```c
now = Curl_tvnow();
/* ... cheap average speeds ... */

/* Calculations done at most once a second, unless end is reached */
if(data->progress.lastshow != Curl_tvlong(now)) {
  data->progress.lastshow = now.tv_sec;
  /* ... current-speed window calculation ... */
} /* Calculations end */

if(!(data->progress.flags & PGRS_HIDE)) {
  if(data->set.fprogress) {
    /* called on every update now */
    result = data->set.fprogress(data->set.progress_client, /* ... */);
    return result;
  }
  /* ... internal meter output ... */
}
```

### curl 4d28a59fc2 2012-04-17 · `src/tool_cb_prg.c` · `tool_progress_cb`
Signal: a progress display callback that recomputes and redraws the whole bar on every invocation even when the progress value has not changed since the last redraw
Source: https://github.com/curl/curl/commit/4d28a59fc2 (curl)
Before:
```c
if(total < 1) {
  /* ... unknown size: print '#' per block ... */
}
else {
  frac = (double)point / (double)total;
  percent = frac * 100.0f;
  barwidth = bar->width - 7;
  num = (int) (((double)barwidth) * frac);
  for(i = 0; i < num; i++)
    line[i] = '#';
  /* ... */
  fprintf(bar->out, format, line, percent);
}
bar->prev = point;
```
After:
```c
if(total < 1) {
  /* ... unknown size: print '#' per block ... */
}
else if(point != bar->prev) {
  frac = (double)point / (double)total;
  percent = frac * 100.0f;
  barwidth = bar->width - 7;
  num = (int) (((double)barwidth) * frac);
  for(i = 0; i < num; i++)
    line[i] = '#';
  /* ... */
  fprintf(bar->out, format, line, percent);
}
bar->prev = point;
```
