# Row sums

Problem: Add up every row of a matrix on a graphics processor, when there are thousands of rows or more.

Search words: sum over an axis, subgroupadd, local size

A compute kernel, timed on a graphics card (RX 6800 XT), not on a processor.

## Versions

- **A**: a group of 64 lanes for each row, subgroups of 64; subgroupAdd gives the sum
- **B** `ncnnvk-031`: the same with subgroups of 32; each subgroup writes its sum into one shared slot, and one lane adds the slots
- **C**: a group of 48 lanes for each row, subgroups of 64
- **D** `ncnnvk-031`: a group of 48 lanes for each row, subgroups of 32
- **E** `ncnnvk-031`: a group of 96 lanes for each row, subgroups of 64
- **F** `ncnnvk-031`: a group of 96 lanes for each row, subgroups of 32
- **G** `ggmlvk-057` + `ncnnvk-031`: a group of 128 lanes for each row, subgroups of 64
- **H** `ggmlvk-057` + `ncnnvk-031`: a group of 128 lanes for each row, subgroups of 32
- **I** `mesa-169`: a group of 64 lanes holds several rows, one number for each lane; a running sum over the subgroup of 64 gives each row as a difference
- **J** `mesa-169`: the same with subgroups of 32
- **K** `ggmlvk-059`: one lane adds a whole row, subgroups of 64
- **L** `ggmlvk-059`: one lane adds a whole row, subgroups of 32

## Go straight to

- shape: rows of 4 numbers: **L** (`ggmlvk-059`). Gain over A 19x, B 37x, C 19x, D 38x, E 39x, F 59x, G 39x, H 75x, I 6.2x, J 2.1x, K 1.12x.
- shape: rows of 16 numbers: **K** (`ggmlvk-059`). Gain over A 3.1x, B 6.3x, G 6.5x, I 4.1x.
- shape: rows of 64 numbers: **A**. Gain over B 1.85x, C 1.23x, D 2.3x, E 1.98x, F 2.6x, G 1.98x, H 3.3x, K 2.2x, L 2.4x.
- shape: rows of about 1,000 numbers: **G** (`ggmlvk-057` + `ncnnvk-031`). Gain over A 1.59x, B 1.21x, K 13x.
- Anything else: **K** (`ggmlvk-059`), the best over all measured cases without special needs. Gain over A 0.12-17x. Slower than A in "4096 rows of 1024".

## Notes

- See the path `few-outputs-from-long-sums` if there are few rows, or the rows are much longer.
- See the path `filter-output-by-a-whole-group` if each sum is one of products with the same weights.
- See the path `groups-for-rows-shorter-than-a-subgroup` if the items of a short row are not added up.
- Lanes in a subgroup are chosen by the driver unless the pipeline asks for a number. If the code does not ask, take the version with the same group; the best one for short rows needs the number to be set.
- The difference of two running sums in I and J loses digits if other rows of the group have much larger numbers.
- The numbers of a row lie side by side. If the sums go down columns, neighbouring lanes read neighbouring numbers, and one lane for each sum stays best for longer.
- Not exactly the same result: within rounding: the numbers of a row are added in another order.
