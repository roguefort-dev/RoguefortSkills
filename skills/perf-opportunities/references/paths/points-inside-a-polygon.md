# Points inside a polygon

Problem: Count which of many points lie inside a polygon.

Search words: bounding box, point in polygon, geofence

## Versions

- **A**: each point is tested against every edge
- **B** `embree-007`: a point outside the box around the shape is dropped first; the others are tested against every edge
- **C** `lucene-077`: the box is cut into 64 x 64 cells marked inside, outside or border; only a point in a border cell is tested, against every edge
- **D** `lucene-077`: the same with 16 x 16 cells
- **E** `embree-007`: the box first; the height of the shape is cut into up to 1,024 strips, each with a list of its edges, and a point is tested against the edges of its strip
- **F** `lucene-077` + `embree-007`: the box and 64 x 64 cells; a point in a border cell is tested only against the edges that reach its row of cells

## Go straight to

- size: a polygon of about 8 edges and a thousand points: **E** (`embree-007`). Gain over A 1.78-1.85x, B 1.14-1.19x, C 1.92-1.94x, D 1.16x, F 2.3-2.5x.
- size: 100 edges or more, but only about 100 points: **B** (`embree-007`). Gain over A 1.75-1.87x, C 3.1-12x, D 1.14-3.5x, E 1.01-7.1x, F 2.9-16x.
- size: 100 edges or more and 10,000 points or more; hits: points spread evenly over an area a little larger than the shape: **F** (`lucene-077` + `embree-007`). Gain over A 2.2-36x, B 1.43-21x, C 0.97-6.5x, D 1.18-9.5x, E 0.89-1.60x. Slower than E in "5000 edges, 10000 points, ns per point" (compiled for plain x86-64).
- size: 100 edges or more and 10,000 points; hits: all points lie close to the border: **E** (`embree-007`). Gain over A 1.16-17x, B 1.13-17x, C 1.28-17x, D 1.21-17x, F 1.08-1.55x.
- size: 100 edges and 10,000 points; hits: nearly all points lie far outside: **B** (`embree-007`). Gain over A 6.8-30x, C 1.76-1.97x, D 1.19-1.54x, E 0.95-1.35x, F 1.88-2.1x.
- Anything else: **E** (`embree-007`), the best over all measured cases without special needs. Gain over A 0.25-41x. Slower than A in "5000 edges, 100 points, ns per point" (compiled with AVX-512).

## Notes

- See the path `boxes-in-a-view-volume` if boxes are tested against planes.
- The time to make the lists or the cells is part of the time. If the same polygon comes again and again, keep them; that was not measured.
- The coordinates were whole numbers and the products had 64 bits; keep the coordinates below a thousand million, or the products overflow.
- An edge stands in every strip or row of cells that it crosses. If strangers send the shapes, many tall edges can fill all lists; limit their total length.
- With broken coordinates a cell must count as border whenever rounding leaves a doubt.
