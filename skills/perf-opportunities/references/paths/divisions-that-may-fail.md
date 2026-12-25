# Divisions that may fail

Problem: Divide two lists of unsigned 32-bit numbers item by item, or report the place of the first divisor that is zero.

Search words: division by zero, float division, exception, trap

## Versions

- **A**: a test before each division
- **B** `envoy-104`: no test; the processor traps on a zero, and a handler sends the thread to the error exit of the loop. Not if the program cannot install a handler for faults of the processor.
- **C** `scylladb-057`: one loop looks for a zero in all divisors, then a loop divides without tests
- **D** `scylladb-057`: the same in blocks of 64
- **E**: a zero is replaced by one and a flag is set; the flag is tested at the end

## Go straight to

- rate: no zero, or one in 100 lists: **A**. Gain over B 1.00-1.48x, C 1.00-1.04x, D 1.00-1.01x, E 1.00-1.01x.
- rate: a zero in every second list: **C** (`scylladb-057`). Gain over A 1.25-1.29x, B 2.0-42x, D 1.17-1.24x, E 1.70-1.79x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- In a compiled language B needs assembler: the compiler may assume that no division by zero happens.
- With signed numbers there is a second bad pair, the smallest number divided by -1: x86 traps there too, so every version needs a test for it.
- The handler of B must know the error exit of the thread that trapped: keep it for each thread. Some processors give 0 and do not trap.
- B gains nothing even without zeros, because the test costs no time beside a division, and each trap takes as long as about a thousand divisions.
- Not exactly the same result: within what the output holds after a failure: the results before the zero are not always there.
