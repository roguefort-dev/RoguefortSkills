# Worker started for each request

Problem: Give each request an instance of a program, such as a sandbox, that needs time to start.

Search words: snapshot, prewarm, cold start

## Versions

- **A**: a new instance for each request
- **B**: an instance is used again and kept for ever. Not if a request may find nothing that an earlier request has left. Takes more memory.
- **C** `curl-071`: an instance is used again; it ends after 128 requests or when it was idle for 1 s. Not if a request may find nothing that an earlier request has left.
- **D** `curl-071`: the same with 8 requests and 0.1 s. Not if a request may find nothing that an earlier request has left.
- **E** `curl-071`: an instance is used again; at most 8 idle ones are kept. Not if a request may find nothing that an earlier request has left. Takes more memory.
- **F** `haproxy-074`: an instance is used again; idle ones above a slowly falling estimate of the need are ended. Not if a request may find nothing that an earlier request has left. Takes more memory.

## Go straight to

- use: the time of a request counts; size: a start takes 2.5 times as long as the request itself: **C** (`curl-071`). Gain over A 3.1-3.5x, B 0.91-0.98x, D 1.29-2.5x, E 0.91-1.04x, F 0.92-0.98x.
  - If a request may find nothing that an earlier request has left: **A**.
- use: the time of a request counts; size: a start takes a fortieth of the time of the request itself: **A**. Gain over B 0.98x, C 0.98x, D 0.98-0.99x, E 0.98x, F 0.98x.
- use: the mean memory counts; size: a start takes 2.5 times as long as the request itself (fewest MB): **A**. Gain over B 54-1124x, C 1.23-51x, D 0.72-13x, E 1.46-1124x, F 8.8-146x. Slower than D in "start 5 ms, 2,000 requests a second: memory, mean".
- use: the mean memory counts; size: a start takes a fortieth of the time of the request itself (fewest MB): **A**. Gain over B 188-3812x, C 3.9-174x, D 1.67-42x, E 5.2-3812x, F 34-785x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `slots-prepared-for-a-kind` if instances are prepared before the request comes.
- Nothing was timed. Assumed: a start of 5 ms or 0.05 ms, 10 MB for an instance, 0.1 MB more with each request, one request at a time in an instance, and always a free processor. A request took 0.1 ms and on average 0.9 ms more; one in 20 took on average 20 ms.
- A program that loses a little memory with each request grows without end in B. That is what the limits are for.
