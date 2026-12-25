# Items through several stages

Problem: Each item passes through three stages of work, the last of which needs the other two.

Search words: pipeline, dependency, queue

## Versions

- **A**: a thread for each stage, and a queue with a lock between each pair of stages. Needs several free threads.
- **B**: a thread for each stage, and a ring between each pair of stages through which the items are copied. Needs several free threads.
- **C**: the same rings, but the first two stages work side by side. Needs several free threads.
- **D** `haproxy-056`: the items stay in one ring, and rings of slot numbers lie between the stages. Needs several free threads.
- **E** `disruptor-038`: all stages read the same ring, one after another; each reports its place after a whole batch. Needs several free threads.
- **F** `disruptor-038`: the same ring, the first two stages side by side. Needs several free threads.
- **G** `disruptor-038`: one ring, one after another, each stage reports its place every 16 items. Needs several free threads.
- **H** `disruptor-038`: one ring, the first two side by side, reports every 16 items. Needs several free threads.
- **I** `polars-107`: the first two stages run on one thread. Needs several free threads.
- **J** `polars-107`: all three stages run on one thread, behind one ring. Needs several free threads.
- **K**: no other thread: the source does all the work itself

## Go straight to

- use: next to no work in a stage: **K**. Gain over A 9.8-102x, B 2.4-41x, C 6.0-38x, D 1.32-79x, E 2.1-48x, F 2.5-52x, G 2.1-50x, H 2.6-53x, I 2.1-33x, J 1.03-20x.
- use: about 100 ns or more in each stage; rate: a steady stream: **G** (`disruptor-038`). Gain over A 1.08-2.1x, B 1.00-1.29x, C 1.03-1.34x, D 1.00-1.01x, E 1.03-2.7x, F 1.00-1.87x, H 1.00-1.01x, I 1.93-2.7x, J 2.8-3.0x, K 2.9-3.0x.
  - On one thread: **K**.
- use: about 100 ns in each stage; rate: one item at a time, the next follows when it is done: **K**. Gain over A 2.1-2.6x, B 1.43-2.1x, C 1.17-1.76x, D 1.71-1.82x, E 1.47-1.60x, F 1.20-1.29x, G 1.53-1.62x, H 1.25-1.29x, I 1.36-1.41x, J 1.19-1.28x.
- use: about 1,000 ns in each stage; rate: one item at a time, the next follows when it is done: **F** (`disruptor-038`). Gain over A 1.59-1.60x, B 1.45-1.46x, C 1.01x, D 1.48x, E 1.46x, G 1.46-1.47x, H 1.00x, I 1.45x, J 1.43x, K 1.36-1.37x.
  - On one thread: **K**.
- Anything else: **K**, the best over all measured cases without special needs. Gain over A 0.37-102x. Slower than A in "1000 ns for a stage, steady stream" (compiled with AVX-512).

## Notes

- See the path `stages-that-wait-for-the-one-before` if a chain of stages on one ring exists and only the waiting is in question.
