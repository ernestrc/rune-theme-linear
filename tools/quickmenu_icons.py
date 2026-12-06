"""The quick menu's icons, as strokes in a 256-pixel square.

Every icon is a list of shapes. A shape is a kind, its numbers and, for
icons that repeat a part, the axes it is mirrored across through the
centre of the square ("x" mirrors left to right, "y" top to bottom):

    line   x0 y0 x1 y1 ...      a polyline
    quad   x0 y0 cx cy x1 y1    a quadratic Bézier curve
    cubic  x0 y0 ax ay bx by x1 y1
    ring   cx cy r [w]          a circle
    rrect  cx cy hx hy r        the outline of a rounded rectangle
    box    cx cy hx hy r        a filled rounded rectangle

Strokes are W pixels wide with round ends and joins, unless a ring gives
its own half width w. Curves are drawn as the polylines flatten returns.
"""

W = 8

INK = {
    "grey": {"idle": "#a1a4ab", "hover": "#b2b4ba", "pressed": "#91949a"},
    "agent": {"idle": "#6470c5", "hover": "#808acf", "pressed": "#5a65b1"},
    "terminal": {"idle": "#d87843", "hover": "#df9065", "pressed": "#c26c3c"},
    "folder": {"idle": "#cbab1c", "hover": "#d4ba45", "pressed": "#b79a19"},
}

# The ring around the plate and the plate inside it.
PLATE = {
    "idle": ("#2e3033", "#1d1e20"),
    "hover": ("#424449", "#27282b"),
    "pressed": ("#35373b", "#18191b"),
}

# A pressed button shrinks its icon about the centre and drops it, in pixels.
PRESSED_SCALE = 0.93
PRESSED_DROP = 2.9

ICONS = {
    "command-prompt": ("grey", [
        ("rrect", [128, 128, 48.49, 33.88, 19.29]),
        ("line", [98.94, 113.47, 113.47, 128, 98.93, 142.52]),
        ("line", [132.85, 142.55, 152.24, 142.55]),
    ]),
    "open-project": ("folder", [
        ("quad", [80.13, 94.74, 81.77, 89.85, 87.49, 89.33]),
        ("line", [89.26, 89.23, 118.34, 89.24, 132.82, 103.71, 164.04, 103.72]),
        ("quad", [165.41, 103.71, 176.25, 103.33, 176.46, 112.79]),
        ("line", [176.49, 114.03, 176.47, 123.13]),
        ("line", [79.5, 97.14, 79.52, 152.2]),
        ("quad", [81.38, 158.98, 84.83, 162.35, 83.6, 161.29]),
        ("line", [84.26, 161.87, 161.98, 161.88, 176.49, 118.32, 94.04, 118.32, 79.49, 157.12]),
    ]),
    "file-explorer": ("grey", [
        ("line", [98.84, 84.36, 98.84, 158.02]),
        ("quad", [98.92, 157.09, 99.03, 166.53, 107.99, 166.75]),
        ("line", [110.1, 166.77, 133.11, 166.76]),
        ("line", [98.8, 118.32, 133.06, 118.33]),
        ("rrect", [149.8, 113.46, 16.98, 14.63, 7.55]),
        ("rrect", [149.8, 161.95, 16.97, 14.54, 7.37]),
    ]),
    "new-terminal": ("terminal", [
        ("line", [84.36, 98.9, 118.31, 128, 84.34, 157.11]),
        ("line", [137.71, 152.28, 171.64, 152.28]),
    ]),
    "split-left": ("grey", [
        ("rrect", [128, 128, 50.86, 38.77, 14.41]),
        ("box", [101.33, 128, 16.96, 29.19, 6.05]),
    ]),
    "split-right": ("grey", [
        ("rrect", [128, 128, 50.86, 38.77, 14.41]),
        ("box", [154.67, 128, 16.96, 29.19, 6.05]),
    ]),
    "split-up": ("grey", [
        ("rrect", [128, 128, 48.5, 44.59, 14.53]),
        ("box", [128, 103.77, 38.75, 14.52, 5.74]),
    ]),
    "split-down": ("grey", [
        ("rrect", [128, 128, 48.5, 44.59, 14.53]),
        ("box", [128, 152.23, 38.75, 14.52, 5.74]),
    ]),
    "toggle-maximize": ("grey", [
        ("line", [123.13, 89.22, 89.25, 89.26, 89.22, 123.13]),
        ("line", [89.53, 89.52, 123.14, 123.13]),
        ("line", [132.87, 166.78, 166.75, 166.73, 166.78, 132.87]),
        ("line", [166.43, 166.41, 132.86, 132.87]),
    ]),
    "new-worktree": ("grey", [
        ("ring", [98.88, 94.04, 12.1]),
        ("ring", [98.88, 166.78, 12.1]),
        ("ring", [161.94, 98.89, 12.11]),
        ("line", [98.86, 106.31, 98.81, 150.28]),
        ("cubic", [162.13, 114.63, 160.36, 142.88, 95.96, 127.57, 98.69, 153.94]),
    ]),
    "agent": ("agent", [
        ("cubic", [128, 79.53, 121.24, 106.59, 105.9, 121.87, 84.37, 128.01], "xy"),
        ("ring", [128, 128, 6.75, 4.01]),
    ]),
    "find-file": ("grey", [
        ("line", [118.29, 166.78, 89.23, 166.75, 89.23, 84.36, 137.69, 84.36, 156.92, 103.6, 157.15, 113.43]),
        ("line", [132.82, 87.94, 132.81, 108.59, 157.27, 108.59]),
        ("ring", [147.4, 142.55, 19.38]),
        ("line", [161.33, 156.46, 176.48, 171.63]),
    ]),
    "find-in-files": ("grey", [
        ("line", [84.36, 94.13, 171.64, 94.13]),
        ("line", [84.36, 123.2, 118.29, 123.19]),
        ("line", [84.36, 152.28, 108.57, 152.28]),
        ("ring", [152.25, 137.7, 21.33]),
        ("line", [166.81, 152.25, 181.35, 171.64]),
    ]),
    "find-definition": ("grey", [
        ("line", [118.31, 137.69, 137.69, 118.31]),
        ("quad", [108.58, 84.36, 97.56, 84.25, 95.34, 97.39], "xy"),
        ("line", [94.92, 99.06, 93.08, 113.97], "xy"),
        ("quad", [92.87, 114.1, 90.98, 128.07, 79.57, 127.94], "xy"),
    ]),
    "console": ("grey", [
        ("line", [137.69, 79.52, 89.23, 137.67, 123.14, 137.69, 118.32, 176.48, 171.65, 108.61, 132.84, 108.59, 137.57, 80.3]),
    ]),
    "settings": ("grey", [
        ("line", [84.36, 103.72, 113.47, 103.7]),
        ("line", [146.49, 103.71, 171.64, 103.72]),
        ("ring", [128, 103.75, 14.54]),
        ("line", [84.36, 152.28, 133.12, 152.29]),
        ("line", [165.31, 152.26, 171.64, 152.28]),
        ("ring", [147.38, 152.24, 14.54]),
    ]),
    "rune-help": ("grey", [
        ("line", [84.37, 93.97, 84.36, 166.77], "x"),
        ("cubic", [88.84, 94.1, 104.77, 87.92, 117.48, 88.84, 127.34, 98.27]),
        ("cubic", [171.68, 94.08, 157.31, 88.15, 142.32, 88.62, 129.25, 97.98]),
        ("cubic", [87.13, 165.82, 95.8, 162.22, 113.5, 159.14, 127.44, 166.6]),
        ("cubic", [168.87, 165.83, 160.28, 162.25, 142.55, 159.11, 128.56, 166.59]),
        ("line", [128.11, 101.94, 128.11, 166.73]),
    ]),
}


