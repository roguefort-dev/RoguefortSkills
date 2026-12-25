# Look again after a call

Problem: Go on with a connection after a call into a driver that may have freed it.

Search words: use-after-free, handle, callback, reference count

## Versions

- **A**: the connection is looked up again by its id after every call
- **B** `valkey-043`: looked up again only if the driver is of a kind that may free it
- **C** `nginx-114`: the place is kept, and its generation is compared with the one from before the call. Not if the memory of a freed connection can be given back or used for something else.

## Go straight to

- size: any:
  - Compiled for plain x86-64: **B** (`valkey-043`). Gain over A 1.11-1.39x, C 0.93-1.00x.
  - Compiled with AVX-512 allowed: **C** (`nginx-114`). Gain over A 1.19-1.46x, B 1.06-1.15x.
    - If the memory of a freed connection can be given back or used for something else: **B** (`valkey-043`). Gain over A 1.07-1.37x.

## Notes

- A generation that wraps can take a new connection for the old one: make it wide enough.
- Keep the id in a variable of your own before the call: the freed connection must not be asked for it.
- B is safe only if every driver that can free a connection says so.
