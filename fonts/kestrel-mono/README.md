# Kestrel Mono

A coding and terminal monospace typeface strongly inspired by **JetBrains Mono**, built with crisp geometric superellipse proportions, tall x-height (`550/1000 UPM`), subtle humanist warmth, true 9° italics, 34 programming ligatures, and cell-locked terminal/TUI glyphs.

## Highlights

- **6 Styles (`TTF`, `OTF`, `WOFF2`)**: `Regular` (400), `Medium` (500), `Bold` (700), `Italic`, `Medium Italic`, and `Bold Italic`.
- **JetBrains-Inspired Proportions**: `600` advance width on `1000` UPM, tall `550` x-height, `730` cap height, `755` ascenders, optical horizontal/vertical contrast, and superellipse bowls with generous open apertures.
- **Unmistakable Code Readability**: Default slashed zero (`0`) with optional dotted zero (`+zero` / `+ss01`), distinct `1` / `l` / `I` / `|`, and single-story `g`.
- **True 9° Italics**: Dedicated single-story italic `a`, descender-tailed italic `f`, and refined curved exit feet on `d, h, i, m, n, u`.
- **34 Programming Ligatures (`calt`)**: Monospace cell-preserving `LIG` spacer lookups (`->`, `<-`, `=>`, `-->`, `<--`, `<->`, `<=>`, `==>`, `<==`, `==`, `===`, `!=`, `!==`, `<=`, `>=`, `~=`, `|>`, `<|`, `::`, `:=`, `::=`, `<<`, `>>`, `++`, `--`, `---`, `//`, `/*`, `*/`, `<!--`, `...`, `??`, `?.`) with guards keeping `====`, `----`, and `////` intact.
- **Complete Terminal / TUI Coverage (`660` glyphs)**:
  - All 128 Unicode Box Drawing glyphs (`U+2500–U+257F`, including rounded corners `╭ ╮ ╯ ╰`, light, heavy, double, dashed, and diagonals) locked to `[-250, 950]` vertical cell bounds (`lineGap = 0`, `USE_TYPO_METRICS`).
  - All 32 Block Elements (`U+2580–U+259F`) & 256 Braille Patterns (`U+2800–U+28FF`) for CLI spinners and `btop` sparklines.
  - Powerline symbols (`U+E0A0`, `U+E0A2`, `U+E0B0–U+E0BF` including rounded pills ` `, triangles ` `, diagonal separators, and Git branch ``).

## Install on macOS

```bash
cp dist/ttf/*.ttf ~/Library/Fonts/
```

(Or install the `.otf` files from `dist/otf/` if you prefer CFF cubic outlines.)

## Editor & Terminal Setup

### VS Code (`settings.json`)
```json
{
  "editor.fontFamily": "'Kestrel Mono', monospace",
  "editor.fontLigatures": true,
  "terminal.integrated.fontFamily": "'Kestrel Mono'"
}
```
To prefer the dotted zero over the default slashed zero:
```json
{
  "editor.fontLigatures": "'calt', 'zero'"
}
```

### Ghostty (`~/.config/ghostty/config`)
```ini
font-family = Kestrel Mono
font-size = 13
```

### WezTerm (`~/.wezterm.lua`)
```lua
config.font = wezterm.font("Kestrel Mono")
config.font_size = 13.0
```

### Kitty (`~/.config/kitty/kitty.conf`)
```ini
font_family      Kestrel Mono Regular
bold_font        Kestrel Mono Bold
italic_font      Kestrel Mono Italic
bold_italic_font Kestrel Mono Bold Italic
```

## Rebuild & Customize

All weights, metrics, and glyph curves live in `src/`. Adjust any parameter in `src/metrics.py` or outlines in `src/glyphs_*.py` and rebuild all 18 font files in ~2 seconds:

```bash
.venv/bin/python -m src.build
.venv/bin/python scripts/render_specimen.py
```

Open `specimens/preview.html` in a browser to test live typing, ligatures, weights, italics, and `+zero`.
