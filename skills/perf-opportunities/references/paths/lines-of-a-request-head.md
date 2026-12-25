# Lines of a request head

Problem: Take the head of a web request apart into names and values, and answer the few questions of the handler about it.

Search words: http, lazy parsing, perfect hash

## Versions

- **A**: a pass each for line end, colon, name and value; name and value are copied into a hash table
- **B** `sqlite-014`: one pass finds and checks all of it with a table of byte classes; then the hash table
- **C** `sqlite-014` + `dragonfly-006`: one pass; the copies stand in a list that is searched from the front
- **D** `sqlite-014` + `dragonfly-006` + `h2o-039`: the list holds places in the head instead of copies
- **E** `sqlite-014` + `dragonfly-006` + `h2o-039`: as D; the end of a value is searched 16 bytes at a time
- **F** `sqlite-014` + `dragonfly-006` + `h2o-039` + `netty-107`: as E, but the first 16 bytes of a value one by one
- **G** `sqlite-014` + `dragonfly-006` + `h2o-039` + `netty-107` + `h2o-002`: as F; usual names get a number in the list, and the handler asks by number
- **H** `sqlite-014` + `dragonfly-006` + `h2o-039` + `netty-107` + `envoy-004`: as F; usual names have fields of their own outside the list
- **I** `sqlite-014` + `dragonfly-006` + `h2o-039` + `netty-107` + `envoy-004` + `ppsspp-012`: as H; cookies are taken apart only when somebody asks
- **J** `sqlite-014` + `dragonfly-006` + `h2o-039` + `netty-107` + `envoy-004` + `ppsspp-012` + `sqlite-002`: as I; from 32 lines on, a hash index over the list

## Go straight to

- size: up to a few dozen lines: **I** (`sqlite-014` + `dragonfly-006` + `h2o-039` + `netty-107` + `envoy-004` + `ppsspp-012`). Gain over A 4.7-6.1x, B 3.8-4.6x, C 1.65-2.4x, D 1.38-2.1x, E 1.14-1.62x, F 1.27-1.73x, G 1.31-1.82x, H 1.14-1.71x, J 1.03-1.08x.
- size: hundreds of lines: **E** (`sqlite-014` + `dragonfly-006` + `h2o-039`). Gain over A 6.2-6.3x, B 4.9-5.2x, C 1.67-1.75x, D 1.22-1.28x, F 1.10-1.12x, G 1.21-1.26x, H 1.16-1.17x, I 1.11-1.12x, J 3.3-3.5x.
- Anything else: **I** (`sqlite-014` + `dragonfly-006` + `h2o-039` + `netty-107` + `envoy-004` + `ppsspp-012`), the best over all measured cases without special needs. Gain over A 4.7-6.1x.

## Notes

- From D on the bytes of the head must stay where they are until the request is done.
- A list that is searched from the front takes time for lines times questions, so limit the number of lines.
- Below 32 lines J makes no index and does the same work as I, with a few tests more. In the measurement one request in ten asked for a cookie.
- Of several lines with the same name all versions give the first one.
