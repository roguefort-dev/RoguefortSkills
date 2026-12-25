# Uploads that come in bursts

Problem: Large pictures arrive in bursts, must be uploaded, and make single frames far too long.

Search words: texture upload, budget, staging, frame time, spread

## Versions

- **A**: all waiting pictures are uploaded in the same frame
- **B** `ppsspp-076`: uploads stop for this frame after 16 MiB, the rest waits. Not if a picture must be there in the frame in which it arrives.
- **C** `ppsspp-076`: uploads stop for this frame after 4 MiB, the rest waits. Not if a picture must be there in the frame in which it arrives.

## Go straight to

- size: any; use: the longest frame counts (fewest microseconds): **C** (`ppsspp-076`). Gain over A 13x, B 2.3x.
  - If a picture must be there in the frame in which it arrives: **A**.
- size: any; use: a few pictures at a time (fewest microseconds): **C** (`ppsspp-076`). Gain over A 1.28x, B 1.28x.
  - If a picture must be there in the frame in which it arrives: **A**.

## Notes

- See the path `uploads-of-changed-blocks` if many small blocks of one buffer change.
- Counted with assumed costs. The smaller the budget, the longer the pictures wait; it must be larger than what arrives on average.
- Not exactly the same result: within the frame in which a picture arrives: B and C let some of them wait.
