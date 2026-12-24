# Lens: batch-processing (9 techniques)

Vectorised execution: batch-at-a-time loops, per-batch checks, typed arrays over boxed values.

Format: `id | title | principle (first sentence)`. `[path: x]` names the page of `../paths/` where the technique was measured against others for the same problem; a line without it was not compared. The id prefix names the cards file: `../cards/<prefix>.md`.

- duckdb-108 | Process data a cache-sized batch at a time, and keep batches full | Run every operator over a fixed-size batch (around 1-2K values per column) instead of one item at a time. (also: Tantivy, LMDB, Polars, VictoriaMetrics, Lucene, Velox, Apache Arrow) [path: group-numbers-of-mixed-columns]
- duckdb-109 | Specialize the inner loop per case at compile time | Turn per-element runtime questions (is the input constant? (also: mold, Jolt Physics, Eigen, Velox, CPython, Csound) [path: arithmetic-with-constant-columns]
- duckdb-110 | Check once per batch, then run a check-free loop (no-NULL and dense fast paths) | Decide per batch, or per plan from statistics, whether the slow cases can occur at all: any NULLs, a selection, an incomplete coverage. (also: Velox, Apache Arrow, NumPy) [path: arithmetic-with-constant-columns, quoted-length-of-a-text-column, utf-8-test-of-a-text-column]
- duckdb-111 | Let batches carry cheap encodings, read through one zero-copy accessor | Allow a batch to be flat, constant (one value), a sequence (start plus step) or a dictionary (indices into another vector). (also: Velox) [path: arithmetic-with-constant-columns, constant-for-an-array-argument]
- duckdb-112 | Compute once for constant inputs | If every input to a deterministic operation is constant across the batch, evaluate it once and emit a constant result. (also: Polars, Embree) [path: arithmetic-with-constant-columns]
- duckdb-113 | Keep hot paths on raw typed arrays, not boxed dynamic values | A generic tagged value object (type tag + union + owned string) per element costs allocation, type dispatch and conversion. (also: Polars, Apache Arrow)
- duckdb-114 | Split mixed per-row work into tight single-purpose passes | Instead of one loop that hashes, branches on state kind, checks NULLs and updates structures per row, first classify rows into selection vectors or compute an intermediate array. (also: QuestDB)
- duckdb-115 | Use SIMD and SWAR (8 bytes per register) for byte scanning, and lean on vectorized libraries | Classify or search 8 (SWAR) or 16-64 (SIMD) bytes per instruction with bit tricks or vector compares, and drop to per-byte logic only for flagged positions. (also: CPython)
- liquiddsp-071 | Implement bulk writes as contiguous block copies, not repeated single pushes | A function that writes an array into a buffer should copy the largest contiguous run up to the next wrap or compaction point with one memory copy, instead of calling the single-element append routine in a loop.
