# Clean up steps that are registered

Problem: A function registers a few clean-up steps on its way and runs them in reverse order at each exit.

Search words: defer, destructor, unwind, exception

## Versions

- **A**: a growing list of closures
- **B**: an array of function pointers and arguments in the stack frame. Not if the number of registered steps has no small upper limit.
- **C** `golang-113`: one bit for each step in a local number; at the end the bits are tested and the steps called directly. Not if a step can be registered more than once or in a changing order, or the steps are not known when the code is written.
- **D**: an optional argument for each step instead of the bit. Not if a step can be registered more than once or in a changing order, or the steps are not known when the code is written.
- **E** `nats-086`: no record: the clean-up is written out at each exit. Not if a step can be registered more than once or in a changing order, or the steps are not known when the code is written.
- **F** `nats-086`: no record: the rest of the work is a nested call, and the step stands behind it. Not if a step can be registered more than once or in a changing order, or the steps are not known when the code is written.

## Go straight to

- size: up to 4 steps: **E** (`nats-086`). Gain over A 2.3-12x, B 1.00-1.65x, C 0.94-1.15x, D 0.98-1.10x.
  - If a step can be registered more than once or in a changing order, or the steps are not known when the code is written: **B**. Gain over A 2.2-7.7x.
    - If the number of registered steps has no small upper limit: **A**.
- size: about 8 steps: **D**. Gain over A 1.68-19x, B 1.20-1.45x, C 0.99-1.32x, F 0.94-1.57x.
  - If a step can be registered more than once or in a changing order, or the steps are not known when the code is written: **B**. Gain over A 1.15-15x.
    - If the number of registered steps has no small upper limit: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- If the body can throw or panic, none of these runs the steps by itself: add a handler that looks at the same record. E and F have no record to look at.
- With E every new exit must repeat the right steps; that is where mistakes come in.
