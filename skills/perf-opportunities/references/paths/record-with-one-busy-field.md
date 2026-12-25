# Record with one busy field

Problem: A record holds a field that is written in each round and an input that rarely changes; whoever sees a new change stamp has to pass the input on.

Search words: false sharing, change detection, propagation, cache line

## Versions

- **A**: one stamp for the record: every write of the busy field renews it
- **B** `bevy-030`: the input has a stamp of its own, and only that one is looked at
- **C** `sqlite-157`: one stamp, but the busy field is compared first, and the stamp is renewed only if the value differs

## Go straight to

- rate: about 1 input in 100 changes in a round: **B** (`bevy-030`). Gain over A 2.4-3.0x, C 7.8-17x.
- rate: about 1 input in 5 changes in a round: **A**. Gain over B 1.53-2.4x, C 2.5-5.1x.
- Anything else: **B** (`bevy-030`), the best over all measured cases without special needs. Gain over A 0.43-3.0x. Slower than A in "1000 elements, busy flag and input, 20% of the inputs change" (compiled for plain x86-64).

## Notes

- See the path `flags-set-back-in-each-round` if the write only puts back a default.
- Passing on cost only four single-byte stores here. The more it costs, the more B gains, also when many inputs change.
- The busy field changed in half of the rounds. C gains only if it nearly always keeps its value.
