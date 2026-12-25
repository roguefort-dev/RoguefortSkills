# Speed from measurements

Problem: Say how fast something runs at the moment, from measurements of an amount and the time since the last one, each off by up to 30%.

Search words: moving average, ewma, throughput, bandwidth estimate

## Versions

- **A**: the last 10 measurements are kept in a list and added up for each question
- **B** `sqlite-050`: amount and time of the last 10 are kept as sums; the new one is added, the oldest is subtracted
- **C** `v8-111`: one number moves towards each new measurement; the old value keeps a weight of one half to the power of the time that has passed
- **D** `v8-111` + `box2d-035`: the same; the weight is a fraction, one over one plus a multiple of the time, in place of the power
- **E** `kafka-037` + `nginx-012`: one number moves by a fifth towards each new measurement, whatever its time. Not if the times between measurements differ widely.

## Go straight to

- use: the time counts, and the speed is asked after each measurement: **D** (`v8-111` + `box2d-035`). Gain over A 2.2x, B 1.27-1.45x, C 1.44-1.47x, E 1.00-1.19x.
- use: the time counts, and the speed is asked after 50 measurements: **A**. Gain over B 2.3-2.7x, C 2.4-2.6x, D 1.70-1.78x, E 1.73-2.0x.
- use: the error counts; shape: even times between measurements (lowest share): **E** (`kafka-037` + `nginx-012`). Gain over A 0.94-1.18x, B 0.94-1.18x, C 0.81-1.40x, D 0.78-1.46x. Slower than C in "constant speed: error" (compiled for plain x86-64), D in "constant speed: error" (compiled for plain x86-64).
  - If the times between measurements differ widely: **A**. Gain over B 1.00x, C 0.86-1.19x, D 0.83-1.24x. Slower than C in "constant speed: error" (compiled for plain x86-64), D in "constant speed: error" (compiled for plain x86-64).
- use: the error counts; shape: times from 0.1 to 300 ms, and the speed changes (lowest share): **C** (`v8-111`). Gain over A 1.29-2.2x, B 1.29-2.2x, D 1.01-1.39x, E 1.08-2.0x.
- Anything else: **D** (`v8-111` + `box2d-035`), the best over all measured cases without special needs. Gain over A 0.56-2.2x. Slower than A in "a new speed every 2 s, irregular times, asked after 50" (compiled with AVX-512).

## Notes

- The versions give different numbers by design. Choose limits anew when you change the version.
- The sums of B collect rounding errors with floats. Add them up anew now and then, or use whole numbers.
- C to E start from 0, so the first values are too low.
- A measurement with a time of 0 must not divide: here its amount waits for the next one.
- The errors depend on the chosen memory: 10 measurements, a half after 50 ms, or a fifth for each new one. Choose it for your own changes of speed.
- Not exactly the same result: within what each version calls the present speed: A and B take the last 10 measurements, C and D weigh them by age, E gives each new one a fifth.
