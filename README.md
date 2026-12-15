# Linear-inspired theme for Rune

A Linear-inspired dark palette and HUD for [Rune](https://rune.build). Rounded pane frames and capsule tabs sit on a near-black canvas. Focus changes the pane fill rather than adding an accent-colored border.

The HUD is drawn with Kage shaders rather than PNG sprites. The GPU draws each frame, tab, button and quick menu icon at the size of the cells it covers, so the HUD stays sharp at every font size and on every display.

![Rune with the Linear palette, rounded tabs, and graphite status bars](docs/preview.png)

## Install and select

Run in Rune's console:

```
pkg install github.com/ernestrc/rune-theme-linear
```

## Package layout

- `config.yaml` is the package entry point. It defines the palette and wires up the HUD.
- `assets/` contains the Kage shaders. All asset paths resolve through `$RUNE_DATADIR/lib/$RUNE_PKG_ID`; there is no build step or external asset download. One shader draws all eight slots of a frame, so the slots of a frame share a file. One shader also draws every state of what it draws: Rune tells it whether its window has the focus, and whether its button or tab is selected, under the pointer or pressed, so the theme has no focus tables or per-state files.
- `tools/generate_shaders.py` writes every shader in `assets/` except `wallpaper.kage`, and `tools/quickmenu_icons.py` holds the shapes of the quick menu's icons. To change a color or a measurement, edit them and run `python3 tools/generate_shaders.py`.
