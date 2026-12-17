#!/usr/bin/env python3
"""Writes the Kage shaders under assets/ that draw Linear's HUD.

Every shader measures in points, 34 to the height of a cell, so it draws
at the same size as the cell does on any display. Run it from anywhere
after changing a measurement or a colour here; it rewrites the files it
owns and leaves the rest of assets/ alone.

One file draws every state of what it draws: Rune tells it the state
through the Focused, Selected, Hovered and Pressed uniforms, each 1 in its
state and 0 otherwise, and the shader mixes its colours by them.
"""

import os

import quickmenu_icons

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
HEADER = "//kage:unit pixels\n\n"


def vec4(hexcolor, alpha=1.0):
    h = hexcolor.lstrip("#")
    r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return f"vec4({r * alpha:.4f}, {g * alpha:.4f}, {b * alpha:.4f}, {alpha:.4f})"


def write(rel, src):
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(src)


def by(uniform, off, on):
    """Returns the colour off, or on where uniform is 1."""
    return f"mix({off}, {on}, {uniform})"


# Points to pixels, with line insets and widths snapped to whole pixels so
# that lines stay sharp and every slot of a frame puts them in the same
# place.
UNITS = """
// pt is a point in pixels: a cell is 34 points tall.
func pt() float {
	return CellSize.y / 34
}

// snap returns v points in whole pixels, at least least.
func snap(v, least float) float {
	return max(least, floor(v*pt()+0.5))
}
"""

# The distance into the outline of a rounded corner, for templates that
# declare Power.
ARC = """
// arc returns how far a point is inside the outer edge of a corner with
// radii r, where away is how far it is in from each side the corner
// joins. The edge is a superellipse of power Power: 2 is an ellipse, and
// less pulls the middle of the arc in toward the corner's centre.
func arc(away, r vec2) float {
	q := max((r-away)/r, vec2(1e-6))
	k := pow(pow(q.x, Power)+pow(q.y, Power), 1/Power)
	g := vec2(pow(q.x, Power-1)/r.x, pow(q.y, Power-1)/r.y) * pow(k, 1-Power)
	return (1 - k) / max(length(g), 1e-9)
}
"""

# ---------------------------------------------------------------------------
# Frames: one file draws every slot of a frame, from the sides of the
# window the slot faces. Inside the line it paints the colour Rune fills
# the window with; outside it, nothing.

FRAME = HEADER + """// {doc}
package main

var Resolution vec2
var CellSize vec2
var OutsideSides int
var InsideColor vec4
{uniforms}
// In points, from the window's edges to the outer edge of the line.
const InsetX = {inset_x}
const InsetY = {inset_y}

// The outer radii of the corners, in points, and the power of their arcs.
const RadiusX = {radius_x}
const RadiusY = {radius_y}
const Power = {power}

const LineWidth = 1.0
{units}{arc}
// lineColor is the colour of the line where it is pointing dir away from
// the centre of the corner: (0, 1) on a top or bottom edge, (1, 0) on a
// side.
func lineColor(dir vec2, bottom bool) vec4 {{
	side := {side}
	edge := {top}
	if bottom {{
		edge = {bottom}
	}}
	return mix(side, edge, dir.y)
}}

func Fragment(dstPos vec4, srcPos vec2, color vec4) vec4 {{
	if OutsideSides == 0 {{
		return vec4(0)
	}}
	p := dstPos.xy
	ix, iy := snap(InsetX, 0), snap(InsetY, 0)
	// How far p is in from the outline, along each side it faces.
	away := vec2(1e6)
	if OutsideSides%2 == 1 {{
		away.y = p.y - iy
	}}
	if OutsideSides/2%2 == 1 {{
		away.x = Resolution.x - ix - p.x
	}}
	bottom := OutsideSides/4%2 == 1
	if bottom {{
		away.y = Resolution.y - iy - p.y
	}}
	if OutsideSides/8%2 == 1 {{
		away.x = p.x - ix
	}}
	r := vec2(RadiusX, RadiusY) * pt()
	d := min(away.x, away.y)
	dir := vec2(0, 1)
	if away.x < away.y {{
		dir = vec2(1, 0)
	}}
	if away.x < r.x && away.y < r.y {{
		d = arc(away, r)
		dir = normalize(max((r-away)/r, vec2(0)) + 1e-6)
	}}
	shape := clamp(d+0.5, 0, 1)
	inside := clamp(d-snap(LineWidth, 1)+0.5, 0, 1)
	return InsideColor*inside + lineColor(dir, bottom)*(shape-inside)
}}
"""


