# Sum as value and address

Problem: Generated code needs the sum of two numbers as a value and also for the address of a load, with a fixed distance added.

Search words: addressing mode, lea, instruction selection, displacement

## Versions

- **A**: the sum is made for the value, and a second one with the distance for the address
- **B** `wasmtime-044`: the load uses the register of the first sum, with the distance in its address; if the sum had to be stored, it is read back
- **C**: both inputs and the sum are stored for later, and the sum is made again for the address
- **D** `luajit-031`: nothing is stored; the sum is made again from the inputs, which stand in memory

## Go straight to

- shape: enough registers are free: **B** (`wasmtime-044`). Gain over A 1.08-1.14x.
- shape: the values have to wait in memory between sum and load: **B** (`wasmtime-044`). Gain over C 1.29-1.38x, D 0.99-1.06x.
- Anything else: **B** (`wasmtime-044`), the best over all measured cases without special needs. Gain over A 1.08-1.14x.

## Notes

- D needs inputs that still stand unchanged in memory when the load comes.
- This is for people who write a compiler or assembler. In plain Rust both ways to write it took the same time.
- The address must be made with the same width and the same overflow as the value.
