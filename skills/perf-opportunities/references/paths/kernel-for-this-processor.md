# Kernel for this processor

Problem: Call the version of a function or kernel that suits the processor the program runs on.

Search words: cpuid, function pointer, runtime dispatch, ifunc

## Versions

- **A**: the processor is asked with its instruction (cpuid) in each call
- **B**: a table of kernels made at the first call and read under a lock
- **C** `h2o-097`: a flag is read with acquire order; only if it is not set, a function apart takes the lock and tests the flag again
- **D** `duckstation-260`: the once cell of the library around the table, with its usual call "get or make"
- **E** `duckstation-260`: the once cell is only read; if it is empty, a function apart fills it and does the call
- **F**: the test function of the standard library, which keeps the answer, then a direct call
- **G**: the answer is kept as a number, which is tested in each call; "not asked yet" is one of its values
- **H** `volk-003`: a pointer that first leads to a chooser, which puts the best kernel in its place
- **I** `volk-003`: the same for a whole table: at first a table of choosers
- **J** `dolphin-335`: a pointer that is set at the start of the program. Not if no code can run before the first call.
- **K** `duckstation-156`: a table of function pointers is filled at the start; each call goes through a pointer. Not if no code can run before the first call.
- **L** `ffmpeg-295`: asked when the program is loaded; a byte is tested in each call and the kernel is called directly. Not if no code can run before the first call.
- **M** `dolphin-099`: asked once before the loop over all calls. Not if the calls come from many places.
- **N**: the program is built for this processor, with a direct call. Not if one program must run on different processors.

## Go straight to

- threads: one: **E** (`duckstation-260`). Gain over A 22-372x, B 1.06-2.2x, C 0.99-1.11x, D 0.97-1.39x, F 1.00-1.39x, G 0.99-1.11x, H 0.91-1.48x, I 0.99-1.48x, J 0.92-1.11x, K 0.99-1.10x, L 0.88-1.01x, M 1.10-2.9x, N 0.92-1.11x. Slower than L in "1 threads, in the loop of the caller, 8 numbers" (compiled with AVX-512).
- threads: several: **E** (`duckstation-260`). Gain over A 22-325x, B 3.0-117x, C 0.98-1.09x, D 1.01-1.32x, F 1.01-1.34x, G 1.00-1.09x, H 1.00-1.09x, I 1.00-1.09x, J 0.99-1.08x, K 0.98-1.09x, L 0.99-1.02x, M 1.01-1.16x, N 1.00-1.10x.
- Anything else: **E** (`duckstation-260`), the best over all measured cases without special needs. Gain over A 22-372x.

## Notes

- See the path `number-of-threads-for-a-job` if the question to the system is how many processors there are.
- See the path `tiny-function-with-better-instructions` if the function has only a few instructions and is called for each item.
- Only A and B are far behind, B most of all with several threads. The others are nearly alike: take the one that fits your code. Small differences between them are noise.
- D and F lose a little where the choice stands in a small function of its own and the kernel has little to do. The versions that leave the first call to a function apart do not.
- With H several threads may choose at once: this is harmless only if the pointer is read and written atomically. In I two threads may both make a table; one of the two is then lost.
- M asks again for each loop. That pays only if a loop has many calls or long ones.
- Ask also whether the system saves the wide registers, not only whether the processor has the instructions.
- Kernels of different width add real numbers in different order, and some round a product and a sum only once. Their sums differ in the last bits from processor to processor.