def frame(rel, doc, inset_x, inset_y, radius_x, radius_y, side, top=None, bottom=None,
          power=2.0, focused=None):
    """Writes a frame whose line is side, or focused in the window in focus."""
    side_color = vec4(side)
    uniforms = ""
    if focused:
        side_color = by("Focused", side_color, vec4(focused))
        uniforms = "var Focused float\n"
    write(rel, FRAME.format(
        doc=doc, uniforms=uniforms, inset_x=inset_x, inset_y=inset_y, radius_x=radius_x,
        radius_y=radius_y, power=power, units=UNITS, arc=ARC, side=side_color,
        top=vec4(top) if top else "side", bottom=vec4(bottom) if bottom else "side"))


TILE_LINE = {"normal": "#35363c", "focused": "#414247"}
frame("frame/pane.kage", "The frame of a tiled window.", 8.5, 8.5, 23.5, 23.5,
      TILE_LINE["normal"], focused=TILE_LINE["focused"])
frame("float-rounded/pane.kage", "The frame of a floating window.", 0.75, 1.1, 23.5, 23.5,
      TILE_LINE["normal"], focused=TILE_LINE["focused"])
frame("frame/prompt.kage", "The frame of the command prompt.", 0.75, 1.1, 23.5, 23.5,
      TILE_LINE["focused"])
# A notification's corners are pointier than an ellipse.
NOTIFICATION_CORNER = dict(radius_x=12.83, radius_y=18.5, power=1.72)
frame("float/focused.kage", "The frame of a notification.", 0.75, 1.1,
      side=TILE_LINE["focused"], **NOTIFICATION_CORNER)
frame("frame/compose-circle.kage", "The frame of Rune Agent's composer, lit from above.",
      0.0, 12.0, 14.0, 14.0, "#313234", top="#3b3c3f", bottom="#28282b")

# ---------------------------------------------------------------------------
# Plates: a button, tab or inbox entry, drawn whole over its label and its
# outset, Sides cells on either side of the label. A plate runs from Top to
# Bottom, in points, and ends where points or cells place it. Radius is its
# corners' radius in points; 0 rounds its ends fully. Where Visible is 0 it
# draws nothing.

WHOLE = HEADER + """// {doc}
package main

var Resolution vec2
var CellSize vec2
{uniforms}
const Sides = {sides}
const Top = {top}
const Bottom = {bottom}
{edges}
const Radius = {radius}
const LineWidth = 1.0
{units}
func Fragment(dstPos vec4, srcPos vec2, color vec4) vec4 {{
	p := dstPos.xy
	top, bottom := snap(Top, 0), snap(Bottom, 0)
	hh := (Resolution.y - top - bottom) / 2
	r := hh
	if Radius > 0 {{
		r = min(Radius*pt(), hh)
	}}
	{ends}
	q := vec2(max(left+r-p.x, p.x-(right-r)), abs(p.y-top-hh)-(hh-r))
	d := length(max(q, vec2(0))) + min(max(q.x, q.y), 0) - r
	shape := clamp(0.5-d, 0, 1)
	fill := {fill}
	{paint}
}}
"""
WHOLE_OUTLINED = """outline := {outline}
	inner := clamp(0.5-d-snap(LineWidth, 1), 0, 1)
	return (fill*inner + outline*(shape-inner)) * {visible}"""
WHOLE_FILLED = "return fill * shape * {visible}"


def points(left_edge, right_edge):
    """Ends a plate LeftEdge points left of the right side of the label's
    first cell and RightEdge points right of the left side of its last."""
    return (f"const LeftEdge = {left_edge}\nconst RightEdge = {right_edge}",
            """slice := (Sides + 1) * CellSize.x
	left := slice - snap(LeftEdge, 0)
	right := Resolution.x - slice + snap(RightEdge, 0)""")


def cells(left_reach, right_reach):
    """Ends a plate LeftReach cells before its label and RightReach cells
    past it. Tabs sit a separator's cells apart, so in cells the gap left
    between two plates is the same share of a cell whatever the font's
    width; in points a narrow font closes it."""
    return (f"""// LeftReach and RightReach are how far the plate reaches past its label, in
// cells.
const LeftReach = {left_reach}
const RightReach = {right_reach}""",
            """label := Sides * CellSize.x
	left := label - floor(LeftReach*CellSize.x+0.5)
	right := Resolution.x - label + floor(RightReach*CellSize.x+0.5)""")


