# Metric kept under a name

Problem: Count events in a metric that has a name in a report.

Search words: handle, registry

## Versions

- **A**: each event looks the metric up by its name in a table
- **B** `envoy-161`: the metric is looked up once, and its address is kept; each event does an atomic addition
- **C** `envoy-161`: the address is kept; each event does a plain atomic load and an atomic store. Not if several threads add to the same metric.
- **D** `haproxy-036`: each event raises a field of the object it works on anyway; the report reads that field. Not if several threads add to the same metric.

## Go straight to

- size: any: **D** (`haproxy-036`). Gain over A 6.5-12x, B 1.29-1.98x, C 0.97-1.77x.
  - If several threads add to the same metric: **B** (`envoy-161`). Gain over A 4.9-6.0x.

## Notes

- See the path `count-by-metric-name` if the name is put together from parts at each event.
- See the path `counters-of-many-objects` if several threads raise the same counter.
- With load and store two threads lose counts if they write at the same time.
- The report must know every object: an object that ends has to hand its number over before its memory is released.
- The events here come from one thread; an atomic addition gets much slower when several threads raise the same metric.
