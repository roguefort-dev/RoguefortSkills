# Keys of a request on other threads

Problem: Answer a request for several keys when each part of the keys belongs to one thread.

Search words: fan-out, sharding, mget

## Versions

- **A**: a message to the owner of each key, one after the other, also for the own keys
- **B** `netty-012`: own keys are looked up directly; one message after the other for the rest
- **C** `netty-012`: own keys directly; all messages leave before the first answer is awaited, still one for each key
- **D** `rocksdb-132` + `netty-012`: one message with all its keys for each owner, but the owners are asked in turn
- **E** `dragonfly-084` + `netty-012`: one message for each owner, all sent before the first answer is awaited; own keys directly
- **F** `dragonfly-084`: one message for each owner, all sent at once; the own keys go through the own queue too
- **G**: no messages: a lock for each part, and the thread that has the request looks up all keys. Not if only the owner may touch its part.
- **H**: no messages: the keys are sorted by part first, and the lock of each part is taken once for all its keys. Not if only the owner may touch its part.

## Go straight to

- size: 1 key in a request: **G**. Gain over A 4.9-567x, B 4.6-542x, C 4.5-541x, D 4.5-546x, E 4.5-535x, F 5.1-555x, H 0.93-1.42x.
  - If only the owner may touch its part: **A**. Gain over B 0.89-1.01x, C 0.92-1.00x, D 0.92-1.04x, E 0.91-1.02x, F 0.97-1.27x. Slower than B in "1 keys, owners watch their queue" (compiled for plain x86-64).
- size: 4 to 16 keys in a request; threads: one thread asks at a time: **G**. Gain over A 23-665x, B 21-669x, C 7.2-146x, D 8.4-534x, E 4.7-175x, F 4.8-169x, H 1.87-4.1x.
  - If only the owner may touch its part: **F** (`dragonfly-084`). Gain over A 1.54-47x, B 1.45-39x, C 0.81-2.4x, D 1.22-12x, E 0.95-1.51x. Slower than C in "4 keys, owners watch their queue" (compiled for plain x86-64).
- size: more than 100 keys in a request; threads: one thread asks at a time: **G**. Gain over A 30-922x, B 27-926x, C 6.9-20x, D 2.2-33x, E 1.36-9.7x, F 1.39-9.6x, H 0.80-1.60x. Slower than H in "128 keys, owners busy with their own part" (compiled with AVX-512).
  - If only the owner may touch its part: **F** (`dragonfly-084`). Gain over A 14-103x, B 13-106x, C 1.93-7.7x, D 1.28-3.6x, E 0.96-1.01x.
- size: 4 to 16 keys in a request; threads: all threads have requests at the same time: **H**. Gain over A 5.2-17x, B 5.2-16x, C 4.3-13x, D 3.8-4.6x, E 2.9-3.9x, F 2.9-3.9x, G 0.99-3.6x.
  - If only the owner may touch its part: **F** (`dragonfly-084`). Gain over A 1.53-4.5x, B 1.53-4.2x, C 1.27-3.3x, D 1.07-1.40x, E 0.94-1.00x.
- size: more than 100 keys in a request; threads: all threads have requests at the same time: **H**. Gain over A 36-52x, B 33-52x, C 18-26x, D 2.8-7.4x, E 2.1-4.2x, F 2.1-4.2x, G 7.9-9.9x.
  - If only the owner may touch its part: **F** (`dragonfly-084`). Gain over A 12-17x, B 12-16x, C 6.2-8.5x, D 1.33-1.80x, E 0.91-1.00x.
- Anything else: **F** (`dragonfly-084`), the best over all measured cases without special needs. Gain over A 0.79-103x. Slower than A in "1 keys, owners watch their queue" (compiled with AVX-512).

## Notes

- Under the locks of G and H stood only lookups here. Longer work under a lock keeps everybody else waiting.
- If owners send requests too, an owner that waits for answers must go on serving its own queue, or two owners that ask each other wait for ever.
