# Carbon Mono

A compact, high-density retro-technical coding and terminal monospace typeface inspired by **Berkeley Mono**, **Iosevka**, and **PragmataPro**, engineered as the dense-split companion to **Kestrel Mono** inside `terminal-maxxing`.

## Highlights

- **Compact `540 × 1200` Cell (`+11%` More Columns)**: Fits significantly more code, tmux splits, and fzf preview output per line without sacrificing vertical legibility (`540` x-height, `740` cap height, `765` ascenders).
- **6 Styles (`TTF`, `OTF`, `WOFF2`)**: `Regular` (400), `Medium` (500), `Bold` (700), `Italic`, `Medium Italic`, and `Bold Italic`.
- **Distinct Industrial Character**:
  - Taut rectilinear superellipse geometry (`super_k = 0.68`)
  - Crisp square-cut dots (`.`, `,`, `:`, `;`, `i`, `j`, `0`, `•`, Braille)
  - Architectural 45°-chamfered curly braces (`{` `}`), 5-pointed technical asterisk (`*`), top-hooked straight-leg `7`, and slab-footed `l` / `i`
  - **Dotted zero (`0`) default** with **slashed zero** available via `+zero` / `+ss01`
  - Brisk **true 10° technical italics** (single-story italic `a`, descender-tailed italic `f`, compact beveled exit feet)
- **34 Programming Ligatures (`calt`)**: Cell-preserving `540u` `LIG` spacer lookups (`->`, `<-`, `=>`, `-->`, `<--`, `<->`, `<=>`, `==>`, `<==`, `==`, `===`, `!=`, `!==`, `<=`, `>=`, `~=`, `|>`, `<|`, `::`, `:=`, `::=`, `<<`, `>>`, `++`, `--`, `---`, `//`, `/*`, `*/`, `<!--`, `...`, `??`, `?.`) with guards keeping `====`, `----`, and `////` intact.
- **Complete Terminal / TUI Suite (`660` glyphs)**: Cell-locked `540 × 1200` (`lineGap = 0`, `USE_TYPO_METRICS`) Box Drawing (128), Block Elements (32), Geometric Shapes, Braille Patterns (256), and Powerline symbols (`          –`).

## Install

Installed automatically by `terminal-maxxing`'s `./install.sh`, or manually on macOS:

```bash
cp dist/ttf/*.ttf ~/Library/Fonts/
```

## Editor & Terminal Setup

### VS Code (`settings.json`)
```json
{
  "editor.fontFamily": "'Carbon Mono', monospace",
  "editor.fontLigatures": true,
  "terminal.integrated.fontFamily": "'Carbon Mono'"
}
```
Use `"'calt', 'zero'"` in `editor.fontLigatures` to switch from the default dotted zero to the slashed zero.

### Ghostty (`~/.config/ghostty/config`)
```ini
font-family = Carbon Mono
font-size = 13
```

## Rebuild

Requires `fonttools`, `brotli`, `skia-pathops`, and `pillow`:

```bash
python3 -m src.build
python3 scripts/render_specimen.py
```
