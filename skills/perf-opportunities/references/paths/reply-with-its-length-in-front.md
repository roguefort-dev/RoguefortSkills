# Reply with its length in front

Problem: Write a reply of many numbers and short texts whose total length stands in front of it.

Search words: length prefix, backpatch, serialize

## Versions

- **A**: a string for each value, appended to a body, which is appended to the reply
- **B** `haproxy-070`: the values are written straight into a body, which is then copied behind its length
- **C** `redis-168`: a first pass adds up the lengths, then all is written at its final place
- **D** `haproxy-070`: room for the length is left free, the values follow, and the length is written last
- **E** `h2o-043`: the same with room for ten digits, which are written from right to left; the reply starts where they end. Not if the length has to be a number of fixed width.
- **F** `aeron-047`: room for the largest possible reply is taken at once, and nothing is tested while writing. Takes more memory.

## Go straight to

- size: any: **D** (`haproxy-070`). Gain over A 3.1-6.1x, B 1.00-1.23x, C 1.06-1.36x, E 0.99-1.09x, F 0.97-1.03x.

## Notes

- See the path `destination-that-lends-its-memory` if the output goes in blocks to a destination that can lend memory.
- See the path `found-values-kept-until-the-reply` for the values before they are written.
- See the path `integer-with-its-length-in-front` for a single number.
- See the path `record-behind-its-length` if records are nested.
- Reserve the room for a value before it is written. In F this is done once: 201 bytes for each value here.
- Test that the length fits into its field.
- Not exactly the same result: within the form of the length: E writes it as decimal digits and a line end, the others as four bytes.
