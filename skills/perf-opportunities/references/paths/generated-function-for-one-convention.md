# Generated function for one convention

Problem: Generate a function that is called by compiled code with the calling convention of the system.

## Versions

- **A**: the body is made for another convention; moves in front bring the arguments to its registers, and the registers it spoils are saved
- **B** `ares-055`: the body takes the arguments from the registers of the convention at hand

## Go straight to

- size: any: **A**. Gain over B 1.00-1.20x.

## Notes

- B needs a name for each argument register that is set for each system when the generator is compiled.
