# Send a reply of many pieces

Problem: Send a reply or message that consists of many separate pieces of memory over a socket.

Search words: writev, iovec, coalesce, scatter-gather, sendmsg

## Versions

- **A**: a system call for each piece
- **B** `seastar-051` + `redis-156`: one call with a list of pointers to all pieces, up to 1,024 of them. Not if a piece can change or be freed before the call has sent it.
- **C**: all pieces are copied into one buffer, then one call
- **D** `netty-141`: pieces below 32 bytes are copied together, larger ones go into the list by pointer. Not if a piece can change or be freed before the call has sent it.
- **E** `netty-141` + `h2o-025`: the same with a limit of 1 KB. Not if a piece can change or be freed before the call has sent it.
- **F** `netty-141` + `h2o-025`: the same with a limit of 16 KB. Not if a piece can change or be freed before the call has sent it.
- **G** `redis-162`: pieces are copied into a chain of buffers of 16 KB, which are sent with one list
- **H** `tokio-045`: pieces are gathered in a buffer of 4 KB, which is sent when it is full; larger ones are sent directly

## Go straight to

- size: pieces of up to 16 KB, some hundred KB in all: **C**. Gain over A 1.41-391x, B 0.93-1.66x, D 0.93-1.71x, E 0.92-1.12x, F 0.97-1.05x, G 0.99-1.14x, H 0.99-9.8x.
- size: pieces of 128 KB or more: **D** (`netty-141`). Gain over A 1.05-1.97x, B 0.96-1.04x, C 1.08-1.24x, E 1.00-1.02x, F 0.95-1.01x, G 1.27-1.39x, H 1.02-1.67x.
  - If a piece can change or be freed before the call has sent it: **C**. Gain over A 0.87-1.77x, G 1.11-1.22x, H 0.83-1.49x. Slower than A in "1 value of 4 MB" (compiled for plain x86-64), H in "1 value of 4 MB" (compiled with AVX-512).
- Anything else: **C**, the best over all measured cases without special needs. Gain over A 0.87-391x. Slower than A in "1 value of 4 MB" (compiled for plain x86-64).

## Notes

- See the path `bytes-passed-between-two-ends` if the data comes from a file or another connection.
- See the path `digest-over-scattered-pieces` if a digest or a check sum is made over the pieces.
- Measured on Windows over the loopback, sender and reader on two cores of one die. A network card was not part of it.
- One call takes at most 1,024 pieces. With a non-blocking socket the pieces must stay until the last byte is sent, and the call may take only a part of the list: go on inside the piece where it stopped.
- With thousands of tiny pieces the list costs more than the copy. With pieces of 8 to 16 KB the list was a little ahead of the copy, and from 128 KB on more so.
- H is slow as soon as its small buffer has to be sent several times: each time is a call.
- Small differences between B, D, E and F are noise. What matters is one call instead of hundreds.
