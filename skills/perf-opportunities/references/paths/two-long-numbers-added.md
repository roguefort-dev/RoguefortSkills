# Two long numbers added

Problem: Add two whole numbers with the same number of 64-bit digits, into a new number.

Search words: bignum, adc, limb, addition, intrinsics

## Versions

- **A**: room for one digit more than the inputs have is always reserved
- **B** `cpython-130`: the two top digits are added first; room for a further digit only if they can overflow. Its time depends on the input: not for secrets.

## Go straight to

- size: any: **A**. Gain over B 0.97-1.19x.
- size: up to about 16 digits; use: the memory of many kept results counts (fewest bytes): **B** (`cpython-130`). Gain over A 1.03-1.35x.
  - If the input is secret: **A**.

## Notes

- See the path `small-number-added-to-a-long-one` if one of the numbers is small.
- See the path `sum-of-many-long-numbers` if a list of numbers of one fixed length is added up.
- With hundreds of digits the one digit saved no longer matters. What is saved depends on the sizes of blocks that the allocator hands out.
- B looks at the top digits: numbers without any digits need a branch of their own.
- If the numbers are secret, keep the number of digits fixed: A too leaves out the further digit when it is zero.
