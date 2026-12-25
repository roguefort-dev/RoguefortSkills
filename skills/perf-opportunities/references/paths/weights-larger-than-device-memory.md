# Weights larger than device memory

Problem: The weights of a network do not all fit into the memory of the graphics processor, so each layer is sent to it, computed and overwritten by the next one.

Search words: out of core, layer offload, prefetch

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: one place for weights on the device; the host sends a layer, waits, computes it, waits
- **B**: the same with one place, but all copies and layers are recorded into one submission
- **C** `ncnnvk-026` + `tigerbeetle-089`: two places; a second queue copies the next layer into one while the layer in the other is computed. Not if the device has no second queue for transfers.
- **D** `tigerbeetle-089`: two places in memory of the device that the host can write; the host fills one while the layer in the other is computed. Not if the host cannot write into device memory.

## Go straight to

- use: a layer takes about as long to compute as to send: **D** (`tigerbeetle-089`). Gain over A 1.66x, B 1.60x, C 1.01x.
  - If the host cannot write into device memory: **C** (`ncnnvk-026` + `tigerbeetle-089`). Gain over A 1.64x, B 1.58x.
    - If the device has no second queue for transfers: **A**. Gain over B 0.97x.

## Notes

- See the path `weights-loaded-in-one-go` if all weights fit and only the start is slow.
- If all weights fit on the device, keep them there: that is faster than every version here.
- If a layer computes much longer than it is sent, the versions come close to each other, because the copy is then a small part of the time.
