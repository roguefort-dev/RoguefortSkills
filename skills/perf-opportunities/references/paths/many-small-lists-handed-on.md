# Many small lists handed on

Problem: Hand a list of small lists on to the next stage, which reads them once.

Search words: flatten, csr, nested

## Versions

- **A**: a new copy of each list
- **B**: each list is copied into a list that is kept from the last time
- **C** `meshopt-078`: counts and elements one after the other in one new array
- **D** `meshopt-078`: counts and elements in one array that is kept from the last time
- **E** `meshopt-078`: all elements in one array and the starts in a second one, both kept

## Go straight to

- size: any: **B**. Gain over A 3.3-6.6x, C 0.97-1.48x, D 0.90-1.34x, E 0.94-1.10x. Slower than D in "100000 lists of 0 to 4 numbers" (compiled for plain x86-64).

## Notes

- See the path `results-for-several-consumers` if each consumer needs only a part of the elements.
- With the counts between the elements, the lists can only be read from the front.
- An array or list that is kept may be filled again only when its reader is done.
