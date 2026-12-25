# Flags set back in each round

Problem: Set a flag of every element back to its default before the real values are computed.

Search words: memset, epoch

## Versions

- **A**: a loop writes flag and change stamp of each element
- **B** `sqlite-157`: flag and stamp are written only if the flag is not at its default
- **C** `bevy-080`: the whole column of flags is filled at once, and the stamps stay as they are. Not if somebody has to learn from the stamp that the flag was set back.
- **D** `bevy-080`: the flags are bits, and whole words are cleared. Not if somebody has to learn from the stamp that the flag was set back. Needs a storage order of its own.

## Go straight to

- size: any: **D** (`bevy-080`). Gain over A 94-581x, B 67-387x, C 1.64-8.9x.
  - If somebody has to learn from the stamp that the flag was set back: **B** (`sqlite-157`). Gain over A 1.07-1.50x.

## Notes

- See the path `record-with-one-busy-field` if the flag gets a real value that shares its stamp with another field.
- For B no flag was set, its best case. A mix of set and unset flags was not timed.
- With D, two threads must not write flags of the same word.
- Not exactly the same result: within the stamps: B stamps only flags that were set, C and D stamp nothing.
