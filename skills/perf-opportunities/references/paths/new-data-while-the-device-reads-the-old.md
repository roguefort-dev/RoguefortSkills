# New data while the device reads the old

Problem: The host has new input for a kernel while an earlier job on the device still reads the old one. The time is how long the host is held up.

Search words: upload, in flight, double buffering, staging

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the host waits for the earlier job, then overwrites the buffer in device memory
- **B** `duckstation-172` + `ffmpeg-249`: the host writes to a staging buffer; the copy stands in the queue behind the earlier job
- **C** `ncnnvk-029`: the host writes into another buffer in device memory that no job uses, and the next job reads that one. Not if there is no room for a second buffer the host can write.

## Go straight to

- size: any: **B** (`duckstation-172` + `ffmpeg-249`). Gain over A 38x, C 1.53x.

## Notes

- See the path `data-sent-to-a-kernel` if the device is idle.
