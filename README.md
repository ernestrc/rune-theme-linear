# Linear for Rune

A Linear-inspired dark palette and HUD for the [Rune IDE](https://rune.build). Rounded pane frames and capsule tabs sit on a near-black canvas. Focus changes the pane fill rather than adding an accent-colored border.

The HUD is drawn with Kage shaders rather than PNG sprites. The GPU draws each frame, tab, button and quick menu icon at the size of the cells it covers, so the HUD stays sharp at every font size and on every display.

![Rune with the Linear palette, rounded tabs, and graphite status bars](docs/preview.png)

| Surface | Color |
| --- | --- |
| Canvas | `#09090a` |
| Inactive pane | `#0d0d0e` |
| Focused pane | `#121213` |
| Status bars | `#212226` |
| Accent | `#5e6ad2` |

## Install

Once the repository is published, run these commands in the Rune console (substitute the repository ID if hosted elsewhere):

```text
pkg install github.com/ernestrc/rune-theme-linear
guithemecolors linear
```

To select the palette at startup, set this in your user config:

```yaml
gui:
  default_theme: linear
```

This package includes both a **palette** and **HUD settings**. Installing it registers `linear` without replacing `romero` or changing your default palette. The HUD is a config overlay: its tabs, frames, quick menu, editor status bar, prompt buttons, and empty-pane gradient apply while the package is installed, not only while the palette is selected. It also styles Rune Agent if you already have it; it does not install the agent. Explicit settings in your own config take precedence.

To remove it, restore your previous `gui.default_theme` if you changed it, then run `pkg remove github.com/ernestrc/rune-theme-linear`.

## Package layout

- `config.yaml` is the package entry point. It defines the palette and wires up the HUD.
- `assets/` contains the Kage shaders. All asset paths resolve through `$RUNE_DATADIR/lib/$RUNE_PKG_ID`; there is no build step or external asset download. One shader draws all eight slots of a frame, so the slots of a frame share a file. One shader also draws every state of what it draws: Rune tells it whether its window has the focus, and whether its button or tab is selected, under the pointer or pressed, so the theme has no focus tables or per-state files.
- `tools/generate_shaders.py` writes every shader in `assets/` except `wallpaper.kage`, and `tools/quickmenu_icons.py` holds the shapes of the quick menu's icons. To change a color or a measurement, edit them and run `python3 tools/generate_shaders.py`.

The HUD artwork is for Rune's graphical interface. Use a Rune build with support for shader images and their state uniforms, multi-cell frame corners, and tab and button sprite outsets. The terminal UI shows each slot's characters instead.