def mirrored(shape):
    """Yields the kind and numbers of each copy of the shape."""
    kind, nums = shape[0], shape[1]
    axes = shape[2] if len(shape) > 2 else ""
    copies = [nums]
    if "x" in axes:
        copies += [_flip(kind, n, 0) for n in copies]
    if "y" in axes:
        copies += [_flip(kind, n, 1) for n in copies]
    for n in copies:
        yield kind, n


def _flip(kind, nums, axis):
    nums = list(nums)
    if kind in ("line", "quad", "cubic"):
        for i in range(axis, len(nums), 2):
            nums[i] = 256 - nums[i]
    else:
        nums[axis] = 256 - nums[axis]
    return nums


def flatten(kind, nums, steps=12):
    """Returns the points of the polyline that draws a path shape."""
    if kind == "line":
        return [(nums[i], nums[i + 1]) for i in range(0, len(nums), 2)]
    if kind == "quad":
        x0, y0, cx, cy, x1, y1 = nums
        return [((1 - t) ** 2 * x0 + 2 * (1 - t) * t * cx + t * t * x1,
                 (1 - t) ** 2 * y0 + 2 * (1 - t) * t * cy + t * t * y1)
                for t in (i / steps for i in range(steps + 1))]
    if kind == "cubic":
        x0, y0, ax, ay, bx, by, x1, y1 = nums
        return [((1 - t) ** 3 * x0 + 3 * (1 - t) ** 2 * t * ax + 3 * (1 - t) * t * t * bx
                 + t ** 3 * x1,
                 (1 - t) ** 3 * y0 + 3 * (1 - t) ** 2 * t * ay + 3 * (1 - t) * t * t * by
                 + t ** 3 * y1)
                for t in (i / steps for i in range(steps + 1))]
    raise ValueError(kind)