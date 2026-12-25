# Urgent job behind long work

Problem: A program hands long work that is due later and a short job whose result it needs now to a graphics processor. The time is the wait for the result of the short job.

Search words: compute queue, priority, latency, frame deadline

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the long work is handed over first, the urgent job behind it
- **B** `x264-087`: the urgent job is handed over first, and the long work after it. Not if the long work does not fit between two urgent jobs.
- **C** `rocksdb-178`: the long work is handed over first, but to a second compute queue. Not if the device has no second queue for compute work.
- **D** `x264-087`: after each urgent job only a tenth of the long work is handed over

## Go straight to

- use: both jobs are at hand together, and nothing urgent follows soon: **B** (`x264-087`). Gain over A 22x, C 1.63x.
  - If the long work does not fit between two urgent jobs: **C** (`rocksdb-178`). Gain over A 14x.
    - If the device has no second queue for compute work: **A**.
- use: an urgent job comes every few milliseconds, while the long work still runs: **D** (`x264-087`). Gain over A 20x, B 13x, C 1.20x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `small-copy-after-each-large-step` if the short job is a copy that belongs to each step.
- See the path `end-of-a-job-on-the-device` if only the notice of the end is late.
- With several urgent jobs the time is that of the slowest one.
- D needs long work that can be cut, and enough urgent jobs or pauses until it is due.
- With C both jobs share the device, so each runs a little longer than alone.
