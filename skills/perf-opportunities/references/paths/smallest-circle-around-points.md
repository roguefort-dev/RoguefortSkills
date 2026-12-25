# Smallest circle around points

Problem: Find the smallest circle that holds all points of a list.

Search words: enclosing circle, bounding circle, welzl, miniball

## Versions

- **A**: the points are taken in the given order; one that lies outside starts a search among all points before it, for a circle with this point on its edge
- **B** `opencv-001`: the same on a copy in random order
- **C**: the same in the given order, but a point that lay outside moves to the front of the list
- **D**: the farthest point from the present centre is looked up; if it lies outside, the circle is made anew from it and the at most three points that hold the present one, until no point lies outside
- **E** `ripgrep-002` + `opencv-001`: the corners of the convex hull are found first by sorting; then the same on these corners in random order

## Go straight to

- size: any: **D**. Gain over A 1.20-572x, B 1.34-6.2x, C 1.08-84x, E 2.9-31x.

## Notes

- A and C can take very long if the points follow an outline. If strangers send the points, do not use them.
- Give D a limit for its rounds and another version behind it, in case rounding keeps it from ending. The measured one goes over to A after 1,000 rounds.
- Compare with a small tolerance, else a point on the edge counts as outside again and again.
- Not exactly the same result: within rounding: the centre and the radius differ in the last digits.
