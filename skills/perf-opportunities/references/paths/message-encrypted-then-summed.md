# Message encrypted then summed

Problem: Encrypt a message with a stream of key bytes and make a check sum over the encrypted bytes.

Search words: aead, chacha, poly1305, gcm, interleave

## Versions

- **A**: two passes: the whole message is encrypted, then the whole result is read again
- **B** `ffmpeg-090` + `kfr-012`: both steps for one slice of 4 KB, then the next slice
- **C** `h2o-074`: both steps for one group of blocks (256 bytes), then the next group
- **D** `h2o-074`: one loop in which the instructions of both steps stand mixed
- **E** `ffmpeg-090`: both steps for one slice of 128 KB, then the next slice

## Go straight to

- size: any: **D** (`h2o-074`). Gain over A 1.27-1.62x, B 1.28-1.62x, C 1.24-1.55x, E 1.28-1.62x.

## Notes

- See the path `message-opened-with-its-check-key` if messages are short and the work around them counts.
- See the path `cipher-stream-over-a-message` if the cipher itself takes the time.
- When a message is opened, the sum runs over the input: give no byte of the text away before the sum was compared.
- The mixed loop takes whole groups; the rest of a message needs code of its own.
