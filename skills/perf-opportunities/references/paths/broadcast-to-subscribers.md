# Broadcast to subscribers

Problem: Send each published message to all subscribers of its topic.

Search words: fan-out, reference count, pubsub

## Versions

- **A**: a write call for each subscriber and message
- **B** `aeron-028`: each message is copied into a queue of each subscriber, sent at the end of the turn. Not if a message must leave at once.
- **C** `nginx-060`: each queue holds counted references to the messages, gathered into one buffer when it is sent. Not if a message must leave at once.
- **D** `uws-007`: each message stands once in a common list, the queues hold its number. Not if a message must leave at once.
- **E** `uws-007`: the same, and subscribers that follow each other with the same numbers get the same gathered bytes. Not if a message must leave at once.

## Go straight to

- rate: one message to a subscriber in a turn: **A**. Gain over B 1.00-1.04x, C 1.02-1.12x, D 1.01-1.04x, E 0.99-1.05x.
- rate: several messages in a turn; shape: one topic for all: **E** (`uws-007`). Gain over A 7.6-15x, B 1.09-3.5x, C 1.15-4.7x, D 1.10-4.3x.
  - If a message must leave at once: **A**.
- rate: several messages in a turn; shape: many topics: **D** (`uws-007`). Gain over A 3.7-5.2x, B 0.99-2.4x, C 1.04-1.10x, E 1.00-1.05x.
  - If a message must leave at once: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- 16-bit numbers allow 65,536 messages in a turn: send in between when they run out.
- The common list may be emptied only after every subscriber was served; a slow one needs a copy of what it did not take.
- Not exactly the same result: within the moment of sending: the bytes and their order are the same, B to E send them at the end of the turn of the loop.
