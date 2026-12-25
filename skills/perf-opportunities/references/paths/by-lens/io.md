# Problems: io (54)

Format: `page | problem`. The page is ../<page>.md.

- batches-read-ahead-of-use | Read blocks of rows from a slow store in order and work on them: how much is asked for in advance?
- blocks-in-a-row-from-a-file | Read blocks of a file that lie one after the other.
- cache-whose-stored-total-is-wrong | A cache on disk keeps its total size as a number in a file; if the number is wrong, entries are deleted for nothing or too few leave.
- cached-file-read-by-a-map | Read pieces at random places of a file whose pages are mostly in memory.
- columns-joined-by-chance-of-use | Read the columns of the next group of rows from a distant file, when some columns are needed only if a filter lets a row pass.
- delay-memory-that-starts-silent | Start a delay line in memory that was used before; reads before the first full round must give silence.
- facts-about-many-files | Find size and kind of each of 200 files in a folder.
- file-names-looked-up-beside-a-listing | A program lists a folder for its own use and also needs to know which of a few file names exists there.
- files-merged-in-several-rounds | There are more sorted files than one merge can take; merge some of them first, so that a last merge can take the rest.
- files-of-a-package-and-their-marker | Write the files of a package; a marker file, which says that the package is complete, must not exist before the others.
- flags-set-back-in-each-round | Set a flag of every element back to its default before the real values are computed.
- folder-trees-put-into-a-target | Put many folder trees into one target folder.
- instances-that-start-from-an-image | Give each new instance a memory that begins with the same start data, run it, and throw its changes away.
- large-file-made-before-use | Make a file of a known large size that will be filled later.
- large-value-in-a-commit | Commit one large value: it must be safe, and in the end stand in its place in the data file.
- lines-of-a-log-in-a-buffer | Write a short line to a log file for each event.
- log-records-beside-the-main-write | Write a small record about each main write to a slower place, without holding up the main write.
- many-buffers-in-mapped-files | A program opens 24 buffers of 64 KB as mapped files, touches them and closes them again.
- many-inserts-in-one-commit | Make many small inserts durable, each of which also changes a running total.
- merge-width-under-a-memory-budget | Merge many sorted files whose batches have different sizes, with a budget of memory for the batches that are held.
- one-of-a-few-files-in-a-folder | Find which of a few possible file names exists in a folder, for example a file with settings.
- pages-missing-in-a-cache | Read a range of pages through a cache, where some pages are there and the others must come from the disk.
- pages-of-a-mapped-file | List the records of a mapped file and send each one with a number that is worked out on the way.
- parts-of-a-remote-file-with-an-index | Open a file in a slow remote store whose index stands at its end, and read some or all of its parts.
- parts-written-as-they-finish | Threads finish the parts of a file in any order; write them to the file.
- pass-file-on | Copy a file to another place on the same disk.
- picture-stored-as-two-fields | Copy an interlaced picture; the rows of both fields (even rows and odd rows) already lie in turn, without a gap, in one block of memory.
- private-copy-of-a-file | Load a file into memory that the program may change, without changing the file.
- questions-to-a-distant-source | Go through a ranked list and take the first item that passes a test, when each item must be asked for from a service far away.
- random-pages-of-an-open-file | Read pages at random places of a large file that stays open.
- ranges-read-from-a-remote-file | Read many known parts of a file from a store that answers slowly (requests over a network).
- read-or-map-file | Go once through a whole file that is not open yet, from the first byte to the last.
- reader-served-by-a-helper | A helper thread reads the input of a program and hands it over; decide how much it reads for each request.
- reads-a-decoder-will-make | A decoder needs some buffers of a file that lies behind slow requests; load them.
- record-with-one-busy-field | A record holds a field that is written in each round and an input that rarely changes; whoever sees a new change stamp has to pass the input on.
- replies-that-wait-for-the-log | A server answers commands of many clients; the answer to a write may go out only after the log is on the disk.
- samples-read-at-any-place-of-a-file | A program asks for single samples of a file by their position; a buffer holds a part of the file.
- scattered-reads-past-the-file-cache | Read 2,048 blocks of 16 KB from scattered places of a file on a solid-state disk, past the cache of the system.
- scratch-data | Write temporary data piece by piece and read it back once.
- settings-for-another-part-of-the-program | Hand 20 settings to another part of the same program.
- short-messages-between-two-processes | Send messages of 64 bytes from one side to another one on the same machine.
- size-of-reads-from-a-disk | Choose the size of a read for a file that is read from start to end from a solid-state disk, past the cache of the system.
- slots-cleaned-before-the-next-use | The slots of a pool are used by one user after the other; the pages of a slot must be empty again before the next user gets it.
- small-files-read-whole | Read a whole file, already in the cache of the system, into memory of exactly its size.
- small-files-that-live-briefly | Each flush of a store writes a small file, ten files of one size are merged into a larger one and deleted, and now and then all files must be safe on disk.
- space-while-large-files-are-merged | Merge several large sorted files into one sorted result without running out of space on the disk.
- start-of-a-file-asked-again | Answer questions about the first 16 bytes of a file, again and again.
- state-kept-for-a-moment | A program saves its state of 8 MB in 2,000 pieces through one stream, to take it back later in the same run.
- steps-of-a-file-on-a-helper-thread | A main loop must not wait: read and decode files in steps, on helper threads or in the loop itself.
- steps-of-a-transaction-that-may-fail | Store many items in a database when a step can fail for a reason that passes, such as a lock that is held by somebody else.
- surplus-blocks-after-a-phase | A program works in phases, each with its own need of memory in blocks of 1 MB; decide after each phase which free blocks go back to the system.
- transfer-to-memory-or-a-register | Copy a block of 64 to 2,000 bytes to an address that is either plain memory or a register of a device.
- uncached-read-pattern | Read 2,048 pages of 16 KB from a solid-state disk in the order of their keys, past the cache of the system.
- writes-that-may-change-nothing | Writes mark elements as changed and a reader works on each marked one, but most writes bring the value that is there already.

