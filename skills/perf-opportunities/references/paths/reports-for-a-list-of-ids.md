# Reports for a list of ids

Problem: Fetch the reports for 200 ids from a service far away, when only a few ids have one.

Search words: parallel requests, concurrency, bloom filter

## Versions

- **A**: one question for each id, one after the other
- **B** `postgresql-177`: one question for each id, fifty under way
- **C** `postgresql-060`: one question returns the ids that have a report; then one question for each of these
- **D** `postgresql-060`: one question with all ids returns the reports. Not if the service has no question that takes many ids and returns the reports.

## Go straight to

- size: any: **D** (`postgresql-060`). Gain over A 154x, B 3.2x, C 1.73x.
  - If the service has no question that takes many ids and returns the reports: **C** (`postgresql-060`). Gain over A 89x, B 1.84x.

## Notes

- See the path `questions-to-a-distant-source` if you stop at the first item that passes.
- Nothing was timed: a clock is computed. Assumed: 30 ms from question to answer, a line of 20 MB/s, 20 KB for each report, 50 questions under way at most, a report for one id in twenty.
- Services limit the length of a question. Cut long lists into parts and send the parts together.
