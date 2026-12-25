# Messages cut by reads

Problem: Take whole messages out of a stream whose reads end anywhere.

Search words: framing, length prefix, ring buffer, parser, partial read

## Versions

- **A**: every read is appended to a buffer of the connection; whole messages are taken from it and the rest is moved to the front
- **B** `uws-018`: messages are taken straight from the read buffer; only a message that is cut off is saved, and the next read completes it first
- **C** `uws-018` + `h2o-046`: the same, and the buffer for the cut message gets its announced length at once
- **D** `uws-018`: the cut rest is copied in front of the place where the next read begins. Not if a cut message can be longer than the free room in front of the read buffer.
- **E** `haproxy-163`: a state machine takes the head byte by byte and keeps its state between reads; the text of a cut message is collected as it comes

## Go straight to

- size: messages mostly shorter than a read: **B** (`uws-018`). Gain over A 1.09-1.80x, C 0.97-1.12x, D 0.94-1.05x, E 1.02-2.3x.
- size: messages longer than a read: **A**. Gain over B 0.93-0.97x, C 0.92-0.99x, D 2.8-3.3x, E 0.93-1.00x.
- Anything else: **B** (`uws-018`), the best over all measured cases without special needs. Gain over A 1.03-1.80x.

## Notes

- See the path `text-passed-on-as-it-arrives` if the receiver can take the text of a message in parts.
- A message that lies in the read buffer is valid only until the next read: the receiver must copy what it keeps.
- Set a limit for the announced length before memory is reserved for it: the sender chooses that number.
