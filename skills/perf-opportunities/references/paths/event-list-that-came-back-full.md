# Event list that came back full

Problem: An event loop asks for ready events with a list of limited length and has to decide when to ask again.

Search words: epoll, event batch, starvation, poll, io_uring

## Versions

- **A**: one call for each turn, list of 1,024 places
- **B** `libuv-084`: another call at once if the list came back full, at most 48 rounds
- **C** `libuv-084`: the same without a limit
- **D** `haproxy-044`: up to four more rounds as long as anything comes
- **E**: another call until nothing comes, at most 48 rounds
- **F**: one call for each turn, list of 16,384 places
- **G**: one call for each turn, list of 128 places
- **H** `libuv-084`: a list of 128 places, another call if it came back full

## Go straight to

- use: work of the thread for each event: **A**. Gain over B 0.99-1.00x, C 0.99-1.00x, D 0.98-1.00x, E 0.98-1.00x, F 0.99-1.00x, G 1.00-1.04x, H 1.00x.
- use: mean wait for the answer; rate: the thread has time left and no bursts come: **D** (`haproxy-044`). Gain over A 1.06-1.22x, B 1.06-1.22x, C 1.06-1.22x, E 1.02-3.0x, F 1.06-1.22x, G 1.06-1.32x, H 1.06-1.36x.
- use: mean wait for the answer; rate: events come in bursts: **A**. Gain over B 1.81-1.84x, C 1.84-2.1x, D 1.08-1.48x, E 1.81-1.98x, F 1.28-1.50x, G 0.91-1.03x, H 1.10-1.57x.
- use: mean wait for the answer; rate: the thread is almost full: **A**. Gain over B 5.5x, C 7.8x, D 1.24x, E 5.8x, F 1.13x, G 2.8x, H 1.61x.
- use: wait of the slowest answers: **A**. Gain over B 1.00-7.0x, C 1.00-13x, D 1.00-1.25x, E 1.04-6.9x, F 1.00-1.33x, G 1.00-3.0x, H 1.00-2.6x.
- use: longest wait of a timer; rate: the thread has much time left and no bursts come: **A**. Gain over B 1.00x, C 1.00x, D 1.84x, E 2.3x, F 1.00x, G 1.00x, H 1.00x.
- use: longest wait of a timer; rate: the thread is nearly full or events come in bursts: **G**. Gain over A 2.2-7.7x, B 2.2-368x, C 2.2-751x, D 5.6-38x, E 25-368x, F 2.2-120x, H 19-46x.
- use: number of calls for events; rate: the thread is almost full or events come in bursts (fewest polls): **F**. Gain over A 1.91-14x, B 1.91-14x, C 1.91-14x, D 2.4-14x, E 3.4-14x, G 13-112x, H 13-112x.
- Anything else: **G**, the best over all measured cases without special needs. Gain over A 0.34-7.7x. Slower than A in "events use 96 of 100, 99 of 100 answers within" (compiled for plain x86-64).

## Notes

- The values come from a counted model with assumed costs for a call, an event and the end of a turn.
- Not exactly the same result: within the moment at which an event is handled; each event is handled once.
