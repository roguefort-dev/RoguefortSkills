# Frames prepared and then drawn

Problem: The processor prepares frames and a device draws them in order.

Search words: frame pacing, limiter, queue depth, vsync

## Versions

- **A**: a frame is prepared only when the last one is drawn
- **B** `ppsspp-235`: the wait is moved behind the preparing: at most one frame is at the device. Not if there is no room for the data of a second frame.
- **C** `mgba-211` + `snes9x-081`: two data sets; preparing waits only until the older one is free. Not if there is no room for the data of a second frame.
- **D** `mgba-211`: three data sets. Takes more memory. Not if there is no room for the data of a second frame.
- **E** `mgba-211`: four data sets. Takes more memory. Not if there is no room for the data of a second frame.
- **F** `mgba-211`: no bound, only the order of the frames is kept. Not if the delay and the memory must stay bounded. Not if there is no room for the data of a second frame.

## Go straight to

- rate: preparing and drawing take about as long, and the times vary; use: frames for each second count: **F** (`mgba-211`). Gain over A 1.99x, B 1.11-1.19x, C 1.11-1.19x, D 1.07-1.09x, E 1.04-1.07x.
  - If the delay and the memory must stay bounded: **B** (`ppsspp-235`). Gain over A 1.67-1.79x, C 1.00x, D 0.90-0.98x, E 0.87-0.97x. Slower than D in "equal stages, varying: time per frame" (compiled for plain x86-64), E in "equal stages, varying: time per frame" (compiled for plain x86-64).
    - If there is no room for the data of a second frame: **A**.
- rate: one stage takes longer, or the times are steady; use: frames for each second count: **B** (`ppsspp-235`). Gain over A 1.24-2.0x, C 1.00x, D 0.99-1.00x, E 0.99-1.00x, F 0.99-1.00x.
  - If there is no room for the data of a second frame: **A**.
- use: the delay from input to picture counts: **A**. Gain over B 1.00-1.60x, C 1.00-1.60x, D 1.00-2.4x, E 1.00-3.2x, F 1.00-6008x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `sleep-of-a-frame-limiter` if a limiter sleeps in each frame.
- Counted model in which a wait and the handing over cost nothing. What a frame needs must not be changed until the device is done with it.
- A needs the data of one frame, B and C those of two.
