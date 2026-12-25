# Shares for each round on unequal devices

Problem: Devices of different speed share the work of each round, and each round ends with the last of them.

Search words: load balance, heterogeneous, multi-gpu

## Versions

- **A**: fixed shares from a rating of the devices
- **B**: after each round all shares move part of the way toward equal times
- **C**: after each round the shares are set to the measured speeds at once
- **D** `ffmpeg-222`: small pieces from a shared counter, taken by whoever is free

## Go straight to

- rate: any, constant or with a change on the way: **D** (`ffmpeg-222`). Gain over A 2.0-2.2x, B 1.09-1.20x, C 1.01-1.08x.

## Notes

- See the path `one-job-on-unequal-devices` if there is one job and not a round after the other.
- Small pieces need work that any device can take at any time; if each device must hold its data before the round, set the shares by the measured speed.
