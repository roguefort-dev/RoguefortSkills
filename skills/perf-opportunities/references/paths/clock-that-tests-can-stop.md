# Clock that tests can stop

Problem: Read the time from a clock that tests can stop, though it is hardly ever stopped.

Search words: mock, time source

## Versions

- **A**: each reading first asks whether the thread has a stopped clock
- **B** `tokio-111`: one flag for the whole program says whether a clock was ever stopped; until then the clock of the system is read at once

## Go straight to

- size: any: **B** (`tokio-111`). Gain over A 1.17x.

## Notes

- Once a clock was stopped, the flag stays set and each reading takes the long way.
