# Arguments passed through a general layer

Problem: Call a function of four arguments whose types are described at run time.

Search words: ffi, calling convention

## Versions

- **A**: every argument is put into a value with a type tag, the values into a new list; the result comes back in another new list
- **B** `seastar-080`: a second entry for each function takes an array of plain 64-bit words and writes the result into it
- **C**: the caller knows the types and calls the function itself, with its arguments in registers. Not if the types are known only at run time.

## Go straight to

- size: any: **C**. Gain over A 25-31x, B 2.3-2.8x.
  - If the types are known only at run time: **B** (`seastar-080`). Gain over A 11x.

## Notes

- See the path `export-called-through-a-handle` for the way from the handle to the function.
- B and C do not test the types at the call: compare the types of the function once, when the caller gets the handle.
