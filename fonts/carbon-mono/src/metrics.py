"""Typographic metrics and style presets for Carbon Mono.

A compact, high-density retro-technical coding & terminal typeface
inspired by Berkeley Mono, Iosevka, and PragmataPro:
- 540u advance width on 1000 UPM (+11% more columns in tmux splits & fzf)
- Taut rectilinear superellipse geometry (super_k = 0.68)
- Square-cut dots, chamfered technical braces, dotted zero default (+zero slashed)
- True 10-degree technical italics & cell-locked 540x1200 terminal glyphs
"""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class StyleConfig:
    name: str
    subfamily: str
    style_name: str
    weight_class: int
    is_bold: bool
    is_italic: bool

    # Core stroke weights (in 1000 UPM units, tuned for crisp 540u compact cell)
    sv: float
    sh: float
    sd: float
    thin: float
    hair: float
    box_light: float
    box_heavy: float

    # Compact monospace grid & vertical metrics
    upm: int = 1000
    advance: int = 540
    x_height: float = 540.0
    cap_height: float = 740.0
    ascender: float = 765.0
    descender: float = -225.0

    # Exact terminal cell bounds (540 x 1200, zero-gap box drawing & Powerline)
    cell_top: float = 950.0
    cell_bottom: float = -250.0

    # Horizontal margins inside 540u compact cell
    side_bearing: float = 54.0
    wide_bearing: float = 36.0
    narrow_bearing: float = 74.0

    # Retro-technical industrial geometry parameters
    overshoot: float = 11.0
    super_k: float = 0.68            # Taut rectilinear industrial superellipse!
    italic_deg: float = 10.0         # Brisk 10-degree technical italic slant

    @property
    def slant(self) -> float:
        return math.tan(math.radians(self.italic_deg)) if self.is_italic else 0.0

    @property
    def left(self) -> float:
        return self.side_bearing

    @property
    def right(self) -> float:
        return self.advance - self.side_bearing

    @property
    def mid_x(self) -> float:
        return self.advance / 2.0

    @property
    def mid_y(self) -> float:
        return self.x_height * 0.50

    @property
    def cap_mid_y(self) -> float:
        return self.cap_height * 0.52

    @property
    def cell_mid_y(self) -> float:
        return (self.cell_top + self.cell_bottom) / 2.0

    @property
    def postscript_name(self) -> str:
        return f"CarbonMono-{self.name}"

    @property
    def full_name(self) -> str:
        if self.name == "Regular":
            return "Carbon Mono"
        return f"Carbon Mono {self.subfamily}"


STYLES: list[StyleConfig] = [
    StyleConfig(
        name="Regular",
        subfamily="Regular",
        style_name="Regular",
        weight_class=400,
        is_bold=False,
        is_italic=False,
        sv=78.0,
        sh=70.0,
        sd=75.0,
        thin=61.0,
        hair=54.0,
        box_light=62.0,
        box_heavy=118.0,
    ),
    StyleConfig(
        name="Medium",
        subfamily="Medium",
        style_name="Regular",
        weight_class=500,
        is_bold=False,
        is_italic=False,
        sv=94.0,
        sh=84.0,
        sd=90.0,
        thin=72.0,
        hair=62.0,
        box_light=70.0,
        box_heavy=130.0,
    ),
    StyleConfig(
        name="Bold",
        subfamily="Bold",
        style_name="Bold",
        weight_class=700,
        is_bold=True,
        is_italic=False,
        sv=118.0,
        sh=104.0,
        sd=113.0,
        thin=90.0,
        hair=74.0,
        box_light=82.0,
        box_heavy=148.0,
    ),
    StyleConfig(
        name="Italic",
        subfamily="Italic",
        style_name="Italic",
        weight_class=400,
        is_bold=False,
        is_italic=True,
        sv=76.0,
        sh=68.0,
        sd=73.0,
        thin=60.0,
        hair=52.0,
        box_light=62.0,
        box_heavy=118.0,
    ),
    StyleConfig(
        name="MediumItalic",
        subfamily="Medium Italic",
        style_name="Italic",
        weight_class=500,
        is_bold=False,
        is_italic=True,
        sv=92.0,
        sh=82.0,
        sd=88.0,
        thin=70.0,
        hair=60.0,
        box_light=70.0,
        box_heavy=130.0,
    ),
    StyleConfig(
        name="BoldItalic",
        subfamily="Bold Italic",
        style_name="Bold Italic",
        weight_class=700,
        is_bold=True,
        is_italic=True,
        sv=114.0,
        sh=100.0,
        sd=109.0,
        thin=86.0,
        hair=72.0,
        box_light=82.0,
        box_heavy=148.0,
    ),
]
