# Calls replaced by their bodies

Problem: Replace each call in a list of instructions by the body of the called function, which may hold calls itself.

Search words: inlining, splice, intermediate representation

## Versions

- **A**: each call is replaced in the array, then the scan starts again from the front
- **B** `ispc-003`: each call is replaced in the array, and the scan goes on at the first instruction of the body put in
- **C** `envoy-044`: the instructions are links of a list, so nothing behind a call moves; the result is copied into an array at the end
- **D** `envoy-044`: the same list, left as it is. Not if the result must be an array.
- **E**: a new array is written from front to back; a stack holds the bodies that are still open
- **F**: every function is expanded once, those without calls first; each call is then a copy of the finished body into a new array

## Go straight to

- size: about 200 instructions: **E**. Gain over A 2.6-23x, B 0.91-2.5x, C 2.7-3.2x, D 1.49-1.72x, F 2.1-6.7x.
- size: thousands of instructions or more; shape: about 1 of 50 is a call: **E**. Gain over A 48-83x, B 6.4-89x, C 3.2-4.2x, D 1.86-2.2x, F 0.80-1.30x. Slower than F in "100000 instructions, 1 of 50 is a call" (compiled with AVX-512).
- size: thousands of instructions or more; shape: about 1 of 5 is a call: **F**. Gain over B 20-218x, C 3.1-6.9x, D 2.4-4.2x, E 1.44-2.3x.
- Anything else: **E**, the best over all measured cases without special needs. Gain over A 2.6-83x.

## Notes

- A to E never end if a function calls itself, directly or through others, and for F there is no order then: find such calls first.
- F needs an order in which every function comes after those it calls. It also expands functions that nobody calls.
- A body may be empty: C and D as measured put its first instruction in the place of the call, so they need an instruction that does nothing for it.
- Not exactly the same result: within the form of the result: D leaves it as a linked list, the others as an array with the same instructions in the same order.
