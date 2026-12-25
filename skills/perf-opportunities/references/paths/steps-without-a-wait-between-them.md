# Steps without a wait between them

Problem: Do four short steps after an asynchronous result, none of which waits for anything.

Search words: promise, future, continuation, scheduler

## Versions

- **A**: each step is a continuation of its own that goes through the queue of tasks
- **B** `seastar-092`: one continuation does all four steps

## Go straight to

- size: any: **B** (`seastar-092`). Gain over A 3.9-4.0x.

## Notes

- See the path `loop-with-asynchronous-steps` if the steps are the turns of a loop.
- See the path `asynchronous-result-that-may-be-ready` if the cost is the shared block of each result, not the steps behind it.
- One long continuation keeps other tasks waiting: this is for steps that are short together.