def whole(rel, doc, uniforms, sides, top, bottom, ends, fill, outline=None, radius=0.0,
          visible="1"):
    paint = (WHOLE_OUTLINED if outline else WHOLE_FILLED).format(outline=outline, visible=visible)
    decls = "".join(f"var {u} float\n" for u in uniforms)
    edges, code = ends
    write(rel, WHOLE.format(doc=doc, uniforms=decls, sides=sides, top=top, bottom=bottom,
                            edges=edges, ends=code, radius=radius, units=UNITS, fill=fill,
                            paint=paint))


PLATE = HEADER + """// {doc}
package main

var Resolution vec2
var CellSize vec2

const Top = {top}
const Bottom = {bottom}
const Edge = {edge}
const Radius = {radius}
const LineWidth = 1.0
{units}
func Fragment(dstPos vec4, srcPos vec2, color vec4) vec4 {{
	p := dstPos.xy
	top, bottom := snap(Top, 0), snap(Bottom, 0)
	hh := (Resolution.y - top - bottom) / 2
	r := hh
	if Radius > 0 {{
		r = min(Radius*pt(), hh)
	}}
	edge := snap(Edge, 0)
	{qx}
	q := vec2(qx, abs(p.y-top-hh)-(hh-r))
	d := length(max(q, vec2(0))) + min(max(q.x, q.y), 0) - r
	shape := clamp(0.5-d, 0, 1)
	{paint}
}}
"""

PLATE_QX = {
    "left": "qx := Resolution.x - edge + r - p.x",
    "middle": "qx := -1e6\n\t_ = edge",
    "right": "qx := p.x - edge + r",
}
OUTLINED = """inner := clamp(0.5-d-snap(LineWidth, 1), 0, 1)
	return {fill}*inner + {outline}*(shape-inner)"""
FILLED = "return {fill} * shape"


def plate(rel, doc, side, top, bottom, edge, fill, outline=None, radius=0.0):
    paint = (OUTLINED if outline else FILLED).format(
        fill=vec4(fill), outline=vec4(outline) if outline else "")
    write(rel, PLATE.format(doc=doc, top=top, bottom=bottom, edge=edge, radius=radius,
                            units=UNITS, qx=PLATE_QX[side], paint=paint))


# A dialog button: idle, selected, under the pointer, and pressed.
BUTTON = {
    "idle": ("#292a2e", "#434449"),
    "selected": ("#535ebc", "#7783dc"),
    "hover": ("#5964c2", "#7d89e2"),
    "pressed": ("#404991", "#5d68b7"),
}


def button_color(i):
    c = {state: vec4(colors[i]) for state, colors in BUTTON.items()}
    return by("Pressed", by("Hovered", by("Selected", c["idle"], c["selected"]), c["hover"]),
              c["pressed"])


whole("button.kage", "A dialog button.", ["Selected", "Hovered", "Pressed"], 1, 28, 28,
      points(23.5, 23.5), button_color(0), button_color(1))

# A tab: no plate unless it is the focused tab, Selected, or under the
# pointer. The focused tab of the window in focus is also Focused.
TAB = {
    "focus-window": ("#2c2d32", "#434449"),
    "focus": ("#1c1d20", "#2b2c30"),
    "hover": ("#232428", "#37383d"),
    "pressed": ("#191a1d", "#35363b"),
}


def tab_color(i):
    c = {state: vec4(colors[i]) for state, colors in TAB.items()}
    return by("Pressed", by("Hovered", by("Focused", c["focus"], c["focus-window"]), c["hover"]),
              c["pressed"])


TAB_UNIFORMS = ["Focused", "Selected", "Hovered", "Pressed"]
# A cell of the three-cell separator stays clear between two plates; the
# animations in config.yaml repeat these reaches.
whole("tab.kage", "A workspace tab.", TAB_UNIFORMS, 2, 4.5, 5.5, cells(1, 1),
      tab_color(0), tab_color(1), visible="max(Selected, Hovered)")
whole("file-tab.kage", "A file tab.", TAB_UNIFORMS, 2, 11, 6, cells(0.85, 1.15),
      tab_color(0), tab_color(1), visible="max(Selected, Hovered)")

