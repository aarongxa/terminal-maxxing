# Jetstream Mono

A coding and terminal monospace typeface engineered to stay **extremely close to JetBrains Mono** in proportions, letterforms, stroke rhythm, and screen legibility.

## Highlights

- **Exact JetBrains Mono Proportions**: `600` advance on `1000` UPM, generous `484u` character fill (`side_bearing = 58`), tall `550` x-height, `730` cap height, `750` ascenders, `-230` descenders, and near-monolinear optical weight (`sh ≈ 0.92 × sv`).
- **Signature Letterforms**:
  - Stadium-oval superellipses (`super_k = 0.63`) with dead-flat 0°/90° open terminal cuts
  - Pure circular geometric dots (`i`, `j`, `.`, `,`, `:`, `;`, `!`, `?`, `0`)
  - **Center-dotted round zero (`0`) default**, with **slashed zero** via `+zero` / `+ss01`
  - Curved-foot `l` and `t`, clean single-story `g`, double-story `a`, straighter-spined `6`/`9`, clean angled `7` (no left hook), deep-V `M`, tall-apex `W`/`w`, and high-set 5-pointed `*`
  - **True 9° italics** with single-story italic `a` and descender-tailed italic `f`
- **37 Programming Ligatures (`calt`)**: Includes JetBrains Mono's signature **parallel-slanted `<=` and `>=`**, plus `->`, `<-`, `=>`, `-->`, `<--`, `<->`, `<=>`, `==>`, `<==`, `==`, `===`, `!=`, `!==`, `~=`, `|>`, `<|`, `::`, `:=`, `::=`, `<<`, `>>`, `++`, `--`, `---`, `&&`, `||`, `**`, `!!`, `//`, `/*`, `*/`, `<!--`, `...`, `??`, `?.` (with divider guards for `====`, `----`, `////`).
- **6 Styles × 3 Formats (`TTF`, `OTF`, `WOFF2`)**: `Regular` (400), `Medium` (500), `Bold` (700), `Italic`, `Medium Italic`, and `Bold Italic`.
- **Complete `600 × 1200` Terminal / TUI Suite (`663` glyphs)**: All 128 Box Drawing glyphs (including rounded `╭ ╮ ╯ ╰`), 32 Block Elements, Geometric Shapes, 256 Braille Patterns, and Powerline symbols (`          –`) locked to `[-250, 950]` (`lineGap = 0`, `USE_TYPO_METRICS`).

## Install

Installed automatically by `terminal-maxxing`'s `./install.sh`, or manually on macOS:

```bash
cp dist/ttf/*.ttf ~/Library/Fonts/
```

## Editor & Terminal Setup

### VS Code (`settings.json`)
```json
{
  "editor.fontFamily": "'Jetstream Mono', monospace",
  "editor.fontLigatures": true,
  "terminal.integrated.fontFamily": "'Jetstream Mono'"
}
```
Use `"'calt', 'zero'"` in `editor.fontLigatures` to switch from the default dotted zero to the slashed zero.

### Ghostty (`~/.config/ghostty/config`)
```ini
font-family = Jetstream Mono
font-size = 13
```
