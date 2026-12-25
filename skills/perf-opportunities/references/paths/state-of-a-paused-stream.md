# State of a paused stream

Problem: Store the state of a search over a stream between two pieces of data, and load it when the next piece comes.

Search words: resumable, checkpoint, regex

## Versions

- **A**: all words of the state are stored as they are
- **B** `vectorscan-047`: the mask of active counters is stored, then only the counters that are active
- **C** `vectorscan-097`: a place is stored as its distance from the present position in two bytes; everything beyond a limit is stored as the limit. Not if it matters how far back a place lies beyond a fixed limit.
- **D** `vectorscan-117`: of each word only the bits that can be set at all are gathered and stored. Needs BMI2.
- **E** `vectorscan-115`: of the large set of bits only the blocks that are marked as valid are stored
- **F** `re2-002` + `lz4-015`: one byte says that the stream can report nothing more; nothing else is stored then. Not if a finished stream can start again.
- **G** `re2-002` + `lz4-015` + `vectorscan-047` + `vectorscan-097` + `vectorscan-115` + `vectorscan-117`: all of these together. Needs BMI2. Not if it matters how far back a place lies beyond a fixed limit. Not if a finished stream can start again.

## Go straight to

- rate: at most 4 of 32 counters are active; use: the time counts: **B** (`vectorscan-047`). Gain over A 1.12-1.51x, C 1.37-2.1x, D 1.65-2.8x, E 1.02-1.20x, F 0.99-1.54x, G 1.02-1.97x.
- rate: about 28 of 32 counters are active; use: the time counts: **A**. Gain over B 1.16-1.35x, C 1.06-1.22x, D 1.22-1.40x, E 1.05-1.22x, F 0.93-1.01x, G 1.76-2.1x.
- use: the size of a stored state counts (fewest bytes): **G** (`re2-002` + `lz4-015` + `vectorscan-047` + `vectorscan-097` + `vectorscan-115` + `vectorscan-117`). Gain over A 2.4-16x, B 2.2-7.4x, C 1.37-9.0x, D 2.1-14x, E 2.3-12x, F 2.4-13x.
  - On a processor without BMI2: **C** (`vectorscan-097`). Gain over A 1.73x, B 0.79-1.61x, E 1.27-1.67x, F 0.89-1.74x. Slower than B in "quiet streams: size of a stored state" (compiled for plain x86-64), F in "half of the streams are over: size of a stored state" (compiled for plain x86-64).
    - If it matters how far back a place lies beyond a fixed limit: **B** (`vectorscan-047`). Gain over A 1.08-2.2x, E 1.04-1.62x, F 1.08-2.2x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- After loading with B or E the places of idle counters and invalid blocks hold old values: only the masks say what may be read.
- C stores distances, so the position in the stream at the time of the save must be known when the state is loaded.
- Without BMI2 a loop over the bits of D gives the same bytes; its time was not measured.
- Test the length and the counts of a stored state before loading if it can come from outside.
- Between 4 and 28 active counters nothing was measured. B pays only if it has something to leave out.
- Not exactly the same result: within the stored bytes, which differ; the reports afterwards are the same.
