# Words that end in a zero

Problem: Cut words and numbers out of a text in a buffer, each for a function that wants a zero byte at its end.

Search words: tokenizer, null-terminated, c string, in-situ parsing, csv

## Versions

- **A**: each word is copied to memory of its own, with a zero behind it
- **B**: the words are copied one after the other into a second buffer, each with a zero behind it
- **C** `yyjson-008`: the text is changed in place: the end of the last word is remembered, and its zero is written when the next word begins
- **D**: the text is changed in place: the separator is read into a register, the zero is written over it at once, and the register decides what comes next. Not if the step that ends a word cannot hand its separator to the step that comes next.

## Go straight to

- size: any: **C** (`yyjson-008`). Gain over A 2.1-7.6x, B 1.28-1.54x, D 0.90-1.00x. Slower than D in "20 KB, words of up to 3 bytes" (compiled for plain x86-64).

## Notes

- C and D destroy the text, and the words live only as long as its buffer.
- In C a word has no zero behind it until the next one begins. Write the last zero at the end of the text.
- If no separator stands behind the last word, the buffer needs one byte more for its zero.
- B: give the second buffer its full size first, or keep places, not addresses: when it grows, the words move.
- In D nothing has to be remembered. Where one loop ends the word and also reads the separator, it is the simpler way.
