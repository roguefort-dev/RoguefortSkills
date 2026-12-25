# Close objects during events

Problem: Handlers of a batch of events may close any object, also one that has further events in the same batch.

Search words: use-after-free, epoll, callback

## Versions

- **A**: each object counts its users; when it is freed, the rest of the batch is searched for its events
- **B** `uws-029`: a closed object is marked and put on a list; its later events are skipped, and the list is freed after the batch
- **C** `nginx-039`: the event holds the address with one bit in it; the object turns its own bit when it is closed, and an event with the old bit is skipped. Not if objects must really be freed or have different sizes.
- **D** `curl-015`: the event holds the number of a slot and how often the slot was used; both must fit. Not if objects must really be freed or have different sizes.

## Go straight to

- rate: none to 1 in 100 events closes an object: **C** (`nginx-039`). Gain over A 1.09-1.74x, B 1.00-1.59x, D 1.10-1.68x.
  - If objects must really be freed or have different sizes: **B** (`uws-029`). Gain over A 1.09-1.19x.
- rate: about 1 in 5 events closes an object: **C** (`nginx-039`). Gain over A 1.84-3.0x, B 1.63-1.98x, D 1.12-1.36x.
  - If objects must really be freed or have different sizes: **B** (`uws-029`). Gain over A 1.13-1.66x.
- Anything else: **B** (`uws-029`), the best over all measured cases without special needs. Gain over A 1.09-1.66x.

## Notes

- See the path `completion-to-object-and-kind` if the number of a completion also has to say which operation it was.
- C and D had all objects in one array, A and B each one in memory of its own; a part of the gain comes from that.
- One bit tells only two uses apart: a place must not be used again before the batch has ended, or an old event fits again.
- The count of D can wrap only after four thousand million uses of the same slot.
- Nobody but the events may keep the address of an object longer than the batch.
- Not exactly the same result: within the moment an object is freed: A frees it at once, B after the batch, C and D use its place again.
