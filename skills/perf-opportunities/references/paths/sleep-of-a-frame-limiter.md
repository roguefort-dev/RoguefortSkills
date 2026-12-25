# Sleep of a frame limiter

Problem: A limiter lets the program make only a fixed number of frames each second; it sleeps once in each frame.

Search words: frame limiter, frame pacing, spin, timer, deadline

## Versions

- **A**: the frame is prepared, then the limiter sleeps, then the work is sent to the device
- **B** `ppsspp-235`: the frame is prepared and sent to the device, then the limiter sleeps

## Go straight to

- use: the delay from input to picture counts: **B** (`ppsspp-235`). Gain over A 1.74-2.5x.
- use: the time per frame counts: **A**. Gain over B 1.00-1.03x.
- Anything else: **B** (`ppsspp-235`), the best over all measured cases without special needs. Gain over A 0.97-2.5x.

## Notes

- See the path `frames-prepared-and-then-drawn` if there is no limiter.
- See the path `frames-at-an-even-pace` if the frames come too early or too late on average.
- See the path `wait-of-a-known-length` if a single wait has nothing to do with frames.
- Counted model, no measured times.
- In B the device gets a frame as soon as it is ready, so the distance between two frames varies with the time of preparing.
