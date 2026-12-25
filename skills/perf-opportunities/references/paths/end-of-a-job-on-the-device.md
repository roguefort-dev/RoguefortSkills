# End of a job on the device

Problem: The host hands a job to a graphics processor and must know as soon as possible that it has ended. The time is the delay from the end of the job to the notice.

Search words: fence, busy wait, latency, vkwaitforfences

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: the host sleeps on the fence of the job
- **B**: the host asks for the state of the fence until it is set. Not if a processor core cannot be kept busy.
- **C**: a fence behind the first 80% of the job; the host sleeps on it, then asks for the last one. Not if a processor core cannot be kept busy.
- **D**: the same with a fence behind 96%. Not if a processor core cannot be kept busy.
- **E** `rocksdb-173` + `tokio-018`: the host asks for a short time, then sleeps on the fence. Not if a processor core cannot be kept busy.
- **F** `duckstation-117`: the host sleeps by the clock for the length of the last job less a margin, then asks. Not if a processor core cannot be kept busy.

## Go straight to

- size: any: **C**. Gain over A 1.31-1.35x, B 1.12-1.14x, D 0.88-1.19x, E 1.22-1.46x, F 1.01-1.10x. Slower than D in "job of about 5 ms".
  - If a processor core cannot be kept busy: **A**.

## Notes

- The delay is a few hundredths of a millisecond in every version. If nothing waits for exactly that moment, sleep on the fence (A): a run of jobs as a whole took the same time, and the others keep a core busy for a part or all of the job.