# An entry of the program status inbox: no plate unless it is selected or
# under the pointer, lighter in the window in focus.
INBOX = {
    "normal/hover": "#131416",
    "normal/selected": "#1b1c1e",
    "focused/hover": "#191a1c",
    "focused/selected": "#202123",
}
inbox_fill = by("Selected",
                by("Focused", vec4(INBOX["normal/hover"]), vec4(INBOX["focused/hover"])),
                by("Focused", vec4(INBOX["normal/selected"]), vec4(INBOX["focused/selected"])))
whole("inbox/entry.kage", "An entry of the program status inbox.", ["Focused", "Selected", "Hovered"],
      2, 25.5, 25.5, points(13, 27), inbox_fill, radius=11, visible="max(Selected, Hovered)")

# ---------------------------------------------------------------------------
# Panels: a slice of a surface that draws the frame's line along the sides
# of the window it faces, Sides, and fills inside it. The window bar and a
# notification's progress row take them in place of the frame's slots.

PANEL = HEADER + """// {doc}
package main

var Resolution vec2
var CellSize vec2
{uniforms}
// The sides of the window the slice faces: 1 top, 2 right, 4 bottom, 8 left.
const Sides = {sides}

// In points, from the window's edges to the outer edge of the line.
const InsetX = {inset_x}
const InsetY = {inset_y}

// The outer radii of the corners, in points, and the power of their arcs.
const RadiusX = {radius_x}
const RadiusY = {radius_y}
const Power = {power}

const LineWidth = 1.0
{units}{arc}
// band returns how much of the pixel at y the rows from top to bottom
// cover.
func band(y, top, bottom float) float {{
	return clamp(y-top+0.5, 0, 1) - clamp(y-bottom+0.5, 0, 1)
}}

func Fragment(dstPos vec4, srcPos vec2, color vec4) vec4 {{
	p := dstPos.xy
	ix, iy := snap(InsetX, 0), snap(InsetY, 0)
	lw := snap(LineWidth, 1)
	away := vec2(1e6)
	if Sides%2 == 1 {{
		away.y = p.y - iy
	}}
	if Sides/2%2 == 1 {{
		away.x = Resolution.x - ix - p.x
	}}
	if Sides/4%2 == 1 {{
		away.y = Resolution.y - iy - p.y
	}}
	if Sides/8%2 == 1 {{
		away.x = p.x - ix
	}}
	r := vec2(RadiusX, RadiusY) * pt()
	d := min(away.x, away.y)
	if away.x < r.x && away.y < r.y {{
		d = arc(away, r)
	}}
	shape := clamp(d+0.5, 0, 1)
	inside := clamp(d-lw+0.5, 0, 1)
	fill := {fill}
{extras}	return fill*inside + {line}*(shape-inside)
}}
"""

# The divider under a window bar's title, 0.3 points above its bottom.
BAR_DIVIDER = """	bottom := Resolution.y - snap(0.3, 0)
	fill = mix(fill, {color}, band(p.y, bottom-lw, bottom))
"""
# The hole around the close button, which stays within the bar's second
# cell.
BAR_HOLE = """	hole := vec2(1.5*CellSize.x-0.5*pt(), 0.5*CellSize.y-0.5*pt())
	fill *= max(clamp(length(p-hole)-6.75*pt()+0.5, 0, 1), clamp(CellSize.x-p.x+0.5, 0, 1))
"""
# The progress of a notification, a line right above its frame's bottom line.
TOAST_PROGRESS = """	bottom := Resolution.y - iy - lw
	fill = mix(fill, {color}, band(p.y, bottom-lw, bottom))
"""
# The rule of the command prompt's separator, 26 points down its row.
SEPARATOR_RULE = """	rule := snap(26, 0)
	fill = mix(fill, {color}, band(p.y, rule, rule+lw))
"""


def panel(rel, doc, sides, inset_x, inset_y, radius_x, radius_y, line, fill=None, extras="",
          power=2.0, focused=None):
    """Writes a panel; focused is the line and fill of the window in focus."""
    uniforms = "" if fill else "var InsideColor vec4\n"
    line_color = vec4(line)
    fill_color = vec4(fill) if fill else "InsideColor"
    if focused:
        uniforms += "var Focused float\n"
        line_color = by("Focused", line_color, vec4(focused[0]))
        fill_color = by("Focused", fill_color, vec4(focused[1]))
    write(rel, PANEL.format(
        doc=doc, uniforms=uniforms, sides=sides, inset_x=inset_x, inset_y=inset_y,
        radius_x=radius_x, radius_y=radius_y, power=power, units=UNITS, arc=ARC, line=line_color,
        fill=fill_color, extras=extras))


