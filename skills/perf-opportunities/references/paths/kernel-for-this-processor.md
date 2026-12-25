# Kernel for this processor

Problem: Call the kernel that fits the instructions of the processor the program runs on.

Search words: cpuid, function pointer, runtime dispatch, cpu feature

## Versions

- **A**: the processor is asked in each call
- **B**: a table of kernels made at the first call and read under a lock
- **C** `h2o-097`: a flag is read with acquire order; only if it is not set, the lock is taken and the flag is tested again
- **D** `duckstation-260`: the once cell of the library around the table
- **E** `ffmpeg-295`: asked when the program is loaded; a byte is tested in each call and the kernel is called directly. Not if no code can run before the first call.
- **F** `duckstation-156`: a table of function pointers is filled at the start; each call goes through a pointer. Not if no code can run before the first call.
- **G**: the test function of the standard library, which keeps the answer, then a direct call

## Go straight to

- size: any:
  - Compiled for plain x86-64: **F** (`duckstation-156`). Gain over A 13-174x, B 1.12-44x, C 1.02-1.29x, D 1.02-1.28x, E 1.01-1.14x, G 1.02-1.30x.
    - If no code can run before the first call: **C** (`h2o-097`). Gain over A 13-135x, B 1.09-39x, D 0.99-1.06x, G 1.00-1.10x.
  - Compiled with AVX-512 allowed: **G**. Gain over A 13-207x, B 1.12-57x, C 1.01-1.25x, D 1.02-1.32x, E 1.00-1.07x, F 0.98-1.01x.

## Notes

- See the path `number-of-threads-for-a-job` if the question to the system is how many processors there are.
- See the path `best-function-for-this-processor` if a single short function has several versions and no lock guards the choice.
- Ask also whether the system saves the wide registers, not only whether the processor has the instructions.
- Kernels of different width add real numbers in different order, and some round a product and a sum only once. Their sums differ in the last bits from processor to processor.
