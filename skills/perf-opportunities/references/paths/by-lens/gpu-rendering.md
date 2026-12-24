# Problems: gpu-rendering (10)

Format: `page | problem`. The page is ../<page>.md.

- buffer-rewritten-while-a-device-reads-it | A program writes a buffer anew while the device may still have to read the old content.
- data-that-travels-with-commands | Send pieces of data of many sizes to a device together with commands.
- draw-calls-for-a-list | Send a list of items to draw with few calls.
- drawing-that-switches-between-pictures | Run a list of draws and clears that go to several pictures, some of which are read later, in as few render passes as possible.
- draws-broken-by-a-mode | Draw rectangles in a fixed order, some with a picture and some without, in as few draw calls as possible.
- draws-that-change-a-few-settings | Send the changed ones of 32 settings to a device before each draw.
- draws-with-changing-pictures | Draw a list of rectangles that use different pictures, with few calls and few bindings.
- four-sums-over-few-steps | Four sums side by side; each step adds four numbers times one factor.
- matrix-product-plus-a-list | Compute y = max(m * x + b, 0) for a matrix and two lists.
- uploads-of-changed-blocks | In each frame some blocks of a large buffer have changed and must reach the device.

Pages in other lists that use a technique of this lens: ancestors-that-match-a-pattern, calculation-on-both-sides-of-a-branch, colour-difference, curves-on-the-right-of-a-pixel, device-buffers-made-and-freed-over-frames, drawing-commands-shared-by-threads, effort-for-functions-that-get-hot, empty-and-single-layers-in-a-list, extremes-of-a-recording-for-each-pixel, frames-prepared-and-then-drawn, gains-between-two-speakers, lights-for-each-pixel, nearest-surface-for-each-pixel, running-sum-on-threads, slow-work-beside-a-loop, steps-through-a-volume-with-empty-space
