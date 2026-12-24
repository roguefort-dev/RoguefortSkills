# Problems: gpu-rendering (3)

Format: `page | problem`. The page is ../<page>.md.

- buffer-rewritten-while-a-device-reads-it | A program writes a buffer anew while the device may still have to read the old content.
- draws-broken-by-a-mode | Draw rectangles in a fixed order, some with a picture and some without, in as few draw calls as possible.
- uploads-of-changed-blocks | In each frame some blocks of a large buffer have changed and must reach the device.

Pages in other lists that use a technique of this lens: ancestors-that-match-a-pattern, calculation-on-both-sides-of-a-branch, lights-for-each-pixel, nearest-surface-for-each-pixel, running-sum-on-threads, slow-work-beside-a-loop, steps-through-a-volume-with-empty-space
