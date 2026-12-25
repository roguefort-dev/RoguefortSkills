# Latest state handed to another thread

Problem: One thread writes a record again and again; another reads the newest one from time to time.

Search words: seqlock, triple buffer, snapshot, lock-free

## Versions

- **A**: reader and writer copy the record under a lock
- **B** `dolphin-297`: the same with a lock that waits in a loop
- **C** `tokio-087`: the reader takes the lock only if a version number has moved
- **D** `postgresql-153`: the writer counts before and after the copy; the reader copies again if the count was odd or has moved
- **E** `csound-072`: three places; writer and reader exchange the number of their place with the middle one. Not if there are several readers.
- **F** `rocksdb-163`: each record is written into new memory and a pointer to it is exchanged. Not if there are several readers.

## Go straight to

- use: the time of the reader counts; size: small records, or a pause between two writes: **D** (`postgresql-153`). Gain over A 0.79-2.1x, B 0.74-1.73x, C 0.78-3.4x, E 0.76-1.49x, F 0.73-2.7x. Slower than A in "4096 bytes, write every 2000 ns, read every 20000 ns: a read" (compiled with AVX-512), B in "4096 bytes, write every 2000 ns, read every 20000 ns: a read" (compiled with AVX-512), C in "4096 bytes, write every 2000 ns, read every 20000 ns: a read" (compiled with AVX-512), E in "16 bytes, write every 50 ns, read every 1000 ns: a read" (compiled with AVX-512), F in "4096 bytes, write every 2000 ns, read every 20000 ns: a read" (compiled with AVX-512).
- use: the time of the writer counts: **D** (`postgresql-153`). Gain over A 0.76-4.4x, B 0.83-1.13x, C 0.90-4.6x, E 0.75-1.14x, F 1.32-18x. Slower than A in "4096 bytes, write every 50000 ns, read every 1000 ns: a write" (compiled for plain x86-64), B in "4096 bytes, write every 50000 ns, read every 1000 ns: a write" (compiled for plain x86-64), E in "4096 bytes, write every 50 ns, read every 1000 ns: a write" (compiled for plain x86-64).
- use: the slowest reads count; size: records of about 4 KB: **C** (`tokio-087`). Gain over A 0.91-1.72x, B 0.74-1.37x, D 1.10-11517x, E 0.80-1.29x, F 0.66-1.30x. Slower than B in "4096 bytes, write every 2000 ns, read every 20000 ns: slow reads" (compiled with AVX-512), E in "4096 bytes, write every 2000 ns, read every 20000 ns: slow reads" (compiled with AVX-512), F in "4096 bytes, write every 50 ns, read every 1000 ns: slow reads" (compiled for plain x86-64).
- use: the time of the reader counts; size: records of about 4 KB that are written almost without a pause: **B** (`dolphin-297`). Gain over A 1.28-1.40x, C 1.06-1.09x, D 2800-4443x, E 1.04-1.23x, F 1.03-1.20x.
- use: the slowest reads count; size: records of about 16 bytes: **E** (`csound-072`). Gain over A 0.88-4.1x, B 0.52-2.6x, C 1.11-6.6x, D 0.73-3.6x, F 0.46-5.5x. Slower than A in "16 bytes, write every 50000 ns, read every 1000 ns: slow reads" (compiled with AVX-512), B in "16 bytes, write every 50000 ns, read every 1000 ns: slow reads" (compiled with AVX-512), D in "16 bytes, write every 2000 ns, read every 20000 ns: slow reads" (compiled for plain x86-64), F in "16 bytes, write every 50000 ns, read every 1000 ns: slow reads" (compiled with AVX-512).
  - If there are several readers: **B** (`dolphin-297`). Gain over A 1.01-1.83x, C 1.03-2.9x, D 0.60-2.2x. Slower than D in "16 bytes, write every 2000 ns, read every 20000 ns: slow reads" (compiled for plain x86-64).
- use: the slowest reads count; size: records of about 256 bytes: **B** (`dolphin-297`). Gain over A 1.03-1.55x, C 1.07-2.3x, D 0.91-2.4x, E 0.69-1.62x, F 1.11-2.1x. Slower than E in "256 bytes, write every 50 ns, read every 1000 ns: slow reads" (compiled with AVX-512).
- Anything else: **B** (`dolphin-297`), the best over all measured cases without special needs. Gain over A 0.80-4.4x. Slower than A in "4096 bytes, write every 50000 ns, read every 1000 ns: a write" (compiled with AVX-512).

## Notes

- With records of about 4 KB and less than a copy's time between two writes, the reader of D copies hundreds of times or never ends; between cores without a common cache this already happens with a pause of 400 ns.
- In E the reader looks at the record in its place; it stays valid until the next read.
- D copies a record while it may be written: its words must be read and written as atomic values, and used only after the count was checked.
- With several writers, those of D must take a lock among themselves; E and F allow only one.
- Not exactly the same result: within which of the newest records a read sees.
