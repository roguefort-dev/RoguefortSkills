# Fields deleted by name from a list

Problem: Fill a list with the header fields of a request, delete all fields with certain names, and read the rest.

Search words: multimap, http, hash table, tombstone

## Versions

- **A**: each hit moves the rest of the list down by one; each field owns its texts, which are freed
- **B** `envoy-011`: one pass for each name moves the fields that stay to the front; the texts are freed
- **C** `duckdb-078`: each hit moves the rest down, but deleted fields go behind the end and keep their buffers for the next request
- **D** `envoy-011` + `duckdb-078`: one pass for each name swaps the fields that stay to the front; the others keep their buffers behind the end
- **E** `aeron-006` + `duckdb-078`: a deleted field is swapped with the last one; buffers are kept. Not if the other fields must stay in order.
- **F** `duckdb-063` + `duckdb-078`: all texts lie in one block that is kept; the list holds only their places, and one pass for each name removes places

## Go straight to

- size: any: **F** (`duckdb-063` + `duckdb-078`). Gain over A 3.8-7.4x, B 3.4-4.5x, C 0.97-4.7x, D 0.96-1.18x, E 0.93-1.09x.

## Notes

- C, D and E keep the memory of the longest request they have seen in each slot; give it back from time to time.
- In F the texts of deleted fields stay in the block until the next request.
- Old texts stay in the buffers of C to F: wipe them if they were secret.
