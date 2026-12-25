# Indent of each line

Problem: Write the indent, a run of equal bytes of varying length, in front of each line of generated text.

Search words: memset, padding

## Versions

- **A**: the bytes are appended one after the other, each with a test for room
- **B** `pcsx2-042`: one call that extends the text by a run of equal bytes
- **C**: a slice of a constant text of 128 such bytes is appended
- **D** `simdjson-026`: always 16 bytes are written into spare room, then the length grows by the real count; a longer run goes to the general fill
- **E** `simdjson-026`: the same with 32 bytes
- **F** `dav1d-048`: two overlapping stores of 2, 4, 8 or 16 bytes, chosen by the length of the run; more than 32 bytes go to the general fill

## Go straight to

- size: runs of 0 to about 12 bytes: **D** (`simdjson-026`). Gain over A 1.39-1.83x, B 1.62-1.92x, C 1.68-1.90x, E 0.98-1.02x, F 1.22-1.33x.
- size: runs of up to 80 bytes: **E** (`simdjson-026`). Gain over A 1.91-2.4x, B 1.08-1.11x, C 1.04-1.10x, D 1.05-1.07x, F 1.02-1.07x.
- Anything else: **E** (`simdjson-026`), the best over all measured cases without special needs. Gain over A 1.37-2.4x.

## Notes

- D and E write past the end of the run. The buffer needs 16 or 32 free bytes there, so test for that room and not only for the length of the run.
- C fails for a run that is longer than its constant text; send such a run to B.
