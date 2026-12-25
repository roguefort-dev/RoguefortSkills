# Waker that fires once

Problem: Wake a task when its event fires; the event keeps the handle by which the task is woken.

Search words: async, executor

## Versions

- **A**: the handle stays with the event after it has fired
- **B** `tokio-065`: the handle is taken out when the event fires, and a task that waits again puts in a new one

## Go straight to

- size: any: **B** (`tokio-065`). Gain over A 1.63-1.88x.

## Notes

- An old handle does harm if its event fires while the task waits for another one. With four events, any of which could be the next, it more than doubled the number of times a task was woken.
- A wake that takes a lock or a call into the system costs more than the one measured here, which puts a number into a list.
