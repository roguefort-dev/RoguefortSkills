# Problems: gpu-rendering (21)

Format: `page | problem | search words`. The page is ../<page>.md.

- buffer-rewritten-while-a-device-reads-it | A program writes a buffer anew while the device may still have to read the old content. | orphan, fence, upload, dynamic buffer
- cells-and-repetitions-in-groups-of-lanes | Run a grid of cells and repetitions in groups of 32 lanes, where the program depends on the cell. | uber shader, wavefront, simt
- changed-entries-sent-to-a-device | Bring a dense array of entries on a device up to date when some entries changed. | upload, dirty, scatter, sparse update, gpu
- data-that-travels-with-commands | Send pieces of data of many sizes to a device together with commands. | upload, staging, doorbell
- draw-calls-for-a-list | Send a list of items to draw with few calls. | batching, instancing, draw call, index buffer, render state
- drawing-that-switches-between-pictures | Run a list of draws and clears that go to several pictures, some of which are read later, in as few render passes as possible. | render graph, load action, render target, tile memory
- draws-broken-by-a-mode | Draw rectangles in a fixed order, some with a picture and some without, in as few draw calls as possible. | texture, shader variant, quad
- draws-that-change-a-few-settings | Send the changed ones of 32 settings to a device before each draw. | dirty bit, render state, redundant state, shadow, uniform
- draws-with-changing-pictures | Draw a list of rectangles that use different pictures, with few calls and few bindings. | texture atlas, bindless, texture array
- entries-announced-to-a-device | Fill entries of the queue of a device and tell the device through a register that they are there. | doorbell, descriptor ring, mmio, tail pointer, nic
- four-sums-over-few-steps | Four sums side by side; each step adds four numbers times one factor. | accumulator, micro-kernel
- largest-value-of-all-threads | Find the largest value of all selected items, in groups of eight, in one place that all threads share. | reduction, contention, compute shader
- lowest-value-of-any-area | Build a pyramid with the lowest value of each area from a picture whose sizes are not powers of two. | hi-z, occlusion, mipmap, depth, downsample
- matrix-product-plus-a-list | Compute y = max(m * x + b, 0) for a matrix and two lists. | gemv, relu, neural network, matrix vector, fusion
- passes-of-a-pyramid-on-a-device | Build a pyramid with the lowest value of each area on a graphics device, where each pass ends with a barrier. | single pass downsampler, bilinear, mipmap, compute shader
- paths-through-stages-in-lane-groups | Lanes that run in groups of 32 take many paths of light through several kinds of work, and at each step each path needs another kind. | wavefront path tracing, compact, simt, material
- programs-in-groups-of-lanes | Run many items, each with one of 64 programs, in an order that you can choose. | sort by shader, wavefront, coherence, bucket, simt
- random-picks-from-a-long-list | Read 16 random records of a long list for each pixel of a picture. | noise, tile, ray, cache miss, coherence
- tiles-of-a-picture-that-hardly-changes | Finished tiles of a picture lie in a small fast buffer; bring them into the picture in main memory, where most tiles are the same as in the last picture. | emulation, dirty, blit, checksum
- triangles-that-leave-the-picture | Draw triangles that lie partly outside of the picture. | clipping, guard band, software rasterizer, scissor
- uploads-of-changed-blocks | In each frame some blocks of a large buffer have changed and must reach the device. | staging, dirty, compute shader, coalesce, gpu

Pages in other lists that use a technique of this lens: 32. The lines of ../../index/gpu-rendering.md name them.
