# Steps of two parts in turn

Problem: Two parts of a program take turns after every small step, each with its own loop and its own local values.

Search words: coroutine, fiber, context switch, emulation

## Versions

- **A**: two threads; each sleeps until the other wakes it. Needs several free threads.
- **B**: two threads; each asks in a loop whether it is its turn. Needs several free threads.
- **C**: two fibers of the operating system on one thread
- **D** `seastar-083`: two stacks on one thread; a routine of machine code stores the registers of one part, then loads those of the other. Not if the program must also run on other processors than x86-64, or without machine code of its own.
- **E** `seastar-083` + `ares-074`: the same routine, with each store beside the load of the same register, and a jump at its end. Not if the program must also run on other processors than x86-64, or without machine code of its own.
- **F** `ares-043`: the local values of both parts stand in records; one loop calls the step of the first, then the step of the second. Not if the two parts cannot be written as step functions, for example code of a stranger.

## Go straight to

- size: any: **F** (`ares-043`). Gain over A 478-527x, B 45-47x, C 45-46x, D 15-16x, E 7.2-7.3x.
  - If the two parts cannot be written as step functions, for example code of a stranger: **E** (`seastar-083` + `ares-074`). Gain over A 66-73x, B 6.2-6.6x, C 6.2-6.3x, D 2.1-2.2x.
    - If the program must also run on other processors than x86-64, or without machine code of its own: **C**. Gain over A 10-12x, B 0.99-1.05x.

## Notes

- See the path `numbers-from-a-coroutine` if one part only makes values for the other.
- See the path `clock-of-two-simulated-parts` if the parts need each other's state only now and then.
- D and E were written for x86-64 on Windows and do not store the control words of the float units. The stack of each part has a fixed size and needs a guard page.
- The two loops of B keep two cores busy, and B is slow when there are fewer free cores than threads.
