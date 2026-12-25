# Problems: gpu-rendering (20)

Format: `page | problem`. The page is ../<page>.md.

- buffer-rewritten-while-a-device-reads-it | A program writes a buffer anew while the device may still have to read the old content.
- cells-and-repetitions-in-groups-of-lanes | Run a grid of cells and repetitions in groups of 32 lanes, where the program depends on the cell.
- changed-entries-sent-to-a-device | Bring a dense array of entries on a device up to date when some entries changed.
- data-that-travels-with-commands | Send pieces of data of many sizes to a device together with commands.
- draw-calls-for-a-list | Send a list of items to draw with few calls.
- drawing-that-switches-between-pictures | Run a list of draws and clears that go to several pictures, some of which are read later, in as few render passes as possible.
- draws-broken-by-a-mode | Draw rectangles in a fixed order, some with a picture and some without, in as few draw calls as possible.
- draws-that-change-a-few-settings | Send the changed ones of 32 settings to a device before each draw.
- draws-with-changing-pictures | Draw a list of rectangles that use different pictures, with few calls and few bindings.
- four-sums-over-few-steps | Four sums side by side; each step adds four numbers times one factor.
- largest-value-of-all-threads | Find the largest value of all selected items, in groups of eight, in one place that all threads share.
- lowest-value-of-any-area | Build a pyramid with the lowest value of each area from a picture whose sizes are not powers of two.
- matrix-product-plus-a-list | Compute y = max(m * x + b, 0) for a matrix and two lists.
- passes-of-a-pyramid-on-a-device | Build a pyramid with the lowest value of each area on a graphics device, where each pass ends with a barrier.
- paths-through-stages-in-lane-groups | Lanes that run in groups of 32 take many paths of light through several kinds of work, and at each step each path needs another kind.
- programs-in-groups-of-lanes | Run many items, each with one of 64 programs, in an order that you can choose.
- random-picks-from-a-long-list | Read 16 random records of a long list for each pixel of a picture.
- tiles-of-a-picture-that-hardly-changes | Finished tiles of a picture lie in a small fast buffer; bring them into the picture in main memory, where most tiles are the same as in the last picture.
- triangles-that-leave-the-picture | Draw triangles that lie partly outside of the picture.
- uploads-of-changed-blocks | In each frame some blocks of a large buffer have changed and must reach the device.

Pages in other lists that use a technique of this lens: ancestors-that-match-a-pattern, calculation-on-both-sides-of-a-branch, colour-difference, curves-on-the-right-of-a-pixel, device-buffers-made-and-freed-over-frames, drawing-commands-shared-by-threads, effort-for-functions-that-get-hot, empty-and-single-layers-in-a-list, extremes-of-a-recording-for-each-pixel, frames-prepared-and-then-drawn, gains-between-two-speakers, items-that-cover-a-row, items-that-cross-each-row, lights-for-each-pixel, nearest-surface-for-each-pixel, numbers-handed-out-to-groups, one-of-two-signals-by-a-gate, pieces-needed-for-a-curve, references-handed-to-another-thread, running-sum-on-threads, slow-work-beside-a-loop, small-pictures-into-a-shared-one, steps-through-a-volume-with-empty-space, sum-of-terms-with-products-as-weights, texture-lookups-for-pixels-nobody-sees, tokens-with-a-rare-value, triangles-smaller-than-a-pixel, triangles-with-a-depth-test, vertices-named-by-a-scattered-index-list, volume-filled-by-many-small-jobs, weight-as-a-product-with-many-ones, weight-that-is-only-0-or-1
