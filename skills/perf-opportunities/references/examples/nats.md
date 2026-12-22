# Before/after examples for nats cards (5 cards)

Each `## <card id>` section holds one or more examples. A "Generic form" example is language-neutral pseudocode of the technique; the others are real changes, cut down to the lines that show the technique and distilled from the cited commits, not verbatim. Fetch one card's examples with:
awk '/^## nats-NNN /{p=1;print;next} /^## /{p=0} p' nats.md

## nats-002 — Route events through an index of interested parties instead of scanning all of them

### Generic form
Before:
```text
for h in all_handlers:
    if h.accepts(problem):       # most refuse
        consider(h, problem)
```
After:
```text
on register(h): by_kind[h.kind].append(h)
for h in by_kind[problem.kind]:
    if h.accepts(problem):
        consider(h, problem)
```

## nats-006 — Keep per-segment key summaries and a global first/last-segment index to skip data

### Generic form
Before:
```text
for each segment, for each record from position from:
    if record.key == key: count += 1
```
After:
```text
// each segment keeps: key -> (count, first position, last position)
for each segment:
    if the segment ends before from: continue
    s = segment.summary[key];  if none: continue
    if s.last < from: continue
    if s.first >= from: count += s.count                 // no record is read
    else: scan only the records from .. s.last
```

## nats-065 — Allocate only on the path that needs it

### Opus e17ca256 2014-01-07 · `silk/decode_frame.c` · `silk_decode_frame`
Signal: a stack or heap scratch allocation at the top of a function whose only uses sit inside one conditional branch.
Source: https://github.com/xiph/opus/commit/e17ca256 (BSD-3-Clause)
Before:
```c
VARDECL( opus_int16, pulses );
SAVE_STACK;
L = psDec->frame_length;
ALLOC( psDecCtrl, 1, silk_decoder_control );
ALLOC( pulses, (L + SHELL_CODEC_FRAME_LENGTH - 1) &
               ~(SHELL_CODEC_FRAME_LENGTH - 1), opus_int16 );
if( lostFlag == FLAG_DECODE_NORMAL || /* ... */ )
{
   /* ... uses pulses ... */
} else {
   /* PLC: pulses unused */
}
```
After:
```c
SAVE_STACK;
L = psDec->frame_length;
ALLOC( psDecCtrl, 1, silk_decoder_control );
if( lostFlag == FLAG_DECODE_NORMAL || /* ... */ )
{
   VARDECL( opus_int16, pulses );
   ALLOC( pulses, (L + SHELL_CODEC_FRAME_LENGTH - 1) &
                  ~(SHELL_CODEC_FRAME_LENGTH - 1), opus_int16 );
   /* ... uses pulses ... */
} else {
   /* PLC */
}
```

### Opus 219ff79a 2025-12-17 · `silk/fixed/encode_frame_FIX.c` · `silk_LBRR_encode_FIX`
Signal: a function that allocates a large temporary struct at its top, then uses it only inside an if-block guarded by a feature flag or threshold that is often false.
Source: https://github.com/xiph/opus/commit/219ff79a (BSD-3-Clause)
Before:
```c
VARDECL(silk_nsq_state, sNSQ_LBRR);
SAVE_STACK;

ALLOC(sNSQ_LBRR, 1, silk_nsq_state);
if( psEnc->sCmn.LBRR_enabled && psEnc->sCmn.speech_activity_Q8 > SILK_FIX_CONST( LBRR_SPEECH_ACTIVITY_THRES, 8 ) ) {
    psEnc->sCmn.LBRR_flags[ psEnc->sCmn.nFramesEncoded ] = 1;
    /* Copy noise shaping quantizer state and quantization indices from regular encoding */
    silk_memcpy( sNSQ_LBRR, &psEnc->sCmn.sNSQ, sizeof( silk_nsq_state ) );
    /* ... */
}
RESTORE_STACK;
```
After:
```c
VARDECL(silk_nsq_state, sNSQ_LBRR);
SAVE_STACK;

if( psEnc->sCmn.LBRR_enabled && psEnc->sCmn.speech_activity_Q8 > SILK_FIX_CONST( LBRR_SPEECH_ACTIVITY_THRES, 8 ) ) {
    ALLOC(sNSQ_LBRR, 1, silk_nsq_state);

    psEnc->sCmn.LBRR_flags[ psEnc->sCmn.nFramesEncoded ] = 1;
    /* Copy noise shaping quantizer state and quantization indices from regular encoding */
    silk_memcpy( sNSQ_LBRR, &psEnc->sCmn.sNSQ, sizeof( silk_nsq_state ) );
    /* ... */
}
RESTORE_STACK;
```

## nats-110 — Run small work inline; hand off past a size, count or time budget

### Generic form
Before:
```text
process(items):
    for item in items:
        pool.submit(handle, item)
    pool.wait_all()
```
After:
```text
process(items):
    if estimated_cost(items) <= HANDOFF_COST:
        for item in items: handle(item)  # no queue, no wake-up
        return
    for item in items:
        pool.submit(handle, item)
    pool.wait_all()
```

## nats-166 — Skip over announced payloads and bulk-copy them

### Generic form
Before:
```text
in payload state, for each byte:
    append byte to payload
    if length(payload) == announced: next state
```
After:
```text
in payload state:
    n = min(announced - length(payload), bytes left in input)
    append n input bytes with one copy
    i += n
    if length(payload) == announced: next state
// when the announced length is 0, skip the payload state
```