HEADER_FILL = {"normal": ("#18191b", "#35363c"), "focused": ("#202124", "#414247")}
divider = BAR_DIVIDER.format(color=vec4("#323337"))
normal_fill, normal_line = HEADER_FILL["normal"]
focused_fill, focused_line = HEADER_FILL["focused"]
for side, sides, extras in [("left", 9, divider + BAR_HOLE), ("horizontal", 1, divider),
                            ("right", 3, divider)]:
    panel(f"header-rounded/{side}.kage", f"The bar of a floating window, its {side} slice.",
          sides, 0.75, 1.1, 23.5, 23.5, normal_line, normal_fill, extras,
          focused=(focused_line, focused_fill))

TOAST = "#232326"
NOTIFICATION_LINE = TILE_LINE["focused"]
progress = TOAST_PROGRESS.format(color=vec4("#929bef"))
for name, sides, extras, doc in [
        ("start", 12, "", "its bottom left corner"),
        ("end", 6, "", "its bottom right corner"),
        ("remain", 4, "", "under the part still to go"),
        ("current", 4, progress, "under the part done"),
        ("current-tip", 4, progress, "under the end of the part done")]:
    panel(f"toast/{name}.kage", f"The progress row of a notification, {doc}.",
          sides, 0.75, 1.1, line=NOTIFICATION_LINE, fill=TOAST, extras=extras,
          **NOTIFICATION_CORNER)

rule = SEPARATOR_RULE.format(color=vec4(NOTIFICATION_LINE))
panel("separator/left.kage", "The command prompt's separator, where it meets the left side.",
      8, 0.75, 1.1, 23.5, 23.5, NOTIFICATION_LINE, extras=rule)
panel("separator/right.kage", "The command prompt's separator, where it meets the right side.",
      2, 0.75, 1.1, 23.5, 23.5, NOTIFICATION_LINE, extras=rule)

SEPARATOR = HEADER + """// The command prompt's separator between its sides.
package main

var CellSize vec2
{units}
func Fragment(dstPos vec4, srcPos vec2, color vec4) vec4 {{
	rule := snap(26, 0)
	y := dstPos.y
	on := clamp(y-rule+0.5, 0, 1) - clamp(y-rule-snap(1, 1)+0.5, 0, 1)
	return mix({fill}, {line}, on)
}}
"""
write("separator/horizontal.kage",
      SEPARATOR.format(units=UNITS, fill=vec4("#1c1c1f"), line=vec4(NOTIFICATION_LINE)))

# ---------------------------------------------------------------------------
# The scroll bar: in place of the frame's right side and the cell left of
# it, the rail between the content and the line, the line, and the thumb.

SCROLL = HEADER + """// {doc}
package main

var Resolution vec2
var CellSize vec2
var Focused float
var Hovered float

// The thumb's left and right edges, in points from the window's right
// edge; it widens to the left under the pointer.
const ThumbLeft = 16.0
const HoverThumbLeft = 17.0
const ThumbRight = 12.0
// How far the thumb's ends are from the ends of the bar, in points.
const ThumbEnd = 4.0
{units}
func Fragment(dstPos vec4, srcPos vec2, color vec4) vec4 {{
	p := dstPos.xy
	w := Resolution.x
	line := w - snap(8.5, 0)
	lw := snap(1, 1)
	c := vec4(0)
	// The rail, from the frame's cell to its line.
	c = mix(c, {rail}, clamp(p.x-(w-CellSize.x)+0.5, 0, 1)*clamp(line-lw-p.x+0.5, 0, 1))
	c = mix(c, {line}, clamp(p.x-(line-lw)+0.5, 0, 1)*clamp(line-p.x+0.5, 0, 1))
	left, right := w-snap(mix(ThumbLeft, HoverThumbLeft, Hovered), 0), w-snap(ThumbRight, 0)
	r := (right - left) / 2
	cx := left + r
	{thumb_y}
	q := vec2(abs(p.x-cx), max(top+r-p.y, p.y-(bottom-r)))
	d := length(max(q, vec2(0, 0))) + min(max(q.x-r, q.y), 0) - r
	if q.y <= 0 {{
		d = q.x - r
	}}
	return mix(c, {thumb}, clamp(0.5-d, 0, 1))
}}
"""
SCROLL_Y = {
    "top": "top, bottom := snap(ThumbEnd, 0), 1e6",
    "middle": "top, bottom := -1e6, 1e6",
    "bottom": "top, bottom := -1e6, Resolution.y-snap(ThumbEnd, 0)",
}
SCROLL_COLORS = {
    "normal": ("#0d0d0e", "#35363c", "#51545c", "#71757e"),
    "focused": ("#121213", "#414247", "#61656e", "#848995"),
}


