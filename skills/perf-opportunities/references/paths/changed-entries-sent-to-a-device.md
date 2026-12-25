# Changed entries sent to a device

Problem: Bring a dense array of entries on a device up to date when some entries changed.

Search words: upload, dirty, scatter, sparse update, gpu

## Versions

- **A**: the whole array is sent
- **B** `bevy-141`: the changed entries are sent packed, with a list of their places; a short program on the device writes them there
- **C**: pages of 4 KB with a changed entry are sent whole

## Go straight to

- rate: up to about a third of the entries change, spread over the array; use: the bytes sent count (fewest bytes): **B** (`bevy-141`). Gain over A 2.3-692x, C 2.3-69x.
- rate: all entries change; use: the bytes sent count (fewest bytes): **A**. Gain over B 1.63x, C 1.00x.

## Notes

- See the path `mirror-of-a-changing-table` if the time to make the array counts.
- Sending pages pays only if changed entries lie side by side; here they are spread.
- Two changes for one place in the same list must not run side by side on the device.
