# Large memory taken in pieces

Problem: Take 3,000 large pages from a source that gives neighbouring pages or nothing, where a refusal is dear: the source first takes every free page and gives all of them back. All times are from a counted model, not timings of real code.

Search words: hugepages, contiguous, bulk allocation, fallback, retry

## Versions

- **A**: all that is missing; if that is refused, one page, then all the rest again
- **B** `dotnet-211`: all that is missing, at most a limit; each refusal sets the limit to half of the refused size, and it never grows again
- **C** `dotnet-211`: each piece begins with all that is missing and is halved until it works
- **D** `dotnet-211`: each piece begins with the size that worked last; every 16th begins with all that is missing
- **E** `netty-061`: halved at each refusal, doubled after four requests that worked at once
- **F**: always single pages. Not if thousands of pieces are too many to look after later.

## Go straight to

- shape: one free run that is long enough; use: the time in the model: **A**. Gain over B 1.00x, C 1.00x, D 1.00x, E 1.00x, F 1.05x.
- shape: no free run is long enough; use: the time in the model: **F**. Gain over A 1144-2466x, B 4.1-12x, C 5.4-1903x, D 4.1-123x, E 4.1-69x.
  - If thousands of pieces are too many to look after later: **B** (`dotnet-211`). Gain over A 153-510x, C 1.31-154x, D 1.00-10x, E 1.00-5.6x.
- shape: no free run is long enough; use: as few pieces as possible (fewest pieces): **C** (`dotnet-211`). Gain over A 7.1-472x, B 1.10-1.60x, D 1.00-1.43x, E 1.10-1.57x, F 7.1-779x.
- Anything else: **B** (`dotnet-211`), the best over all measured cases without special needs. Gain over A 1.00-510x.

## Notes

- See the path `blocks-from-a-source-that-runs-low` if a refused request costs no more than any other one.
- Nothing was timed: this is a counted model with assumed costs. Assumed: 100 us to take a page, 20 us to give one back, 5 us for a request.
- Refused requests with free runs of 1 to 200 pages: A 2,816, B 7, C 81, D 12, E 13, F none. B paid for it with 42 pieces where C had 26.
- Not exactly the same result: within the number and the length of the pieces; all versions get the same number of pages.
