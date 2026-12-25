# Small key and value in one object

Problem: A store keeps millions of entries with a short key and a value, each as an object of its own that is read, replaced and freed.

Search words: redis, small object, memory footprint, embedded string

## Versions

- **A**: the object points to a block with the key and to a block with the value
- **B** `envoy-044`: the key lies in the object, the value in a block of its own
- **C** `redis-060`: if all fits into 128 bytes, the value lies in the object too, and the pointer to it stays there. Not if the address of an object must stay the same when its value is replaced, or several objects share one value.
- **D** `redis-060` + `sqlite-055`: the same, but the value takes the place of the pointer, and a flag or the length tells which it is. Not if the address of an object must stay the same when its value is replaced, or several objects share one value.

## Go straight to

- use: making entries; size: values of up to 40 bytes: **C** (`redis-060`). Gain over A 1.76-2.5x, B 1.33-1.85x, D 0.93-1.15x.
  - If the address of an object must stay the same when its value is replaced, or several objects share one value: **B** (`envoy-044`). Gain over A 1.30-1.40x.
- use: reading or replacing; size: 2,000 entries, values of up to about 100 bytes: **A**. Gain over B 0.87-1.05x, C 0.83-1.22x, D 0.85-1.28x. Slower than B in "2000 entries, values of 8 bytes, read" (compiled for plain x86-64), C in "2000 entries, values of 8 bytes, read" (compiled for plain x86-64), D in "2000 entries, values of 100 bytes, replace the value" (compiled for plain x86-64).
- use: reading or replacing; size: 500,000 entries, values of up to 40 bytes: **C** (`redis-060`). Gain over A 1.36-1.77x, B 1.22-1.42x, D 0.86-1.14x. Slower than D in "500000 entries, values of 8 bytes, replace the value" (compiled with AVX-512).
  - If the address of an object must stay the same when its value is replaced, or several objects share one value: **B** (`envoy-044`). Gain over A 1.01-1.28x.
- size: values of 1,000 bytes: **A**. Gain over B 0.93-1.04x, C 0.90-1.05x, D 0.93-1.04x.
- use: memory for each entry; size: values of up to about 100 bytes (fewest bytes): **D** (`redis-060` + `sqlite-055`). Gain over A 1.25-2.3x, B 1.05-1.67x, C 1.00-1.33x.
  - If the address of an object must stay the same when its value is replaced, or several objects share one value: **B** (`envoy-044`). Gain over A 1.18-1.40x.
- use: memory for each entry; size: values of 1,000 bytes (fewest bytes): **B** (`envoy-044`). Gain over A 1.03x, C 1.00x, D 1.00x.
- use: making entries; size: values of about 100 bytes: **D** (`redis-060` + `sqlite-055`). Gain over A 1.49-1.73x, B 1.15-1.34x, C 1.06-1.38x.
  - If the address of an object must stay the same when its value is replaced, or several objects share one value: **B** (`envoy-044`). Gain over A 1.20-1.33x.
- use: reading or replacing; size: 500,000 entries, values of about 100 bytes: **D** (`redis-060` + `sqlite-055`). Gain over A 1.01-1.37x, B 1.00-1.36x, C 0.96-1.34x.
  - If the address of an object must stay the same when its value is replaced, or several objects share one value: **A**. Gain over B 0.89-1.00x. Slower than B in "500000 entries, values of 100 bytes, read" (compiled with AVX-512).
- Anything else: **B** (`envoy-044`), the best over all measured cases without special needs. Gain over A 0.95-1.40x.

## Notes

- See the path `optional-field-in-an-object` if entries get a further field later.
- The longest value that fits into the object has 96 bytes in C and 104 in D, as measured here. A longer one lies in a block of its own as in B, so with values of 100 bytes only D gains.
- A new value of another length makes the whole object again in C and D, while B changes only the block of the value.
- Memory is counted with 16 bytes for each block and sizes rounded up to 16.
- With values of up to 40 bytes and many entries C reads a little faster, and D replaces a little faster. D always takes the least memory.
