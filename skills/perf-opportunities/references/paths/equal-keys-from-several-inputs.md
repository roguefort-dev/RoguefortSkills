# Equal keys from several inputs

Problem: Merge sorted inputs from producers with bounded buffers, and choose an input when several show the same key.

Search words: streaming, distinct, k-way merge

## Versions

- **A**: the input with the lowest number is taken
- **B** `datafusion-112`: the input that was used least since the ties began is taken. Not if rows with equal keys must come in the order of the inputs.
- **C**: the next input behind the last winner is taken. Not if rows with equal keys must come in the order of the inputs.
- **D**: the input with the longest buffer is taken. Not if rows with equal keys must come in the order of the inputs.
- **E** `datafusion-112` + `sqlite-052`: a counter for each input with the number of the run of ties it belongs to. Not if rows with equal keys must come in the order of the inputs.
- **F** `datafusion-112`: a counter for each input, cleared when the key changes. Not if rows with equal keys must come in the order of the inputs.

## Go straight to

- use: ticks for a row with slow producers; hits: 1,000 rows or more of each key (fewest ticks): **B** (`datafusion-112`). Gain over A 1.55-8.0x, C 1.00x, D 1.00x.
  - If rows with equal keys must come in the order of the inputs: **A**.
- use: ticks for a row with slow producers; hits: few or no equal keys (fewest ticks): **A**. Gain over B 1.00x, C 1.00x, D 1.00x.
- use: rows that wait in buffers; hits: 1,000 rows or more of each key (fewest rows): **B** (`datafusion-112`). Gain over A 5.7-120x, C 1.00x, D 1.00x.
  - If rows with equal keys must come in the order of the inputs: **A**.
- use: time of the choice alone, all rows in memory; hits: at most a few equal keys: **A**. Gain over E 1.02-1.13x, F 1.07-1.18x.
- use: time of the choice alone, all rows in memory; hits: about 1,000 rows of each key: **A**. Gain over E 1.17-1.19x, F 1.37-1.38x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- Ticks and buffered rows come from a counted model of the producers.
- The number of the run can wrap. Clear the counters when it does.
- Not exactly the same result: within the order of rows with equal keys.
