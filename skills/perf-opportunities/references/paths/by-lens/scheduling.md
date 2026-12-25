# Problems: scheduling (40)

Format: `page | problem | search words`. The page is ../<page>.md. "(graphics card)" marks work that was timed on one.

- attempts-that-may-never-succeed | A place in a program is examined from time to time for a faster way; if it does not fit now, when is it examined again? | backoff, retry, exponential, polling
- background-work-beside-requests | Background work is done in small pieces with pauses, so that it takes a given share of the time (here 1%). | throttle, sleep, duty cycle, backoff, idle
- backlog-under-a-lock | A large backlog must be worked off under a lock that requests need as well. | mutex, yield
- blocks-whose-costly-ones-stand-together | Share many small blocks among threads and add up the results, when some blocks cost much more than others. | load balance, static schedule, interleaved, omp
- branches-of-work-in-idle-lanes | Some lanes hold an item with several equal branches of work, other lanes are idle; run all branches. | simt, divergence, ray
- cache-entries-packed-by-use | Entries of a cache on disk are packed when they are stored, and the caller waits for it. | async, background, compress
- clock-that-tests-can-stop | Read the time from a clock that tests can stop, though it is hardly ever stopped. | mock, time source
- device-waits-while-commands-are-recorded | A program records many small steps for a graphics processor that depend on each other, and hands the commands over. (graphics card) | submission, command buffer, queue submit, batching
- entries-with-own-lifetimes | Each entry has a lifetime of its own; take it out when it is due, or earlier when it is cancelled. | ttl, timer wheel, deadline, expire
- helper-started-after-the-own-work | A program has its own files to work on and also a helper program to run; the two do not need each other's results. | async, subprocess
- how-many-reads-at-a-time | Decide how many reads, each with steps of work and waits for the disk, may run at the same time on one processor. | concurrency limit, hill climbing, queue depth, thread pool
- item-passed-between-two-tasks | Pass items from a writing task to a reading task when all tasks take turns on one thread. | channel, wakeup, async, coroutine, yield
- lanes-that-choose-different-tables | Read one value for each lane from tables, when the lanes can want different tables. | bindless, waterfall
- leftover-items-of-equal-shares | Cut n items of about equal cost into shares for t threads, when n does not divide by t. | static schedule, remainder, chunk, ceil
- lock-given-to-a-waiting-writer | The last reader leaves a read-write lock and makes a waiting writer its owner; the writer must now get a processor. | handoff, wakeup, futex, writer starvation, scheduler
- next-ready-instruction | Put the instructions of a block into an order in which each one comes after its inputs, and the most expensive one that is ready comes next. | instruction scheduling, topological sort, list scheduling
- one-job-on-unequal-devices | Share one job between a fast and a slow worker so that it ends as early as possible. | heterogeneous, hybrid, load balance, big.little
- one-timer-for-many-deadlines | Many entries each have a deadline; a timer must take them out when they are due. | timer heap, timer wheel, sleep, timerfd, expire
- parallel-call-inside-a-parallel-job | A part of a parallel job calls a routine that would like to use several threads itself. | thread pool, work stealing, deadlock, fork-join
- partners-that-wake-each-other | Two tasks answer each other in turn, while other tasks compute; decide where a scheduler puts the task that was just woken. | wakeup, yield, run next, ping-pong
- parts-of-very-different-size-as-tasks | Search a set of data parts of different length with a pool of threads, where every task costs a fixed amount to start. | task granularity, bin packing, executor
- pieces-for-a-pool-of-workers | Cut one picture into pieces for a pool of threads so that it is done as early as possible. | tile, band, thread pool, load balance
- pieces-of-several-pictures-at-once | Several pictures are in flight in a pool of threads; choose into how many pieces each one is cut. | parallel, pipeline, latency, frame threading
- rows-of-a-triangle-in-threads | Share the rows of a lower triangle among threads, though each row is longer than the one before. | square root, triangular, load balance
- rows-of-uneven-length-in-threads | Share the rows of a packed table among threads, when the rows may differ in length. | csr, load balance, nonzero
- senders-that-begin-at-the-same-target | Several senders deal out their batches in turn to a number of targets. | round-robin, random offset, load balance, sharding, exchange
- share-out-last-tasks | Some tasks of many rows each go to a fixed team of threads; in the last round most threads would have nothing to do. | work stealing, load balance, thread pool, makespan
- shares-for-each-round-on-unequal-devices | Devices of different speed share the work of each round, and each round ends with the last of them. | load balance, heterogeneous, multi-gpu
- stages-of-a-graph-fed-in-batches | Items flow in batches through a graph of processing stages whose branches meet again; choose which waiting stage runs next. | scheduler, topological order, dataflow, packet graph, bitmap
- submit-tasks-to-sleeping-workers | One thread puts tasks into a shared queue, and seven workers wait for them. | semaphore, condition variable, wakeup, thread pool, spin
- tasks-ordered-by-what-they-read-and-write | Each task names the things that it reads and writes; work out which tasks must wait for which, so that the others can run at the same time. | dependency graph, ecs, scheduler, conflict, access
- tasks-that-make-tasks | Worker threads run small tasks, and tasks make new ones for the same workers. | work stealing, deque, thread pool, fork-join, lock-free
- tasks-that-wait-for-others | Run tasks of which each needs the results of one or two others, on several threads. | task graph, dag, atomic counter, continuation
- tasks-with-many-inputs | Run tasks of which most need the results of dozens of others, on several threads. | task graph, dag, atomic counter, topological sort
- threads-for-the-stages-of-a-pipeline | Work goes through several stages; choose how many threads each stage gets. | bottleneck, throughput, balance, backpressure
- threads-that-share-a-core | Choose the number of threads for a job on cores that offer two processors each. | smt, hyperthreading, physical cores, affinity, cpu count
- tiles-that-do-not-divide-by-the-threads | Each tile is a sum over many rows of equal cost, and whole tiles are given to threads, although their number does not divide by that of the threads. | load balance, static schedule, partial sums, remainder
- wait-and-count-of-many-places | Keep for each of thousands of places how many runs are left until the next examination, and how often it has failed. | bit field, backoff, countdown, gc, warmup
- workers-over-a-forward-source | Let several threads work on the tiles of a picture whose source can only be read forward, row after row. | scanline, decode, producer, sliding, lazy image
- yield-from-long-work | Let a long loop on a shared thread look for other work about every half millisecond. | preemption, cooperative, time slicing, budget, clock

Pages in other lists that use a technique of this lens: 94. The lines of ../../index/scheduling.md name them.
