# Tree with a few changed parts

Problem: Keep a tree of boxes over a scene of many parts when some of the parts have changed.

Search words: refit, rebuild, tlas, sah, dynamic

## Versions

- **A**: one tree over all items is built again
- **B** `embree-024`: each part has a tree of its own; only the trees of changed parts are built again, and a small tree over the parts

## Go straight to

- use: the time for building counts: **B** (`embree-024`). Gain over A 1.18-106x.
- use: the time of the queries counts: **A**. Gain over B 1.11-7.1x.
- Anything else: **B** (`embree-024`), the best over all measured cases without special needs. Gain over A 0.14-106x. Slower than A in "1000 parts overlapping, ns per query" (compiled for plain x86-64).

## Notes

- See the path `tree-after-items-moved` if boxes only moved a little and none was added or removed.
- See the path `parts-with-few-items` if the parts hold only one to four items.
- Each query pays for the extra level of B, and far more if the parts lie on top of each other than if they lie apart. Weigh this against the time that B saves in building.
- Measured with parts of 200 items; 1, 10 or 100% of them changed. B was the faster build even if all parts had changed.
