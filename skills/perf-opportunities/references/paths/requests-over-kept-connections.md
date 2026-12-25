# Requests over kept connections

Problem: Send many small requests to a service on the same machine and read the answers.

Search words: keep-alive, connection pool, unix socket, tcp, pipelining

## Versions

- **A**: a new connection for each request
- **B** `nginx-125`: one connection is kept for all requests
- **C** `nginx-125` + `redis-163`: 16 requests are written together, then their answers are read. Not if a request depends on the answer of the one before.
- **D** `nginx-125` + `redis-163`: the same with 256 requests. Not if a request depends on the answer of the one before.
- **E** `nats-187`: requests and answers go through queues between two threads. Not if client and service are not in one process.
- **F** `nats-187`: the service is a function that the client calls. Not if client and service are not in one process.

## Go straight to

- size: any: **F** (`nats-187`). Gain over A 22077-23330x, B 1596-1753x, C 104-108x, D 8.6-9.1x, E 115-124x.
  - If client and service are not in one process: **D** (`nginx-125` + `redis-163`). Gain over A 2557-2563x, B 185-193x, C 12x.
    - If a request depends on the answer of the one before: **B** (`nginx-125`). Gain over A 13-14x.

## Notes

- See the path `small-requests-over-tcp` for header and body in one or two calls.
- See the path `one-way-stream-of-small-writes` if nobody answers.
- See the path `idle-connection-to-take` if connections are kept in a pool already, and one must be chosen.
- A kept connection can have been closed by the other side: be ready to open it again and repeat what may be repeated.
- Read answers while many requests are still being written, or both sides can wait for each other with full buffers.
