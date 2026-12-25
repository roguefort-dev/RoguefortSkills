# Records built in uncached memory

Problem: Build a list of records of 64 bytes, with a header that counts them, in memory that a device reads.

Search words: command buffer, write combining, staging, instance data

## Versions

- **A**: fields are written one by one in place; bits are added to a word that was written already, and the count in the header is raised for each record
- **B** `duckstation-012`: each word is put together in registers and written once, in the order of the code; the count is written at the end
- **C** `duckstation-012` + `duckstation-079`: the same, but the words are written in the order of their addresses
- **D** `duckstation-012`: the whole list is built in ordinary memory and then copied
- **E** `duckstation-012` + `pcsx2-054`: the same, but copied with streaming stores
- **F** `duckstation-012` + `pcsx2-054`: each record is built in a local variable of 64 bytes and written with streaming stores

## Go straight to

- use: the memory is mapped as write-combining: **B** (`duckstation-012`). Gain over A 46-324x, C 0.99-1.00x, D 1.06-2.3x, E 1.05-2.4x, F 0.92-1.00x.
- use: ordinary memory: **B** (`duckstation-012`). Gain over A 1.23-1.49x, C 1.00-1.02x, D 1.22-1.71x, E 2.3-5.4x, F 0.96-4.5x.
- Anything else: **B** (`duckstation-012`), the best over all measured cases without special needs. Gain over A 1.23-324x.

## Notes

- Every version needs a fence before the device is told to look: ordinary writes to such memory wait in buffers, too, and can arrive in another order. Streaming stores also need addresses that are a multiple of 16.
- Real write-combining memory of Windows was used, but no device read it.
- Look for hidden reads of such memory: adding bits to a word, a counter, a comparison before a write.
