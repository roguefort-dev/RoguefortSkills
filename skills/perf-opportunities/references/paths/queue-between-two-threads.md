# Queue between two threads

Problem: One thread hands small items to one other thread.

Search words: spsc, ring buffer, lock-free, cached index

## Versions

- **A**: a queue behind a lock, one item at a time
- **B**: a queue behind a lock; the reader takes all of it at once
- **C** `dolphin-298`: a ring with two atomic indexes in one cache line, each side reads the index of the other for every item
- **D** `dolphin-298`: the same ring, the two indexes in cache lines of their own
- **E** `aeron-066`: each side keeps a copy of the other index and reads it again only when the copy says full or empty
- **F** `crossbeam-045`: the slot itself says whether it is ready
- **G** `aeron-066` + `seastar-106`: copies of the index, and a new index is published only for every 16 items
- **H** `aeron-066` + `seastar-106`: published for every 32 items, taken one by one
- **I** `aeron-029`: the reader asks once how much is ready and takes all of it, its index moves with each item
- **J** `aeron-029`: the same, but its index moves once for each batch
- **K** `aeron-029`: the same, at most 32 items in a batch

## Go straight to

- rate: both sides are quick: **E** (`aeron-066`). Gain over A 24-35x, B 21-27x, C 2.2-3.1x, D 1.78-2.4x, F 1.05-2.1x, G 0.85-1.32x, H 0.85-1.07x, I 0.92-1.51x, J 0.81-1.25x, K 0.79-1.49x. Slower than G in "65536 places, both quick" (compiled for plain x86-64), H in "65536 places, both quick" (compiled for plain x86-64), J in "65536 places, both quick" (compiled for plain x86-64), K in "65536 places, both quick" (compiled for plain x86-64).
- rate: one side needs some ten ns more for each item than the other: **K** (`aeron-029`). Gain over A 1.17-1.28x, B 0.91-1.25x, C 1.00-1.01x, D 0.99-1.01x, E 1.00-1.01x, F 1.00-1.02x, G 1.00-1.01x, H 1.00-1.01x, I 1.00-1.01x, J 1.00-1.21x. All rings are close to each other.
- Anything else: **E** (`aeron-066`), the best over all measured cases without special needs. Gain over A 1.17-35x.

## Notes

- See the path `queue-with-threads-on-both-sides` if several threads send or receive.
- See the path `one-ring-for-several-senders` if several threads send and one receives.
- See the path `small-messages-through-a-ring` if the items are larger than a word and the question is where they lie.
- See the path `groups-of-slots-with-a-flag-each` if the sender writes groups and the question is how the reader learns of them.
- See the path `buffers-released-after-work-in-order` if finished buffers are reported back.
- If items are published in groups (`seastar-106`), publish the rest when the sender has nothing more to send, or the last items stay unseen.
