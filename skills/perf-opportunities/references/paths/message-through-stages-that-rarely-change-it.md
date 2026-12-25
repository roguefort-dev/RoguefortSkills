# Message through stages that rarely change it

Problem: A message goes through four stages; each one looks at some bytes, and one of them changes one message in ten.

Search words: copy-on-write, zero-copy, proxy, middleware

## Versions

- **A**: each stage makes its own copy of the message
- **B** `nginx-059`: the stages hand on a view of the message; it is copied only by the stage that changes it

## Go straight to

- size: 100 bytes to 64 KB: **B** (`nginx-059`). Gain over A 4.6-32x.

## Notes

- All stages must accept a view, and the original must live until the last stage is done.
- If every message is changed, one copy remains for each message. That was not timed.
