# Single loads of a slow source

Problem: Many callers each load one key from a slow source that can also answer for many keys in one call.

Search words: dataloader, coalesce, n+1, multi get

## Versions

- **A**: each load is a call of its own
- **B** `folly-141`: the first waiting load starts a timer of 1 ms; when it ends, all waiting loads go out in one call
- **C** `kafka-033` + `tigerbeetle-141`: a load goes out at once while a connection is free; loads that come while all are busy go out together as soon as one is free
- **D** `nats-033`: every quarter of a millisecond a look whether more loads have come; the call goes out when none has, or after 1 ms
- **E** `pebble-027`: the loads wait half a millisecond for others, but only if the last call was less than 1 ms ago

## Go straight to

- use: the time until the answer counts (fewest model ms): **C** (`kafka-033` + `tigerbeetle-141`). Gain over A 1.00-2071x, B 1.39-3.0x, D 1.00-2.0x, E 1.01-2.0x.
- use: the number of calls counts (fewest per 1000): **B** (`folly-141`). Gain over A 1.10-55x, C 1.10-7.8x, D 1.00-1.42x, E 1.10-1.99x.

## Notes

- See the path `when-to-flush-messages` if small messages go out and nobody waits for an answer.
- Nothing was timed: a model counted this, with 500 us for a call and 2 us more for each key, four calls at a time and at most 100 keys in a call.
- The model has 100, 5,000 and 50,000 loads a second, and 5,000 a second in bursts of 50. With 100 a second A answers as fast as C.
- With 50,000 loads a second A cannot keep up with four connections: its queue grows as long as the load lasts.
- Limit the number of keys in a call, ask only once for a key that several callers want, and give each caller the error of its own key.
- The source of the model answers four calls at a time as fast as one. If it gets slower with each running call, larger calls are worth more than here.
