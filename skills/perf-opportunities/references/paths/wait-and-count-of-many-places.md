# Wait and count of many places

Problem: Keep for each of thousands of places how many runs are left until the next examination, and how often it has failed.

Search words: bit field, backoff, countdown, gc, warmup

## Versions

- **A**: two fields of 32 bits: the runs left and the current wait
- **B** `luajit-118`: one cell of 16 bits for both

## Go straight to

- size: any: **B** (`luajit-118`). Gain over A 1.24-1.29x.

## Notes

- See the path `attempts-that-may-never-succeed` if the question is how long to wait.
- 16 bits limit the longest wait: look at what happens at the largest value.
