# Pool for each request

Problem: Memory is divided into equal pools, one for each processor; choose the pool for each request.

Search words: numa, arena, round-robin, sharding, home

## Versions

- **A**: all pools are looked at, and the one with the most room is taken
- **B** `dotnet-228`: the pool of the own processor, unless one of four others has clearly more room
- **C** `dotnet-228`: the same, but any advantage is enough to move
- **D** `dotnet-228`: the same with a clear margin, all pools looked at
- **E** `envoy-146`: two pools by chance, the one with more room
- **F** `haproxy-005`: one pool by turns and one by chance, the one with more room
- **G** `haproxy-005`: the own pool and one by chance, the one with more room
- **H**: always the pool of the own processor

## Go straight to

- rate: all processors ask, equally or some of them far more often: **D** (`dotnet-228`). Gain over A 1.27-1.43x, B 1.00-1.03x, C 1.09-1.16x, E 1.27-1.43x, F 1.26-1.42x, G 1.11x, H 1.06-2.2x.
- rate: only one processor asks: **A**. Gain over B 1.15x, C 1.06x, D 1.06x, E 1.00x, F 0.99x, G 1.03x, H 4.9x.
- Anything else: **D** (`dotnet-228`), the best over all measured cases without special needs. Gain over A 0.94-1.43x.

## Notes

- See the path `reads-for-a-server-with-an-empty-cache` if the choice is between servers with caches.
- See the path `server-for-the-next-request` if the choice is between servers that answer requests.
- Counted in a model with assumed costs for near and far memory and for a cleaning when a pool is empty: put in the costs of your machine.
- Not exactly the same result: within which pool serves a request.
