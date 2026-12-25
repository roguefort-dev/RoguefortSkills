# Inner loop that stops at events

Problem: A loop works step by step; every now and then an event comes, which has to be handled before the next step. The steps are counted.

Search words: scheduler, countdown, interrupt, polling

## Versions

- **A**: the inner loop ends at each event; the outer loop handles the event and starts the inner loop again
- **B** `ppsspp-064`: the event is handled and the new budget set inside the inner loop, which goes on

## Go straight to

- rate: an event about every 10 steps: **B** (`ppsspp-064`). Gain over A 1.13x.
- rate: an event about every 1,000 steps: **A**. Gain over B 1.00x.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- The inner loop still needs a way out, for example when the program has to stop.
