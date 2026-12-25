# Work buffer of changing size

Problem: Give each job a work buffer of the size it asks for; the sizes change from job to job.

Search words: scratch, arena, size class, capacity

## Versions

- **A**: one container is set to the size of each job; bytes that are added are cleared
- **B**: the container is emptied and set to the size again, so that all of it is cleared for each job
- **C** `curl-060`: a container that only grows, and a slice of it for the job
- **D** `curl-060` + `haproxy-066` + `dav1d-070`: a buffer that only grows and is never cleared; to grow it the old one is freed and a new one allocated. Not if a job reads bytes that it has not written.
- **E** `ffmpeg-199` + `haproxy-066`: the same, but it grows to half more than was asked for. Not if a job reads bytes that it has not written.
- **F**: a new buffer for each job, cleared by hand
- **G** `dav1d-070`: a new buffer for each job, asked for as zeroed memory
- **H** `haproxy-066`: a new buffer for each job that is not cleared. Not if a job reads bytes that it has not written.

## Go straight to

- shape: the size changes from job to job: **C** (`curl-060`). Gain over A 1.09-1.88x, B 1.25-1.90x, D 0.94-1.01x, E 0.97-1.06x, F 1.64-11x, G 1.58-13x, H 1.37-9.9x.
- shape: all jobs have the same size: **A**. Gain over B 1.25-1.90x, C 1.00-1.01x, D 1.00x, E 1.00x, F 1.85-3.9x, G 1.89-4.3x, H 1.53-3.2x.
- Anything else: **C** (`curl-060`), the best over all measured cases without special needs. Gain over A 0.99-1.88x.

## Notes

- C to E keep the largest size that was ever asked for. Free the buffer after a job far above the usual size.
- A and C hand out bytes of the last job where nothing was added. If a job needs zeros, only B, F and G give them.
- New buffers came from the heap of Windows. Another allocator can differ.
