# Small copy after each large step

Problem: A graphics processor does step after step, and after each one a result is copied to memory of the host.

Search words: submission, readback, command buffer, transfer queue

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: step and copy are handed over as two submissions
- **B** `flycast-126`: step and copy stand in one submission, with a barrier between them
- **C** `flycast-126`: all steps and all copies stand in one submission. Not if a copy is needed before the last step is done.
- **D**: the copy goes to the queue for copies and waits there for its step, while the next step runs already. Not if the device has no queue of its own for copies.

## Go straight to

- size: small copies (16 KB); use: nobody waits for a single copy: **C** (`flycast-126`). Gain over A 1.23-2.4x, B 1.10-1.51x.
  - If a copy is needed before the last step is done: **B** (`flycast-126`). Gain over A 1.12-1.62x.
- size: small copies (16 KB); use: the host reads each copy and answers before the next step: **B** (`flycast-126`). Gain over A 1.31x.
- size: large copies (8 MB): **D**. Gain over A 1.58x, B 1.54x, C 1.51x.
  - If the device has no queue of its own for copies: **A**. Gain over B 0.98x, C 0.96x.
- Anything else: **B** (`flycast-126`), the best over all measured cases without special needs. Gain over A 1.02-1.62x.

## Notes

- See the path `end-of-a-job-on-the-device` if the question is how the host learns that a job is done.
- D needs a place of its own for the result of each step, or the next step writes over what is still being copied.
- The longer a step takes, the less the extra submission matters.
- Not exactly the same result: within the moment at which a copy can be read; the copies are the same.
