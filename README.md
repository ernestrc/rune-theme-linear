# Linear for Rune

A Linear-inspired dark palette and HUD for the [Rune IDE](https://rune.build). Rounded pane frames and capsule tabs sit on a near-black canvas. Focus changes the pane fill rather than adding an accent-colored border.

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
- `assets/` contains the PNG sprites and the `wallpaper.kage` shader. All asset paths resolve through `$RUNE_DATADIR/lib/$RUNE_PKG_ID`; there is no build step or external asset download.

The HUD artwork is for Rune's graphical interface. Use a Rune build with support for multi-cell frame corners, tab and button sprite outsets, and Kage wallpaper shaders.