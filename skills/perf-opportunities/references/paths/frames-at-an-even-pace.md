# Frames at an even pace

Problem: A program on Windows shows a frame every 4.167 ms and sleeps in between; the time between frames must be right on average.

Search words: frame pacing, spin, vsync, high resolution

## Versions

- **A**: the rest of each frame is rounded to whole milliseconds, each frame for itself
- **B** `melonds-113`: a fine clock is read, and what one frame was too long or too short goes into the next one

## Go straight to

- size: any (fewest us): **B** (`melonds-113`). Gain over A 51-104x.

## Notes

- See the path `sleep-of-one-millisecond` if single sleeps are too long.
- See the path `sleep-of-a-frame-limiter` if the length of the frames is right and the question is where in the frame to sleep.
- Both versions ran with timer steps of 1 ms.
- Limit the carried error to about one frame, or a long stop is followed by a rush of frames.
- Not exactly the same result: within the distance from the wanted time.
