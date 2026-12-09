"""Typographic metrics and style presets for Kestrel Mono.

Inspired by JetBrains Mono's signature high x-height (550/1000 UPM),
600-unit monospace cell, and crisp superellipse geometry, refined with
subtle humanist warmth, open apertures, and true 9-degree italics.
"""

from dataclasses import dataclass
import math


@dataclass(frozen=True)
class StyleConfig:
    name: str                  # e.g., "Regular", "Medium", "Bold", "Italic", "MediumItalic", "BoldItalic"
    subfamily: str             # Preferred subfamily name (Name ID 17)
    style_name: str            # Legacy style name (Name ID 2: Regular, Bold, Italic, Bold Italic)
    weight_class: int          # OS/2 usWeightClass (400, 500, 700)
    is_bold: bool
    is_italic: bool

    # Core stroke weights (in 1000 UPM units)
    sv: float                  # Primary vertical stem thickness
    sh: float                  # Primary horizontal bar/arch thickness (optically thinner than sv)
    sd: float                  # Diagonal stroke thickness
    thin: float                # Thinned inner bar / dense-glyph horizontal (e.g. e, a, B, 8, @)
    hair: float                # Fine strokes (slashes inside 0, thin rules, ligature connectors)
    box_light: float           # Light box-drawing line thickness (terminal cell-aligned)
    box_heavy: float           # Heavy box-drawing line thickness

    # Monospace grid & vertical metrics (shared across family for seamless switching)
    upm: int = 1000
    advance: int = 600
    x_height: float = 550.0
    cap_height: float = 730.0
    ascender: float = 755.0
    descender: float = -225.0

    # Cell bounding box (for seamless terminal box drawing, blocks, and Powerline)
    cell_top: float = 950.0
    cell_bottom: float = -250.0

    # Horizontal margins inside 600u cell
    side_bearing: float = 68.0       # Standard left/right margin for H, n, o
    wide_bearing: float = 48.0       # Tighter margin for wide letters (M, W, m, w, @, &)
    narrow_bearing: float = 92.0     # Wider margin for narrow caps (E, F, L, P, S, Z)

    # Optical refinements
    overshoot: float = 13.0          # Round overshoot past baseline, x-height, cap-height
    super_k: float = 0.59            # Superellipse cubic handle factor (JetBrains-style crisp squircle)
    round_r: float = 148.0           # Primary vertical bowl corner radius (x-height letters)
    cap_r: float = 175.0             # Cap-height bowl corner radius
    italic_deg: float = 9.0          # Slant angle for true italics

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
        """Optical vertical center of the x-height."""
        return self.x_height * 0.50

    @property
    def cap_mid_y(self) -> float:
        """Optical vertical center of cap height (slightly above mathematical half)."""
        return self.cap_height * 0.52

    @property
    def cell_mid_y(self) -> float:
        """Exact vertical center of the 1200u terminal cell (-250..950 -> 350)."""
        return (self.cell_top + self.cell_bottom) / 2.0

    @property
    def postscript_name(self) -> str:
        return f"KestrelMono-{self.name}"

    @property
    def full_name(self) -> str:
        if self.name == "Regular":
            return "Kestrel Mono"
        return f"Kestrel Mono {self.subfamily}"


STYLES: list[StyleConfig] = [
    StyleConfig(
        name="Regular",
        subfamily="Regular",
        style_name="Regular",
        weight_class=400,
        is_bold=False,
        is_italic=False,
        sv=82.0,
        sh=73.0,
        sd=79.0,
        thin=64.0,
        hair=56.0,
        box_light=66.0,
        box_heavy=126.0,
    ),
    StyleConfig(
        name="Medium",
        subfamily="Medium",
        style_name="Regular",
        weight_class=500,
        is_bold=False,
        is_italic=False,
        sv=98.0,
        sh=87.0,
        sd=94.0,
        thin=76.0,
        hair=64.0,
        box_light=74.0,
        box_heavy=138.0,
    ),
    StyleConfig(
        name="Bold",
        subfamily="Bold",
        style_name="Bold",
        weight_class=700,
        is_bold=True,
        is_italic=False,
        sv=126.0,
        sh=110.0,
        sd=120.0,
        thin=96.0,
        hair=78.0,
        box_light=86.0,
        box_heavy=156.0,
    ),
    StyleConfig(
        name="Italic",
        subfamily="Italic",
        style_name="Italic",
        weight_class=400,
        is_bold=False,
        is_italic=True,
        sv=80.0,
        sh=71.0,
        sd=77.0,
        thin=62.0,
        hair=54.0,
        box_light=66.0,
        box_heavy=126.0,
    ),
    StyleConfig(
        name="MediumItalic",
        subfamily="Medium Italic",
        style_name="Italic",
        weight_class=500,
        is_bold=False,
        is_italic=True,
        sv=96.0,
        sh=85.0,
        sd=92.0,
        thin=74.0,
        hair=62.0,
        box_light=74.0,
        box_heavy=138.0,
    ),
    StyleConfig(
        name="BoldItalic",
        subfamily="Bold Italic",
        style_name="Bold Italic",
        weight_class=700,
        is_bold=True,
        is_italic=True,
        sv=122.0,
        sh=106.0,
        sd=116.0,
        thin=92.0,
        hair=76.0,
        box_light=86.0,
        box_heavy=156.0,
    ),
]
