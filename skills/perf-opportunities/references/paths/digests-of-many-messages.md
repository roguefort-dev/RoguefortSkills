# Digests of many messages

Problem: Compute the SHA-256 digests of a group of messages.

Search words: multi-buffer, lanes, transpose

## Versions

- **A**: one message after the other, plain code
- **B** `ppsspp-240`: eight messages at once, one in each lane of the vectors; the rest of the group one by one. Needs AVX2.
- **C** `ppsspp-240` + `jolt-042`: the same, and the last group is filled up with empty messages. Needs AVX2.
- **D** `ppsspp-240` + `jolt-042`: the same, and the messages are sorted by length first. Needs AVX2.
- **E** `ppsspp-240`: a lane takes the next message as soon as its own is done. Needs AVX2.
- **F** `envoy-103`: the digest instructions of the processor, one message after the other. Not if the processor has no instructions for this digest.

## Go straight to

- size: 1 to 3 messages: **F** (`envoy-103`). Gain over A 3.9-5.2x, B 3.8-5.2x, C 1.39-6.6x, D 1.49-6.8x, E 1.26-6.4x.
  - If the processor has no instructions for this digest: **E** (`ppsspp-240`). Gain over A 0.80-3.2x, B 0.80-3.2x, C 1.00-1.22x, D 1.01-1.46x. Slower than A in "1 messages of 1,000 bytes, per byte" (compiled for plain x86-64), B in "1 messages of 1,000 bytes, per byte" (compiled for plain x86-64).
    - On a processor without AVX2: **A**.
- size: 8 messages or another multiple of 8, or 64 and more; shape: all of the same length: **B** (`ppsspp-240`). Gain over A 5.4-8.6x, C 1.00x, D 1.01-1.26x, E 1.00-1.11x, F 1.21-1.88x.
  - On a processor without AVX2: **F** (`envoy-103`). Gain over A 4.1-5.2x.
    - If the processor has no instructions for this digest: **A**.
- size: about 12 messages; shape: all of the same length: **E** (`ppsspp-240`). Gain over A 4.2-6.2x, B 1.93-2.6x, C 0.96-1.05x, D 0.98-1.15x, F 0.88-1.43x. Slower than F in "12 messages of 1,000 bytes, per byte" (compiled for plain x86-64).
  - On a processor without AVX2: **F** (`envoy-103`). Gain over A 4.1-5.2x.
    - If the processor has no instructions for this digest: **A**.
- size: 8 to 12 messages; shape: lengths from 32 to 8,000 bytes: **F** (`envoy-103`). Gain over A 4.8-5.3x, B 1.63-3.2x, C 1.63-2.9x, D 1.60-2.5x, E 1.31-2.5x.
  - If the processor has no instructions for this digest: **E** (`ppsspp-240`). Gain over A 2.1-3.6x, B 0.98-1.84x, C 0.98-1.43x, D 0.99-1.23x.
    - On a processor without AVX2: **A**.
- size: 64 messages or more; shape: lengths from 32 to 8,000 bytes: **E** (`ppsspp-240`). Gain over A 4.6-7.5x, B 2.4-2.9x, C 2.3-2.9x, D 0.97-0.98x, F 0.87-1.59x. Slower than F in "64 messages of 32 to 8,000 bytes, per byte" (compiled for plain x86-64).
  - On a processor without AVX2: **F** (`envoy-103`). Gain over A 5.2-5.3x.
    - If the processor has no instructions for this digest: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `cipher-stream-over-a-message` if the messages are encrypted and not hashed.
- Ask the processor at run time which of these instructions it has.
