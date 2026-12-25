# Date in each response

Problem: Write the current date as text into every response of a server.

Search words: http date, strftime, timestamp, clock

## Versions

- **A**: the time is asked and formatted with the general formatter for each response
- **B** `sqlite-124`: the time is asked for each response, the digits are written directly
- **C** `duckdb-094`: the time is asked for each response; the text is made again only if the second has changed
- **D** `haproxy-082`: a coarse clock is read for each response; the exact time is asked only if it has moved
- **E** `haproxy-082` + `nginx-068`: the time is asked once for each turn of the loop, all its responses share the text
- **F** `nginx-068`: the loop makes the text again once a second and otherwise only copies it

## Go straight to

- rate: one response in a turn of the loop: **D** (`haproxy-082`). Gain over A 25-27x, B 10-11x, C 6.4-6.6x, E 6.4-6.6x, F 1.10-1.18x.
- rate: 16 responses or more in a turn of the loop: **F** (`nginx-068`). Gain over A 34-38x, B 14-15x, C 8.7-9.2x, D 1.40-1.42x, E 1.06-1.44x.
- Anything else: **F** (`nginx-068`), the best over all measured cases without special needs. Gain over A 23-38x.

## Notes

- See the path `head-of-a-reply` for the whole head of the reply.
- The text belongs to one thread. If threads share it, exchange it as a whole, so that nobody copies half of it.
- In E and F, a turn that takes long keeps the old date for that time.
- Not exactly the same result: within the age of the text: D can be one tick of the coarse clock late, E one turn of the loop, F about a second.
