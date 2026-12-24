# Rendering

Profile every pass, including CPU preparation, uploads, submit and GPU completion separately on target hardware. Record frame distributions and headroom during startup, motion, transitions, idle and long sessions. Preserve native output and display cadence. Check overdraw, footprint, depth, fragment cost, draw calls, state changes and bandwidth. Compare batching, instancing, billboards, splats, shell textures, spatial hierarchies, particle sizing and alternate shaders under identical camera paths.

Bake invariant depth, spatial effects, lighting and occlusion. Tile static backgrounds only at zooms with exact alignment. Share traversals across outputs, skip invisible layers and compare analytic coverage with MSAA or temporal AA per backend. Reset temporal history on changes. For ray marching vary noise, accumulation and step count independently against high-sample references. Compare still error, silhouettes, brightness and moving flicker.

Trace spikes at entry, reversals and sustained travel. Stream nearby regions ahead of motion, prioritize by distance, adjust LOD and pool allocations. Fade late arrivals from zero. Check lifetime of buffers outside engine tracking after idle and reentry. Verify actual presented frames alongside isolated pass improvements.
