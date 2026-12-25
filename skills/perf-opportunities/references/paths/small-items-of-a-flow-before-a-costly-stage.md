# Small items of a flow before a costly stage

Problem: Small items (network packets) of several flows arrive in bursts and go through a stage that costs the same for a small item as for a large one, and that takes joined items.

Search words: gro, lro, receive offload, batching

## Versions

- **A**: every item goes through the stage alone
- **B** `h2o-027`: an item is joined to the one right before it if it belongs to the same flow and follows without a gap
- **C** `dpdk-142`: the open groups of the burst stand in a list, which is searched for the flow of each item
- **D** `dpdk-142`: the open groups are found by a small hash table that is made for each burst

## Go straight to

- shape: the whole burst belongs to one flow: **B** (`h2o-027`). Gain over A 9.9-19x, C 1.02-1.16x, D 1.05-1.30x.
- shape: a few flows, each in short runs: **D** (`dpdk-142`). Gain over A 3.7-7.1x, B 1.22-1.66x, C 1.01x.
- shape: dozens of flows, mixed item by item: **D** (`dpdk-142`). Gain over A 1.20-2.2x, B 1.20-2.2x, C 1.02-1.24x.
- shape: every item belongs to another flow: **A**. Gain over B 1.00-1.01x, C 1.01-1.10x, D 1.01-1.04x.
- Anything else: **D** (`dpdk-142`), the best over all measured cases without special needs. Gain over A 0.96-18x.

## Notes

- See the path `owner-of-each-item-in-a-batch` if each item needs a value of its owner and items are not joined.
- Items are not copied: a group is a chain of links to them.
- Join only items that follow without a gap, and limit the size of a group. After a gap shut the old group and open a new one for the flow; else its items can change their order.
- C and D hold groups until the burst ends. They do not wait for more items after it.
- If strangers choose the flows, limit the size of the burst, because the list of C is searched once for each item.
- Not exactly the same result: within the order between flows and the number of items the stage sees; bytes and order within a flow are the same.
