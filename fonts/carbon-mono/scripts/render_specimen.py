"""Visual proof renderer for Carbon Mono using HarfBuzz (hb-view)."""

from __future__ import annotations
import shutil
import subprocess
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
TTF_DIR = ROOT / "dist" / "ttf"
OUT_DIR = ROOT / "specimens"
HB_VIEW = shutil.which("hb-view") or "/opt/homebrew/bin/hb-view"


def hb_render(
    font_file: Path,
    text: str,
    font_size: int = 64,
    fg: str = "E6EDF3",
    bg: str = "0F141B",
    margin: str = "36",
    line_space: int = 12,
    features: str | None = None,
) -> Image.Image:
    tmp = OUT_DIR / "_tmp_hb.png"
    cmd = [
        HB_VIEW, str(font_file),
        f"--font-size={font_size}", f"--foreground={fg}", f"--background={bg}",
        f"--margin={margin}", f"--line-space={line_space}",
        "--output-format=png", f"--output-file={tmp}",
    ]
    if features:
        cmd.append(f"--features={features}")
    cmd.extend(["--", text])
    subprocess.run(cmd, check=True)
    img = Image.open(tmp).convert("RGB")
    tmp.unlink(missing_ok=True)
    return img


def stack_vertical(images: list[Image.Image], bg_rgb: tuple[int, int, int], pad: int = 16) -> Image.Image:
    w = max(im.width for im in images)
    h = sum(im.height for im in images) + pad * (len(images) - 1)
    canvas = Image.new("RGB", (w, h), bg_rgb)
    y = 0
    for im in images:
        canvas.paste(im, (0, y))
        y += im.height + pad
    return canvas


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    reg = TTF_DIR / "CarbonMono-Regular.ttf"
    med = TTF_DIR / "CarbonMono-Medium.ttf"
    bold = TTF_DIR / "CarbonMono-Bold.ttf"
    ital = TTF_DIR / "CarbonMono-Italic.ttf"
    mital = TTF_DIR / "CarbonMono-MediumItalic.ttf"
    bital = TTF_DIR / "CarbonMono-BoldItalic.ttf"

    # 1. Alphabet & Glyphs sheet
    bg_light, fg_dark, fg_muted = "F8FAFC", "111827", "475569"
    p_title = hb_render(bold, "CARBON MONO  v1.000  —  Compact 540u Retro-Technical Monospace", font_size=44, fg=fg_dark, bg=bg_light, margin="36 36 10 36")
    p_reg = hb_render(
        reg,
        "REGULAR  (400  •  540u compact cell  •  dotted zero default)\n"
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ\n"
        "abcdefghijklmnopqrstuvwxyz\n"
        "0123456789   0O  1lI|  5S  8B  2Z  6G  7T\n"
        "!\"#$%&'()*+,-./:;<=>?@[\\]^_`{|}~\n"
        "ÀÁÂÃÄÅ ÈÉÊË ÌÍÎÏ Ñ ÒÓÔÕÖ ÙÚÛÜ  àáâãäå èéêë ìíîï ñ òóôõö ùúûü\n"
        "← → ↑ ↓ ↔  ≠ ≤ ≥ ± × ÷  • · ° …  ✓ ✗",
        font_size=56, fg=fg_dark, bg=bg_light, margin="24 36 24 36", line_space=16, features="-calt",
    )
    p_slash0 = hb_render(reg, "Slashed Zero (+zero / +ss01):  0000 0xDEADBEEF 1024.00", font_size=46, fg=fg_muted, bg=bg_light, margin="10 36 24 36", features="+zero")
    p_ital = hb_render(
        ital,
        "TRUE ITALIC  (400 Italic, 10° slant — single-story a, tailed f)\n"
        "ABCDEFGHIJKLMNOPQRSTUVWXYZ\n"
        "abcdefghijklmnopqrstuvwxyz   0123456789\n"
        "The quick brown fox jumps over a lazy dog! // flag_info(a, f, g, l)",
        font_size=52, fg="1E3A5F", bg=bg_light, margin="24 36 24 36", line_space=16,
    )
    p_weights = stack_vertical([
        hb_render(reg,   "Regular (400):      fn carbon(x: &str) -> Result<usize, Err> { Ok(0) }", font_size=42, fg=fg_dark, bg=bg_light, margin="8 36"),
        hb_render(med,   "Medium  (500):      fn carbon(x: &str) -> Result<usize, Err> { Ok(0) }", font_size=42, fg=fg_dark, bg=bg_light, margin="8 36"),
        hb_render(bold,  "Bold    (700):      fn carbon(x: &str) -> Result<usize, Err> { Ok(0) }", font_size=42, fg=fg_dark, bg=bg_light, margin="8 36"),
        hb_render(ital,  "Italic  (400i):     // taut industrial geometry & chamfered braces", font_size=42, fg="334155", bg=bg_light, margin="8 36"),
        hb_render(mital, "MedItal (500i):     // taut industrial geometry & chamfered braces", font_size=42, fg="334155", bg=bg_light, margin="8 36"),
        hb_render(bital, "BoldIt  (700i):     // taut industrial geometry & chamfered braces", font_size=42, fg="334155", bg=bg_light, margin="8 36"),
    ], (248, 250, 252), pad=4)

    stack_vertical([p_title, p_reg, p_slash0, p_ital, p_weights], (248, 250, 252), pad=8).save(OUT_DIR / "specimen_alphabet.png")

    # 2. Code & Ligatures sheet
    bg_ide = "0F141B"
    p_lig_hdr = hb_render(bold, "CARBON MONO  —  34 LIGATURES (calt)  &  HIGH-DENSITY CODE", font_size=40, fg="F59E0B", bg=bg_ide, margin="36 36 12 36")
    p_ligs = hb_render(
        reg,
        "Arrows:      ->   <-   =>   -->   <--   <->   <=>   ==>   <==\n"
        "Compare:     ==   ===   !=   !==   <=   >=   ~=\n"
        "Operators:   |>   <|   ::   :=   ::=   <<   >>   ++   --   ---\n"
        "Comments:    //   /*   */   <!--   ...   ??   ?.\n"
        "Protected:   ====   ----   ////   (dividers stay crisp!)",
        font_size=48, fg="E2E8F0", bg=bg_ide, margin="16 36 28 36", line_space=16,
    )
    p_code = hb_render(
        reg,
        "// Carbon Mono — 540u compact cell (+11% columns per tmux split)\n"
        "pub fn evaluate<T: Ord>(items: &[T], limit: usize) -> Option<usize> {\n"
        "    let mut count := 0;\n"
        "    for (idx, val) in items.iter().enumerate() {\n"
        "        if idx >= limit || val != &items[0] {\n"
        "            return items.len().checked_sub(count) ?? Some(0);\n"
        "        }\n"
        "        count += 1;  /* fast path: a === b && c !== d */\n"
        "    }\n"
        "    pipeline |> transform |> filter(|x| x <= 0xFF && x >= 0x10)\n"
        "}",
        font_size=38, fg="D1D9E6", bg=bg_ide, margin="12 36 36 36", line_space=14,
    )
    stack_vertical([p_lig_hdr, p_ligs, p_code], (15, 20, 27), pad=8).save(OUT_DIR / "specimen_code.png")

    # 3. Terminal / TUI / Box Drawing / Powerline / Braille
    p_term_hdr = hb_render(bold, "TERMINAL / TUI  —  540x1200 ZERO-GAP ALIGNMENT PROOF (line-space=0)", font_size=34, fg="34D399", bg=bg_ide, margin="36 36 16 36")
    term_text = (
        "╭─────────────────────────────────────────────────────────╮\n"
        "│   main   Carbon Mono Terminal Proof   ✓ 660 glyphs   │\n"
        "├──────────────────────────┬──────────────────────────────┤\n"
        "│ CPU  ████████████▓▒░ 78% │ ╔═══════════╦══════════════╗ │\n"
        "│ MEM  ████████▒░░░░░░ 52% │ ║ Double    ║ Heavy Box    ║ │\n"
        "│ NET  ▁▂▃▄▅▆▇█▇▆▅▄▃▂▁     │ ╠═══════════╬══════════════╣ │\n"
        "│ BUSY ⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏ ⣿⣶⣤⣀     │ ║ ┏━━━┳━━━┓ ║ ╱╲╳ ▀▄▌▐ ■□  ║ │\n"
        "│                          │ ║ ┣━━━╋━━━┫ ║ ▲△▶▷▼▽◀◁ ◆◇  ║ │\n"
        "│  NORMAL  UTF-8  100%  │ ║ ┗━━━┻━━━┛ ║ ○●◉ ▖▗▘▙▛▜▝  ║ │\n"
        "│                          │ ╚═══════════╩══════════════╝ │\n"
        "╰──────────────────────────┴──────────────────────────────╯"
    )
    p_term = hb_render(reg, term_text, font_size=40, fg="E6EDF3", bg=bg_ide, margin="16 36 36 36", line_space=0)
    stack_vertical([p_term_hdr, p_term], (15, 20, 27), pad=4).save(OUT_DIR / "specimen_terminal.png")

    # 4. Small-size legibility + Kestrel vs Carbon density comparison!
    size_imgs = []
    sample = "0O1lI|7  const fn = (a, b) => a !== b && a <= 0x10FF ? {a} : {b}; // 0123456789"
    for sz in (18, 22, 26, 30, 36, 44):
        size_imgs.append(hb_render(reg, f"{sz:2d}px | {sample}", font_size=sz, fg="E6EDF3", bg=bg_ide, margin="8 36"))
    kestrel_reg = ROOT.parent / "kestrel-mono" / "dist" / "ttf" / "KestrelMono-Regular.ttf"
    if kestrel_reg.exists():
        size_imgs.append(hb_render(kestrel_reg, "KESTREL (600u) | fn split_pane(x: &str) -> Result<usize, Err> { Ok(0x7F) }", font_size=32, fg="7DD3FC", bg=bg_ide, margin="16 36 4 36"))
        size_imgs.append(hb_render(reg,         "CARBON  (540u) | fn split_pane(x: &str) -> Result<usize, Err> { Ok(0x7F) }", font_size=32, fg="FCD34D", bg=bg_ide, margin="4 36 20 36"))
    stack_vertical(size_imgs, (15, 20, 27), pad=6).save(OUT_DIR / "specimen_sizes.png")

    print(f"Rendered 4 Carbon Mono proof sheets -> {OUT_DIR}")


if __name__ == "__main__":
    main()
