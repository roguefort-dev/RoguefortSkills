# fasthttp — technique cards (4)

Each card is 7 lines, or 8 when it has a "Where it doesn't help" line. Fetch one with: grep -A 7 "^### fasthttp-NNN " fasthttp.md

### fasthttp-025 — Hold small files in memory, with a limit
Lens: caching · Source: fasthttp
Principle: When a small file enters the cache, read it whole and close it. Limit both the size of a file and the number of files.
Why it is faster: Serving it needs no file read, and header and content can leave in one write. No file handle is occupied.
Applies elsewhere: Web / backend: icons, scripts, style sheets • Native / systems: small include or shader files • Audio / DSP / graphics: short one-shot samples • Embedded: small web pages on a device
Watch out: Multiply both limits to see the largest memory use. A change of the file appears only when the entry expires.
Seen in fasthttp: c997615ad9 2026-10-03 Files up to 8 KiB are kept in memory. From a directory 1,499 to 809 ns, through the file system interface 2,132 to 795 ns, small gzip files 1,718 to 1,072 ns; 64 KiB without cache unchanged. Over TCP with 16 requests in flight 33.3% more requests per second, with one at a time 2.8% more.
Where it doesn't help: for files of 64 KB and more: use `victoriametrics-097` (Read through the mapping when the page is in memory, else by a system call); the size limit leaves them out, 1.00-1.13x over a kept handle; mapped files gave 1.66-1.96x • when small and large files are mixed: use `victoriametrics-097` (Read through the mapping when the page is in memory, else by a system call); it gained only 1.17-1.28x; mapped files gave 1.40-1.58x, but keep all handles

### fasthttp-047 — Carry "start of a part" from byte to byte with a shift
Lens: simd · Source: fasthttp
Principle: To write names as "Content-Type", a letter is upper case if the byte before it was a dash. A mask of all dashes in the word, shifted by one byte, marks the starts. The last lane is carried to the next word.
Why it is faster: The state that a byte loop keeps in a variable becomes a shift, so all lanes are decided at once and the branches on dashes vanish.
Applies elsewhere: Web / backend: canonical header names • Native / systems: title case in text tools • Audio / DSP / graphics: display names of presets • Embedded: name normalising in gateways
Watch out: Collect the last bytes in a register, by shifts or two overlapping loads; copying them through a small array took away the gain on short names. With 8-byte words use the same constants repeated.
Seen in fasthttp: 3506b7a3b3 2026-12-19 Header names were brought to canonical form by words: 44% and 47% less time in one benchmark, 33% and 31% in another, 6.9% less for reading a request header. Names of 4 to 7 bytes use two overlapping 4-byte loads.
Where it doesn't help: for names already in title or lower case, if the tail is copied through a small array: use `curl-090` (Byte-indexed decode tables that carry validity in spare bits); the byte loop ran 1.02-1.18x faster and tables gave 1.54-2.12x; two overlapping loads for the tail gave 1.94-6.84x

### fasthttp-055 — Keep the last bytes sent instead of a live compressor
Lens: memory-layout · Source: fasthttp
Principle: To let each message refer to earlier ones, store only the last few KB of the text per connection. A shared compressor starts with this as its dictionary.
Why it is faster: A live compressor holds its search tables per connection. The tail is a small part of that, and most of the gain in size remains.
Applies elsewhere: Web / backend: compressed websocket messages • Native / systems: log or record compression by block • Audio / DSP / graphics: delta coding of control data • Embedded: radio links with little RAM
Watch out: Loading the dictionary costs time for each message. The receiver must keep at least as much history, and both sides must drop it at the same point.
Seen in fasthttp: d806059f96 2026-11-11 In the websocket package compression is an option, off by default. Compressors are shared; in the mode where messages may refer back to earlier ones, a connection keeps only the last 4 KiB it sent and the last 32 KiB it received.
Where it doesn't help: when speed matters more than memory: a live compressor ran 1.33-25x faster • with few connections and short kept text, 16 connections and 1 KB: 37.3 instead of 33.5% of the bytes were sent

### fasthttp-068 — Estimate the final size from what is done so far
Lens: allocation · Source: fasthttp
Principle: When input length and progress are known, the output so far gives the ratio. Allocate for the rest with that ratio plus a small reserve instead of doubling.
Why it is faster: Doubling can end at almost twice the need, and the sum of all steps is allocated and copied. A good estimate needs few steps.
Applies elsewhere: Web / backend: reading bodies of known length • Native / systems: encoders and serializers • Audio / DSP / graphics: rendering files of known duration • Embedded: unpacking to external RAM
Watch out: The ratio of the first block can mislead. Always grow by at least a fixed part, or many tiny steps become quadratic.
Seen in fasthttp: 3f70cc0d1a 2026-11-14 Sizes websocket buffers by the end of the frame or by the ratio so far. Before, 70,000 bytes were read into a 256 KiB buffer and 1.2 MB into 4 MiB.
Where it doesn't help: for small results of about 10 KB: doubling ran 1.02-1.30x faster • when the first part packs much better or worse than the rest: with a dense first quarter doubling ran 2.5-2.63x faster at 4 MB • when the size stands in a header: use `h2o-046` (Size buffers from what you already know: per-use defaults, declared lengths, last capacity); taking it from there gave 1.11-1.58x over doubling in every case
