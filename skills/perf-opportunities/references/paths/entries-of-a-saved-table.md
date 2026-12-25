# Entries of a saved table

Problem: Open a saved table and look up entries in it.

Search words: mmap, deserialize, zero-copy, relocation, snapshot

## Versions

- **A**: the text is parsed, and all entries go into an ordered map
- **B**: a binary image is decoded as a whole into an ordered map. Not if the file has to stay as it is.
- **C** `duckstation-243`: the image is decoded into one sorted array. Not if the file has to stay as it is.
- **D** `mesen2-094`: a hash map from the key to a place in the file; an entry is decoded at its first use. Not if the file has to stay as it is.
- **E** `mesen2-094` + `sqlite-058`: no map: the sorted list of keys in the file itself is searched; an entry is decoded at its first use. Not if the file has to stay as it is.
- **F** `mesen2-094` + `sqlite-058` + `sqlite-060`: the same, and parts that can be worked out are not stored. Not if the file has to stay as it is.
- **G** `postgresql-078` + `aeron-041` + `sqlite-058` + `sqlite-080`: fixed offsets in the file; a search reads the fields in place. Not if the file has to stay as it is.
- **H** `postgresql-078` + `aeron-041` + `sqlite-058` + `sqlite-080` + `sqlite-060`: the same without the parts that can be worked out. Not if the file has to stay as it is.

## Go straight to

- size: any: **G** (`postgresql-078` + `aeron-041` + `sqlite-058` + `sqlite-080`). Gain over A 35-5159x, B 9.5-1273x, C 9.0-1215x, D 9.5-28x, E 3.6-28x, F 4.1-40x, H 1.08-3.3x.
  - If the file has to stay as it is: **A**.

## Notes

- See the path `saved-list-of-many-paths-loaded` if the entries hold texts that share their beginnings.
- Fields that are read in place need a fixed byte order, and all offsets must be tested when the file is opened.
- D to H read from the file at each first use, so its bytes must stay in memory and must not change.
