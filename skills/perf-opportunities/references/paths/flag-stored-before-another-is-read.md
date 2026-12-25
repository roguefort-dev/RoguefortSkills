# Flag stored before another is read

Problem: A thread stores its own flag and must then see the flag of another thread; what stands between the two?

Search words: store-load, mfence, dekker, seq_cst, memory barrier

## Versions

- **A**: the fence instruction (mfence)
- **B** `aeron-089`: a locked addition of 0 to the own stack, 128 bytes below its top
- **C** `aeron-089`: a locked addition of 0 at the top of the own stack
- **D** `aeron-089`: no fence: the flag itself is stored with an exchange instruction

## Go straight to

- rate: hardly any work between two such steps: **C** (`aeron-089`). Gain over A 5.8-9.9x, B 1.00-1.01x, D 0.91-1.30x.
- rate: some ten ns of other work between two such steps: **B** (`aeron-089`). Gain over A 2.1-2.6x, C 1.00-1.09x, D 0.99-1.06x.
- threads: two that keep each other out all the time: **C** (`aeron-089`). Gain over A 2.9-3.1x, B 1.07-1.31x, D 1.26-1.32x.
- Anything else: **C** (`aeron-089`), the best over all measured cases without special needs. Gain over A 1.94-9.9x.

## Notes

- See the path `marks-of-a-group-made-visible` if several marks are stored before the look.
- For x86-64 only. Other processors have fences of their own for this.
- A plain store without any fence is quicker still, and wrong: both threads can then miss the flag of the other.
- Look at the machine code: a full fence of the language can become A with one compiler and B or C with another. In the Rust build measured here it was A.
- With two threads the time is for one try, whether the thread got in or not.
- Keep the fence instruction for streaming stores and for memory of devices; only normal memory was tested here.
