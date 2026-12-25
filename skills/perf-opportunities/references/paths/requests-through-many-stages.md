# Requests through many stages

Problem: Send waiting requests through several stages, each with a few kilobytes of code of its own.

Search words: instruction cache, queue

## Versions

- **A**: one request goes through all stages, then the next one
- **B** `seastar-078`: all waiting requests go through a stage, then through the next stage

## Go straight to

- size: the code of all stages fits the first instruction cache (2 stages of 4 KB): **A**. Gain over B 0.98-1.00x.
- size: the code of all stages is as large as the first instruction cache or larger: **B** (`seastar-078`). Gain over A 1.11-1.67x.
- Anything else: **B** (`seastar-078`), the best over all measured cases without special needs. Gain over A 1.00-1.67x.

## Notes

- See the path `many-small-handlers` if the question is one general or many special functions.
- The first request of a group waits until all have passed. Requests must not depend on each other.
- Not exactly the same result: within the time at which each request is ready.
