# Sleep of one millisecond

Problem: A program on Windows sleeps for 1 ms again and again.

Search words: timer resolution, timebeginperiod, waitable timer

## Versions

- **A**: sleep is called with the timer steps that the system has by default
- **B** `duckstation-044`: the program asks the system for timer steps of 1 ms before, and gives them back afterwards

## Go straight to

- size: any (fewest ms): **B** (`duckstation-044`). Gain over A 8.0-8.1x.

## Notes

- See the path `frames-at-an-even-pace` if a frame must come at even distances.
- See the path `wait-of-a-known-length` if the wait is not always 1 ms.
- Finer steps cost power, so ask for them only while they are needed.
