# One way stream of small writes

Problem: Send a stream of small writes over a connection without waiting for answers.

Search words: pipelining, nagle, tcp, write combining, corking

## Versions

- **A**: the connection sends each write without delay (TCP_NODELAY)
- **B** `redis-173`: the default setting, which may hold small writes back until the last ones are confirmed

## Go straight to

- size: any: **A**. Gain over B 0.99-1.01x.

## Notes

- See the path `small-requests-over-tcp` if the sender waits for an answer.
- See the path `requests-over-kept-connections` if each write is a request, and the answer is read.
- On one machine the confirmation comes at once, so nothing is ever held back and both take the same time. Over a real network the default can join small writes; that was not measured.
- To collect the writes in a buffer of the program works in both cases.
