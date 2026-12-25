# Trace hook in translated code

Problem: Keep a hook for tracing in translated code, although tracing is switched off nearly all the time.

Search words: patchpoint, nop, invalidation, instrumentation

## Versions

- **A**: every block tests a flag in memory
- **B** `dolphin-073`: the test is left out while translating; when tracing is switched on, all blocks are thrown away and made anew with the hook

## Go straight to

- size: blocks of about four instructions: **B** (`dolphin-073`). Gain over A 1.21-1.22x.

## Notes

- See the path `tracing-that-is-off` for code that was compiled beforehand.
- See the path `translated-loop-in-machine-code` for the way the rest of the program is translated.
- The gain comes from very short blocks. In longer ones one test for each block weighs less.
- Every block must really be made anew when the switch changes, also those that are running.
