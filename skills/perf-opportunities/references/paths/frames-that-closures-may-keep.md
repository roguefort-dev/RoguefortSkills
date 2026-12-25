# Frames that closures may keep

Problem: In an interpreter give each call a frame for its values, which a closure may keep after the call.

Search words: escape analysis, activation record

## Versions

- **A**: every frame comes from the collected heap, and the collector finds the dead ones later
- **B** `seastar-044`: the same, but the collector puts dead frames on a free list for each size, and calls take them from there
- **C** `supercollider-077`: a flag says that a closure has the frame; without it the frame goes back on the free list at the return
- **D** `speexdsp-052`: frames lie on one stack; a frame is copied to the heap when a closure is made, and the call then uses the copy. Not if addresses inside a frame are kept somewhere.

## Go straight to

- rate: up to a third of the frames kept by closures: **C** (`supercollider-077`). Gain over A 2.1-2.4x, B 1.05-1.11x, D 1.01-1.02x.

## Notes

- See the path `calls-between-interpreted-functions` if the other costs of a call count, such as passing arguments.
- In C everything that can keep a frame must set the flag, also a debugger or an error report.
- In D the stack needs a limit for the depth.
- If a frame points to the frame of the function around it, D must copy that one as well.
