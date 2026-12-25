# Results for several consumers

Problem: Give each of several consumers the results that are meant for it.

Search words: scatter, group by, counting sort, fan-out

## Versions

- **A**: every consumer reads all results and leaves out those of others
- **B** `bevy-090`: each result is appended to a list of its consumer; the lists are kept between rounds
- **C** `meshopt-078`: results are counted for each consumer, then written into one array with a start for each consumer

## Go straight to

- size: any: **B** (`bevy-090`). Gain over A 2.2-38x, C 1.10-1.29x.

## Notes

- See the path `many-small-lists-handed-on` if one reader takes all lists.
- See the path `batch-spread-over-a-few-outputs` if items come in batches and a list is sent as soon as it is full.
- The lists that are kept may be cleared only when all consumers are done.