def scroll_color(i):
    return by("Focused", vec4(SCROLL_COLORS["normal"][i]), vec4(SCROLL_COLORS["focused"][i]))


for part in ("top", "middle", "bottom"):
    write(f"scroll/{part}.kage", SCROLL.format(
        doc=f"The scroll bar, the {part} of its thumb.", units=UNITS, thumb_y=SCROLL_Y[part],
        rail=scroll_color(0), line=scroll_color(1),
        thumb=by("Hovered", scroll_color(2), scroll_color(3))))

# ---------------------------------------------------------------------------
# The editor's status bar: a capsule as wide as the bar, from the lines
# along its top and bottom and its two ends, over the window's colour.

STATUS_LINES = HEADER + """// The lines along the top and bottom of the editor's status bar.
package main

var Resolution vec2
var CellSize vec2
{units}
func Fragment(dstPos vec4, srcPos vec2, color vec4) vec4 {{
	y := dstPos.y
	lw := snap(1, 1)
	on := clamp(lw-y+0.5, 0, 1) + clamp(y-(Resolution.y-lw)+0.5, 0, 1)
	return {line} * on
}}
"""
write("status/editor/lines.kage", STATUS_LINES.format(units=UNITS, line=vec4("#303136")))

STATUS_CAP = PLATE.replace("{paint}", """inner := clamp(0.5-d-snap(LineWidth, 1), 0, 1)
	return {outside}*(1-shape) + {outline}*(shape-inner) + {fill}*inner""").replace(
    "var CellSize vec2\n", "var CellSize vec2\nvar Focused float\n")
for side in ("left", "right"):
    write(f"status/editor/{side}.kage", STATUS_CAP.format(
        doc=f"The {side} end of the editor's status bar, over the window's colour.",
        top=0, bottom=0, edge=20, radius=0.0, units=UNITS, qx=PLATE_QX[side],
        outside=by("Focused", vec4("#0d0d0e"), vec4("#121213")), outline=vec4("#303136"),
        fill=vec4("#212226")))

# ---------------------------------------------------------------------------
# The program status inbox: its divider and the progress bars of entries.

DIVIDER = HEADER + """// The line between the program status inbox and its preview.
package main

var CellSize vec2
{units}
func Fragment(dstPos vec4, srcPos vec2, color vec4) vec4 {{
	x := dstPos.x
	left := snap(1, 0)
	on := clamp(x-left+0.5, 0, 1) - clamp(x-left-snap(1, 1)+0.5, 0, 1)
	return {line} * on
}}
"""
write("inbox/divider.kage", DIVIDER.format(units=UNITS, line=vec4("#303136")))

PROGRESS_DONE, PROGRESS_LEFT = "#777fc5", "#41434b"
for name, side, edge, fill, doc in [
        ("left", "left", 12, PROGRESS_DONE, "its rounded start"),
        ("filled", "middle", 0, PROGRESS_DONE, "a cell of the part done"),
        ("empty", "middle", 0, PROGRESS_LEFT, "a cell of the part still to go"),
        ("right", "right", 12, PROGRESS_LEFT, "its rounded end")]:
    plate(f"inbox/progress/{name}.kage", f"The progress bar of an inbox entry, {doc}.",
          side, 14.5, 14.5, edge, fill)

# ---------------------------------------------------------------------------
# The quick menu: a round plate with an icon of strokes on it, drawn in a
# 256-pixel square scaled to the button. The shapes are in
# quickmenu_icons.py.

