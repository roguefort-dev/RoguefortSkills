# One timer for many deadlines

Problem: Many entries each have a deadline; a timer must take them out when they are due.

Search words: timer heap, timer wheel, sleep, timerfd, expire

## Versions

- **A**: a timer for each entry, cancelled and started again when its deadline changes
- **B** `tokio-106`: a timer for each entry, which is moved when its deadline changes
- **C** `tokio-109`: one timer for the earliest deadline, moved each time that this changes
- **D** `curl-024` + `netty-145`: one timer, moved only when the earliest deadline gets earlier; else it fires once for nothing
- **E** `nginx-028`: one timer; a deadline that moved by less than a second counts as the same. Not if entries must go at their exact time.
- **F** `caffeine-077`: one timer that fires at most about once in a second and takes out all that is due. Not if entries must go at their exact time.
- **G** `envoy-034`: one timer for the oldest entry in the order of use; nothing is done when an entry comes. Not if entries live for different times.

## Go straight to

- use: each entry gets its deadline once (fewest per 1000): **F** (`caffeine-077`). Gain over A 36-3960x, B 36-3960x, C 72-3960x, D 72-3960x, E 36-3960x, G 1053x.
  - If entries must go at their exact time: **A**. Gain over B 1.00x, C 1.00-2.0x, D 1.00-2.0x, G 1.00x.
- use: the deadlines of living entries are moved again and again (fewest per 1000): **F** (`caffeine-077`). Gain over A 79800x, B 40000x, C 237x, D 200x, E 206x, G 200x.
  - If entries must go at their exact time: **D** (`curl-024` + `netty-145`). Gain over A 398x, B 200x, C 1.18x, G 1.00x.

## Notes

- See the path `entries-with-own-lifetimes` if the question is how the entries are kept so that the due ones are found.
- Counted in a model, not timed: starting, moving and cancelling a timer count as one operation each. A and B also keep a timer in memory for each entry.
- C to F need the entries in an order by deadline, G only in the order of use.
- Not exactly the same result: within the time by which an entry goes too late: F more than a second, E a little less, the others none.
