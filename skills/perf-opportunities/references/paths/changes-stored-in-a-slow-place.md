# Changes stored in a slow place

Problem: Bring changes of values into a slow store (disk, database, network) so that it holds the last value of each key.

Search words: write-back, debounce, coalesce, flush, dirty

## Versions

- **A**: each change is written at once
- **B** `duckstation-037`: a map holds the last value of each changed key; it is written every 100 ms
- **C** `sqlite-171`: all changes of 100 ms go into one write, older values of a key as well
- **D** `duckstation-037`: the map is written when nothing has changed for 100 ms. Not if a change must be in the store after a known time.
- **E** `kafka-043` + `duckstation-037`: the same, but at the latest 1 s after the first change
- **F** `aeron-032`: a key is written after its 8th change, or 100 ms after its first

## Go straight to

- rate: changes without a pause; use: as few writes as possible (fewest per 1000): **D** (`duckstation-037`). Gain over A 20000x, B 199x, C 199x, E 21x, F 2568-9988x. D stores nothing until a pause comes: take it only if one surely comes soon enough.
  - If a change must be in the store after a known time: **E** (`kafka-043` + `duckstation-037`). Gain over A 952x, B 9.5x, C 9.5x, F 122-476x.
- rate: changes without a pause; use: soon in the store (fewest model ms): **B** (`duckstation-037`). Gain over A 3.0-3.9x, C 1.00-1.04x, D 149-194x, E 7.4-9.6x, F 0.68-1.86x. Slower than F in "10 keys: in the store after, average" (compiled for plain x86-64).
- rate: bursts with seconds of rest between them; use: as few writes as possible (fewest per 1000): **B** (`duckstation-037`). Gain over A 1000x, C 1.00x, D 1.00x, E 1.00x, F 124x.
- rate: bursts with seconds of rest between them; use: soon in the store (fewest model ms): **F** (`aeron-032`). Gain over A 9.3-12x, B 1.45-1.87x, C 1.64-2.3x, D 1.45-3.0x, E 1.45-3.0x.

## Notes

- This is a count in a model: a write is taken as 1 ms plus a little for each value. Put in the times of your store.
- What is not in the store yet is lost in a crash. If a change must not be lost, wait for its write, or join the writes of several callers.
- D never writes while changes keep coming.
- Only A and C bring every single change to the store; the others leave out values that were replaced.
- F stores keys at different times, so the store can hold a mixture of values that never stood side by side. If keys belong together, write them in one step (B to E).
- Not exactly the same result: within the time until a change is in the store; all end with the same values.