ICON = HEADER + """// The quick menu's {title} button.
package main

var Resolution vec2
var Hovered float
var Pressed float

// The icon is laid out in a 256-pixel square, with strokes 8 pixels wide,
// and shrinks by PressedScale and drops by PressedDrop while pressed.
const Half = 4.0
const PressedScale = {scale}
const PressedDrop = {drop}

func seg(p, a, b vec2) float {{
	pa, ba := p-a, b-a
	return length(pa - ba*clamp(dot(pa, ba)/dot(ba, ba), 0, 1))
}}

// quad and cubic follow a Bézier curve through 12 straight steps.
func quad(p, a, b, c vec2) float {{
	d := 1e6
	prev := a
	for i := 0; i < 12; i++ {{
		t := float(i+1) / 12
		q := mix(mix(a, b, t), mix(b, c, t), t)
		d = min(d, seg(p, prev, q))
		prev = q
	}}
	return d
}}

func cubic(p, a, b, c, e vec2) float {{
	d := 1e6
	prev := a
	for i := 0; i < 12; i++ {{
		t := float(i+1) / 12
		ab, bc, ce := mix(a, b, t), mix(b, c, t), mix(c, e, t)
		q := mix(mix(ab, bc, t), mix(bc, ce, t), t)
		d = min(d, seg(p, prev, q))
		prev = q
	}}
	return d
}}

// box is the signed distance to a rounded rectangle centred on the origin.
func box(p, h vec2, r float) float {{
	q := abs(p) - h + r
	return length(max(q, vec2(0))) + min(max(q.x, q.y), 0) - r
}}

// icon is the signed distance from p to the edge of the icon's ink.
func icon(p vec2) float {{
	d := 1e6
{shapes}
	return d
}}

func Fragment(dstPos vec4, srcPos vec2, color vec4) vec4 {{
	s := min(Resolution.x, Resolution.y) / 256
	p := (dstPos.xy-Resolution/2)/s + 128
	r := length(p - 128)
	c := mix({fill}, {ring}, clamp((r-116)*s+0.5, 0, 1))
	scale := mix(1, PressedScale, Pressed)
	q := (p-vec2(128, 128+PressedDrop*Pressed))/scale + 128
	c = mix(c, {ink}, clamp(0.5-icon(q)*s*scale, 0, 1))
	return c * clamp((122-r)*s+0.5, 0, 1)
}}
"""


def num(v):
    return f"{v:.2f}".rstrip("0").rstrip(".")


def v2(x, y):
    return f"vec2({num(x)}, {num(y)})"


def icon_shapes(shapes):
    out = []
    for shape in shapes:
        for kind, n in quickmenu_icons.mirrored(shape):
            if kind == "line":
                pts = quickmenu_icons.flatten(kind, n)
                out += [f"seg(p, {v2(*a)}, {v2(*b)})-Half" for a, b in zip(pts, pts[1:])]
            elif kind in ("quad", "cubic"):
                pts = ", ".join(v2(n[i], n[i + 1]) for i in range(0, len(n), 2))
                out.append(f"{kind}(p, {pts})-Half")
            elif kind == "ring":
                half = num(n[3]) if len(n) > 3 else "Half"
                out.append(f"abs(length(p-{v2(n[0], n[1])})-{num(n[2])})-{half}")
            elif kind == "rrect":
                out.append(f"abs(box(p-{v2(n[0], n[1])}, {v2(n[2], n[3])}, {num(n[4])}))-Half")
            elif kind == "box":
                out.append(f"box(p-{v2(n[0], n[1])}, {v2(n[2], n[3])}, {num(n[4])})")
    return "\n".join(f"\td = min(d, {s})" for s in out)




def icon_color(colors):
    """colors maps idle, hover and pressed to a colour."""
    return by("Pressed", by("Hovered", vec4(colors["idle"]), vec4(colors["hover"])),
              vec4(colors["pressed"]))


STATES = ("idle", "hover", "pressed")
for name, (family, shapes) in quickmenu_icons.ICONS.items():
    write(f"quickmenu/{name}.kage", ICON.format(
        title=name.replace("-", " "), shapes=icon_shapes(shapes),
        scale=float(quickmenu_icons.PRESSED_SCALE), drop=float(quickmenu_icons.PRESSED_DROP),
        ring=icon_color({s: quickmenu_icons.PLATE[s][0] for s in STATES}),
        fill=icon_color({s: quickmenu_icons.PLATE[s][1] for s in STATES}),
        ink=icon_color({s: quickmenu_icons.INK[family][s] for s in STATES})))
