# Server for the next request

Problem: Choose the server that gets the next request.

Search words: load balancing, least connections, two choices, ewma

## Versions

- **A**: in turn
- **B** `nginx-012`: the server with the fewest open requests, the one with fewer requests so far among equals; for 3 seconds after an error a server counts as if it had 50 more
- **C** `nginx-012`: the same without the extra 50 after an error
- **D** `haproxy-005` + `envoy-146`: two servers at random, the one with fewer open requests; with the extra 50 after an error
- **E** `haproxy-005` + `envoy-146`: the same without the extra 50
- **F** `nginx-012`: the smallest product of average answer time and open requests, the new one counted too; with the extra 50 after an error
- **G** `kafka-008`: a heap that is ordered by open requests, then by requests so far

## Go straight to

- use: mean answer time of 8 equal servers: **B** (`nginx-012`). Gain over A 1.69x, C 1.00x, D 1.39x, E 1.39x, F 1.00x.
- use: mean answer time, one of 8 servers is 4 times slower, one balancer sees all requests: **F** (`nginx-012`). Gain over A 2892x, B 1.13x, C 1.13x, D 1.64x, E 1.64x.
- use: mean answer time, one of 8 servers is 4 times slower, 16 clients choose and each knows only its own open requests: **F** (`nginx-012`). Gain over A 1728x, B 2.5x, C 2.5x, D 2.3x, E 2.3x.
- use: fewest failed requests, one of 8 servers answers at once with errors for a third of the time (lowest share): **D** (`haproxy-005` + `envoy-146`). Gain over A 167x, B 1.02x, C 195x, E 267x, F 1.02x. B, D and F are alike; the extra 50 after an error is what counts.
- use: time of the choice alone; size: 4 to 16 servers: **A**. Gain over B 4.3-6.7x, D 1.67-2.2x, F 2.6-6.0x, G 4.4-6.8x.
- use: time of the choice alone; size: 128 servers or more: **A**. Gain over B 28-206x, D 1.60-2.4x, F 38-319x, G 10-18x.
- Anything else: **D** (`haproxy-005` + `envoy-146`), the best over all measured cases without special needs. Gain over A 0.42-1762x. Slower than A in "choice among 1024 servers" (compiled with AVX-512).

## Notes

- See the path `pool-for-each-request` if the choice is between pools of memory in one machine.
- See the path `reads-for-a-server-with-an-empty-cache` if a server has just started with an empty cache.
- The answer times come from a model, not from a network. It assumes 8 servers, 70% load, service times that vary at random around a fixed mean, and exact numbers of open requests that cost nothing; each value is a mean of several runs with other random numbers. Nothing but the choice was timed.
- The heap also gives a server with the fewest open requests, though not always the same one as C. Its answer times were not counted.
- In turn, a slow server gets more than it can answer, and its queue grows without an end.
- For the time of the choice, one request at a time began and ended. A scan of all servers grows with their number, the heap hardly does.
- Two servers at random needs at least two servers.
- One choice takes far less than a microsecond even among many servers. Its time decides only if the requests themselves are that short.
- Not exactly the same result: within the choice: each rule sends the requests to other servers.
