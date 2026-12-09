"""Typographic metrics and style presets for Jetstream Mono.

Engineered to stay extraordinarily faithful to JetBrains Mono's iconic visual
rhythm and screen legibility:
- 600u advance on 1000 UPM, generous 484u letter fill (side_bearing = 58)
- Tall 550 x-height, 730 cap height, 750 ascender, -230 descender
- Near-monolinear optical contrast (sh ~ 0.92 * sv) for razor-even Retina/LCD weight
- Taut stadium-oval superellipse bowls (super_k = 0.63), dead-flat 0/90-deg cuts
- Pure circular dots, center-dotted zero default (+zero slashed), true 9-deg italics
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

    # Near-monolinear optical weights (JetBrains Mono hallmark)
    sv: float
    sh: float
    sd: float
    thin: float
    hair: float
    box_light: float
    box_heavy: float

    # Exact JetBrains Mono vertical & horizontal rhythm
    upm: int = 1000
    advance: int = 600
    x_height: float = 550.0
    cap_height: float = 730.0
    ascender: float = 750.0
    descender: float = -230.0

    # Zero-gap terminal cell bounds (600 x 1200)
    cell_top: float = 950.0
    cell_bottom: float = -250.0

    # Fuller JetBrains Mono cell occupancy (484u standard body width)
    side_bearing: float = 58.0
    wide_bearing: float = 40.0
    narrow_bearing: float = 78.0

    # Optical geometry
    overshoot: float = 12.0
    super_k: float = 0.63          # Crisp stadium-oval tension (JetBrains signature!)
    italic_deg: float = 9.0        # Exact JetBrains Mono 9-degree italic angle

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
        return f"JetstreamMono-{self.name}"

    @property
    def full_name(self) -> str:
        if self.name == "Regular":
            return "Jetstream Mono"
        return f"Jetstream Mono {self.subfamily}"


STYLES: list[StyleConfig] = [
    StyleConfig(
        name="Regular",
        subfamily="Regular",
        style_name="Regular",
        weight_class=400,
        is_bold=False,
        is_italic=False,
        sv=84.0,
        sh=77.0,
        sd=81.0,
        thin=69.0,
        hair=58.0,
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
        sv=100.0,
        sh=92.0,
        sd=96.0,
        thin=81.0,
        hair=66.0,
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
        sv=128.0,
        sh=116.0,
        sd=122.0,
        thin=100.0,
        hair=80.0,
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
        sv=82.0,
        sh=75.0,
        sd=79.0,
        thin=67.0,
        hair=56.0,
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
        sv=98.0,
        sh=90.0,
        sd=94.0,
        thin=79.0,
        hair=64.0,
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
        sv=124.0,
        sh=112.0,
        sd=118.0,
        thin=96.0,
        hair=78.0,
        box_light=86.0,
        box_heavy=156.0,
    ),
]
