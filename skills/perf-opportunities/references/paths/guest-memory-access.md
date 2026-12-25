# Guest memory access

Problem: Read memory of an emulated machine at an address that the emulated program worked out.

Search words: address translation, mmu, page table, fastmem, tlb

## Versions

- **A**: a general function: look up the page in a table, then read the memory, or call the device if the page has none
- **B** `flycast-112`: a test of the upper address bits, then a mask and a direct read of the memory. Not if the address may still have to be translated by a page table of the emulated machine.
- **C** `melonds-088`: base plus address; memory and its mirrors are mapped into one reserved range by the system. Not if the program cannot reserve a large range of addresses, map memory into it and catch faults. Not if the address may still have to be translated by a page table of the emulated machine.
- **D** `melonds-088`: the same read hits a page of a device, which is not mapped; the handler of the fault works out the value. Not if the program cannot reserve a large range of addresses, map memory into it and catch faults. Not if the address may still have to be translated by a page table of the emulated machine.

## Go straight to

- use: ordinary memory, in the caches: **C** (`melonds-088`). Gain over A 3.6-3.8x, B 1.19-1.26x.
  - If the program cannot reserve a large range of addresses, map memory into it and catch faults: **B** (`flycast-112`). Gain over A 3.0x.
    - If the address may still have to be translated by a page table of the emulated machine: **A**.
- use: ordinary memory, spread over many mirrors: **B** (`flycast-112`). Gain over A 1.69-1.71x, C 1.11x.
  - If the address may still have to be translated by a page table of the emulated machine: **A**.
- use: registers of devices: **A**. Gain over D 259-339x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- C and D belong together: C is the read of memory, D is what the same instruction does at a device. Rewrite an instruction that faults again and again into a call of A.
- If the emulated machine has a page table of its own that rarely changes, C is still possible: the mapping is then changed by a call of the system each time this table changes.
- Only A sends addresses that are not a multiple of the access size to the general function. Test for them in the others if the machine treats them in a special way.
