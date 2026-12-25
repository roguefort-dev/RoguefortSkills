# Refused connection on this machine

Problem: Find out that nobody listens on a port of the same machine.

Search words: localhost, socket, loopback

## Versions

- **A**: a plain connect
- **B** `libuv-113`: a socket option turns off the repeated attempts before the connect. Not if the other side can be another machine.

## Go straight to

- size: any: **B** (`libuv-113`). Gain over A 18610-34562x.
  - If the other side can be another machine: **A**.

## Notes

- See the path `requests-over-kept-connections` for connections that succeed.
- Only for Windows, which tries again for two seconds after a refusal.
