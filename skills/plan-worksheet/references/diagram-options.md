# Figure primitives

Figures are drawn by `scripts/wslib/figures.py` from parameters. One ink, one neutral shade, no colour keys (the validator warns on `color`, `fill`, `stroke`…), so the styling can never tell a test-wise learner which item is the odd one out. Every figure has an id in `spec.figures` and is shown by listing that id in an item's `figure_ids`. All sizes are millimetres. Add `"caption": "..."` to any figure for a small label under it.

Facts the oracle can read from a figure are listed per type (use them in `check: {"type": "figure_fact", ...}`).

A figure is used when its features do an instructional job, so every figure also carries a `role` (`example`, `minimum_difference`, `sameness_variation`, `prompt`, `representation`, `fact_system`, `response_surface`) and a `perceives` sentence — what the learner would struggle to see or produce without it. The two figures in a contrast pair must differ in one feature family only; no presentational feature (size, orientation, whether it is lettered) may predict the answer across a section. This file is the *how to draw*; `using-pictures.md` is the *when and why*.

## number_line

```json
{"type": "number_line", "min": 0, "max": 10, "step": 1, "labels": "all", "minor": 0,
 "points": [{"value": 3, "label": "A"}, {"value": 7, "label": "?", "style": "open"}],
 "jumps": [{"from": 3, "to": 7, "label": "+4"}], "shade": [{"from": 1, "to": 2}],
 "arrows": true, "width_mm": 120, "label_format": "auto"}
```

`labels`: `"all"`, `"ends"`, `"none"`, `"every:2"`, or a list of values to label. Values may be fractions (`"1/4"`) or negatives. `points[].style`: `dot`, `open`, `cross`, `arrow`; `position: "below"` puts the label under the line. `jumps` draw arcs with arrowheads. `label_format`: `auto`, `fraction`, `mixed`, `decimal`. Do not draw the jump that *is* the answer.

## fraction_bar, fraction_circle

```json
{"type": "fraction_bar", "parts": 4, "shaded": [0, 2], "width_mm": 80, "bar_height_mm": 12}
{"type": "fraction_bar", "cuts": ["0.3"], "shaded": [0]}                  // unequal parts
{"type": "fraction_bar", "bars": [{"parts": 2, "shaded": 1, "label": "A"}, {"parts": 4, "shaded": 1, "label": "B"}]}
{"type": "fraction_circle", "parts": 4, "shaded": [3], "diameter_mm": 30}
{"type": "fraction_circle", "circles": [{"parts": 3, "shaded": [0, 2]}, {"parts": 2, "shaded": 1}]}
```

`shaded` is a count (shades from the first part) or a list of part indices (use this to avoid always-left shading). `cuts` are positions in (0,1) for unequal parts. Facts: `shaded_fraction` (area share), `shaded_count`, `parts`, `equal_parts`. Bars stacked with `bars` share one width so lengths compare fairly.

## grid

```json
{"type": "grid", "rows": 2, "cols": 4, "cell_mm": 10, "shaded": [[0, 1], [1, 3]], "style": "squares"}
{"type": "grid", "rows": 3, "cols": 5, "style": "dots"}                     // array
{"type": "grid", "rows": 10, "cols": 10, "numbers": true, "cell_mm": 7}     // hundred chart
{"type": "grid", "rows": 2, "cols": 2, "cells": [[0, 0, "7"], [1, 1, "?"]]}
```

Facts: `cells`, `shaded_count`, `shaded_fraction`.

## base_ten, ten_frame

```json
{"type": "base_ten", "hundreds": 2, "tens": 3, "ones": 7}   // fact: value
{"type": "ten_frame", "filled": 7, "frames": 1}             // fact: count
```

## clock

```json
{"type": "clock", "hour": 4, "minute": 35, "size_mm": 40, "numbers": true}
{"type": "clock", "hands": false}                            // learner draws the hands
```

Fact: `time` as `"4:35"`.

## path (geometry: segment, ray, line, bent, curve)

```json
{"type": "path", "kind": "segment", "a": [0.2, 0.4], "b": [0.8, 0.6], "labels": ["A", "B"], "dots": true, "width_mm": 60}
{"type": "path", "kind": "ray", ...}          // arrow beyond b
{"type": "path", "kind": "ray_reverse", ...}  // arrow beyond a
{"type": "path", "kind": "line", ...}         // arrows both ends
{"type": "path", "kind": "bent", "bend": 0.28, ...}
{"type": "path", "kind": "curve", ...}
{"type": "path", "kind": "segment", "internal": {"t": 0.55, "label": "M"}, ...}
{"type": "path", "kind": "polyline", "points": [[0.1, 0.2], [0.5, 0.9], [0.9, 0.3]], "closed": true, "labels": ["X", "Y", "Z"]}
```

