# Large item sent in small pieces

Problem: Send a large item as packets of limited size: it passes several stages, and each packet needs a header and its part of the data.

Search words: segmentation, gso, tso, fragmentation, scatter-gather

## Versions

- **A**: cut before the first stage; each packet gets a header and a copy of its data
- **B**: cut before the first stage; each packet gets a header and points to its part of the item. Not if the device cannot collect a packet from two places.
- **C**: the item passes the stages in one piece; at the end it is cut, and the data is copied. Not if a stage must see each packet by itself, for example to count or drop it.
- **D** `dpdk-143`: the item passes the stages in one piece; at the end each packet gets a new header and an entry that points into the item. Not if a stage must see each packet by itself, for example to count or drop it. Not if the device cannot collect a packet from two places.

## Go straight to

- size: packets of about 128 bytes: **D** (`dpdk-143`). Gain over A 11-27x, B 10-27x, C 1.36-1.57x.
  - If a stage must see each packet by itself, for example to count or drop it: **A**. Gain over B 0.99-1.00x.
- size: packets of about 1,400 bytes or more: **D** (`dpdk-143`). Gain over A 2.4-21x, B 1.93-16x, C 1.73-11x.
  - If a stage must see each packet by itself, for example to count or drop it: **B**. Gain over A 1.24-3.1x.
    - If the device cannot collect a packet from two places: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `data-that-travels-with-commands` if the question is from which size on data gets a buffer of its own.
- The work of the device, which collects two parts for each packet, is not in the times.
- The item must stay unchanged until its last packet is sent: count the packets that point into it.
- Each of the three stages took about 60 ns for a header. With cheaper stages less is gained by cutting late.
- If the device cannot collect parts, take C.
