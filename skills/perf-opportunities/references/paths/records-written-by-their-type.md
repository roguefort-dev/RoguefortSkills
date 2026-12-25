# Records written by their type

Problem: Write records as JSON text; a description says which fields a type has.

Search words: serialize, reflection, code generation

## Versions

- **A**: the description is walked for every value, and the names are quoted each time
- **B** `simdjson-041`: the same walk, but each name is stored in its final form, with quotes and colon
- **C** `varnish-054`: the same walk as A, but numbers are written straight into the free end of the output and not into a text of their own first
- **D** `ppsspp-008`: the description is turned once into nested functions, one for each field
- **E** `ppsspp-008` + `simdjson-041`: nested functions, and names in their final form
- **F** `ppsspp-008` + `simdjson-041` + `varnish-054`: nested functions, names in their final form, numbers straight into the output
- **G** `dolphin-334` + `simdjson-041` + `varnish-054`: a flat list of steps that one loop runs; fixed text of neighbours is joined, numbers go straight into the output
- **H** `kafka-082` + `simdjson-041` + `varnish-054`: a function for the type, made when the program is built. Not if the types are known only when the program runs.

## Go straight to

- size: any: **H** (`kafka-082` + `simdjson-041` + `varnish-054`). Gain over A 3.1-3.4x, B 2.8-3.3x, C 1.77-1.89x, D 3.0-3.4x, E 2.7-3.2x, F 1.37-1.46x, G 1.44-1.57x.
  - If the types are known only when the program runs: **F** (`ppsspp-008` + `simdjson-041` + `varnish-054`). Gain over A 2.2-2.4x, B 1.99-2.3x, C 1.22-1.35x, D 2.2-2.4x, E 1.93-2.2x, G 1.05-1.08x.

## Notes

- Keep the functions or steps of a type for its next record, or the building costs more than it saves.
- Numbers straight into the output need a test for the room of the longest number first.
- B finds each stored name through a hash table. Names kept in the description itself save that.