Coordinates are in a unit box (0–1, y up). Labelled points get dots at both `a` and `b` even on rays (the arrow, not the dot, says it continues; this follows the NCERT convention used in the kit). Facts: `is_segment`, `endpoints` (2, 1, 0), `straight`. Vary orientation across a set, or the validator's `STIPULATION` warning fires.

## polygon, angle

```json
{"type": "polygon", "regular": {"sides": 5}, "labels": ["A", "B", "C", "D", "E"], "width_mm": 50}
{"type": "polygon", "points": [[0.1, 0.2], [0.9, 0.2], [0.9, 0.8], [0.1, 0.8]], "labels": ["P", "Q", "R", "S"],
 "side_labels": ["8 cm", "6 cm", "", ""], "right_angle_marks": [0, 1, 2, 3], "shaded": false}
{"type": "angle", "degrees": 60, "labels": ["B", "A", "C"], "arm_mm": 30, "rotation_deg": 0, "arc": true, "measure_label": "?"}
```

Angle labels are `[arm1, vertex, arm2]`. Fact: `degrees`. A 90° angle gets a square mark automatically.

## bar_chart, pictograph, tally

```json
{"type": "bar_chart", "categories": ["Mango", "Apple"], "values": [12, 7], "y_max": 16, "y_step": 4,
 "y_label": "Number of children", "x_label": "Fruit", "width_mm": 100, "height_mm": 60}
{"type": "bar_chart", "categories": ["Mon", "Tue"], "y_max": 10, "y_step": 2}    // blank axes to fill
{"type": "pictograph", "rows": [{"label": "Class 3", "count": 10}], "per": 5, "symbol": "star"}
{"type": "tally", "rows": [{"label": "Red", "count": 7}, {"label": "Blue", "count": 12}]}
```

Tally fact: `count`.

## table

```json
{"type": "table", "headers": ["Change", "From", "To"], "rows": [["Melting", "solid", null]], "col_widths_mm": [34, 30, 30], "row_height_mm": 10, "caption": "..."}
```

`null` cells render empty for writing. For a table the learner completes, use the `table_fill` item type instead (it carries the answer grid).

## shapes_row, money, ruler

```json
{"type": "shapes_row", "shapes": [{"kind": "star", "count": 7}], "size_mm": 12}                  // counting; fact: count
{"type": "shapes_row", "shapes": [{"kind": "circle", "label": "1"}, {"kind": "triangle", "label": "2"}]} // identify
{"type": "money", "items": [{"kind": "note", "value": 20}, {"kind": "coin", "value": 5}]}        // fact: value (₹)
{"type": "ruler", "length_cm": 10, "objects": [{"from_cm": 2, "to_cm": 7.5, "label": "pencil"}]}
```

Shape kinds: circle, square, rectangle, triangle, pentagon, hexagon, octagon, oval, rhombus, semicircle, star, heart. Add `"shaded": true` to a shape to fill it.

`shapes_row` also takes **`per_row`** (default 10) and **`gap_mm`** (default 5). Both matter: without `per_row` a collection of 16 objects draws as one row about 200 mm wide and runs off the page.

**Fractions of a collection** are drawn with this primitive, not with `grid`:

```json
{"type": "shapes_row", "shapes": [{"kind": "circle", "count": 12}], "per_row": 6, "size_mm": 8, "gap_mm": 4}
{"type": "shapes_row", "per_row": 4, "size_mm": 9,                                    // 8 counters, 2 shaded
 "shapes": [{"kind": "circle", "count": 2, "shaded": true}, {"kind": "circle", "count": 6}]}
```

The `count` fact totals every shape, so a `figure_fact` check reads the size of the collection; the fraction itself is checked with an `arithmetic` check. Note that `grid` with `style: "dots"` draws dots but ignores `shaded` — use `style: "squares"` when part of an array must be shaded.

## blank, image

```json
{"type": "blank", "width_mm": 80, "height_mm": 40, "style": "grid"}   // box | grid | dots | lines
{"type": "image", "src": "figures/leaf.png", "width_mm": 60, "alt": "a neem leaf"}
```

`image` embeds a file the user supplies (path relative to the spec). Use it for photographs and diagrams the primitives cannot draw; the validator only checks that the file exists.

## Choosing sizes

Default widths are tuned for a two-column A4 layout (55–80 mm). Use up to 130 mm for a number line in a one-column section. Grades 1–2: larger cells (10–12 mm), bigger circles (34 mm). Keep every figure in a contrast set the same size.