Pages in other lists that use a technique of this lens: buffer-rewritten-while-a-device-reads-it, bytes-passed-between-two-ends, cache-entries-packed-by-use, changes-stored-in-a-slow-place, cleaning-paid-by-those-who-take, common-versions-over-a-network, compiled-code-read-from-a-file, completion-to-object-and-kind, csv-block-to-columns, data-that-travels-with-commands, decode-short-runs, digest-over-scattered-pieces, draws-that-change-a-few-settings, entries-of-a-new-period, entries-that-must-be-visible-at-once, equal-files-from-many-packages, event-list-that-came-back-full, few-random-bytes-at-a-time, file-sent-over-a-connection, files-looked-for-in-many-folders, first-use-of-large-buffer, folders-above-sorted-names, history-of-changing-values, large-table-emptied-between-tasks, lock-asks-who-holds-it, lookups-in-a-store-of-packed-blocks, many-files-checked-for-changes, many-small-files-put-into-a-tree, memory-reset-between-requests, message-in-pieces, new-names-checked-in-a-batch, next-id-in-a-list-of-blocks, numbers-from-a-buffered-stream, oldest-unused-cache-entry, one-small-file-of-a-remote-archive, one-timer-for-many-deadlines, output-into-a-list-of-buffers, packages-fetched-and-unpacked, packed-records-for-a-receiver-with-the-old-ones, part-of-a-packed-picture, place-in-a-text-made-of-pieces, pool-after-a-peak, random-words-from-a-block-generator, read-announcements-for-a-loaded-file, reader-restarted-by-a-queue, record-made-of-several-pieces, records-copied-into-a-new-file, reports-for-a-list-of-ids, rows-sent-to-several-consumers, saved-list-of-many-paths-loaded, send-a-reply-of-many-pieces, separators-outside-quotes, slots-prepared-for-a-kind, small-files-served-again-and-again, small-records-written-to-a-new-file, state-of-a-paused-stream, stored-reply-that-is-checked-again, tiles-missing-in-a-batch, undo-point-before-each-unit, uses-noted-by-many-readers
