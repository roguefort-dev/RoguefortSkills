# File names looked up beside a listing

Problem: A program lists a folder for its own use and also needs to know which of a few file names exists there.

## Versions

- **A**: the folder is listed, and then listed again to look for the names
- **B** `oxc-116`: the folder is listed, and the system is asked for each name; after a hit the folder is listed once more for the spelling
- **C** `ripgrep-060`: the names are looked up in the list that is there

## Go straight to

- size: any: **C** (`ripgrep-060`). Gain over A 1.91-1.99x, B 1.00-5.6x.

## Notes

- See the path `one-of-a-few-files-in-a-folder` if nobody needs the list.
- The list shows the folder at one moment. A file that is made later is missed.
