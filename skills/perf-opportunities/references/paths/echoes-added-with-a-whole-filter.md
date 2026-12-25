# Echoes added with a whole filter

Problem: Build the response of a room from a list of echoes, each of which is added with the whole filter of its direction.

Search words: reverb, image source, hrtf, impulse response

## Versions

- **A**: every echo adds all values of its filter
- **B** `tan-002`: an echo behind a fixed early limit adds a single value; those before it add the whole filter. Not exact.
- **C** `tan-002`: the same with the limit at a quarter of the response. Not exact.
- **D** `cycles-022`: echoes behind the fixed early limit are not looked at; noise with a strength from a formula takes their place. Not if no formula gives the number of echoes at each moment and how strong they are. Not exact.
- **E** `cycles-022`: the same with the limit at a quarter of the response. Not if no formula gives the number of echoes at each moment and how strong they are. Not exact.

## Go straight to

- size: tens of thousands of echoes, a response of about a second:
  - Compiled for plain x86-64: **B** (`tan-002`). Gain over A 16x, C 1.30x, D 0.99x, E 1.27x.
    - If the result must be exact: **A**.
  - Compiled with AVX-512 allowed: **D** (`cycles-022`). Gain over A 15x, B 1.17x, C 1.65x, E 1.20x.
    - If no formula gives the number of echoes at each moment and how strong they are: **B** (`tan-002`). Gain over A 13x, C 1.41x.
      - If the result must be exact: **A**.
- size: hundreds of thousands of echoes, a response of several seconds: **D** (`cycles-022`). Gain over A 22-26x, B 1.31-1.55x, C 1.96-2.1x, E 1.45-1.64x.
  - If no formula gives the number of echoes at each moment and how strong they are: **B** (`tan-002`). Gain over A 14-20x, C 1.39-1.50x.
    - If the result must be exact: **A**.
- Anything else: **A**, the best over all measured cases without special needs.

## Notes

- See the path `long-response-under-a-deadline` if the response is finished and a signal has to run through it.
- See the path `late-small-terms-of-a-recursion` if each term is made from the one before and not read from a list.
- The limit decides how much is saved and how much is changed. The fixed one was twice the sum of the sides of a small room. Most echoes are late, so an early limit saves most.
- With B to E the level of the late part stayed within one decibel of A in each of four bands. The filters were made up and even in the mean over all directions. Filters of a real head are not: correct the level of each band. Nobody listened to the result.
- If the response only steers a decision and nobody hears it, leave out the echoes behind the limit without a replacement: that is faster still.
- D and E still read the whole list, to find the early echoes. A list in order of time could end at the limit; this was not measured.
- Not exactly the same result: within the part behind a limit, which changes by design: B to E keep its level but not its samples; the part before the limit stays equal to the bit.
