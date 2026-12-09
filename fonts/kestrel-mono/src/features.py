"""OpenType GSUB feature code (.fea) generator for Kestrel Mono.

Generates:
- `calt` (Contextual Alternates): 29 programming ligatures using the monospace
  `LIG` spacer pattern so every character cell retains its exact 600u advance
  width and cursor-selection independence.
  Longest sequences match first (4-char -> 3-char -> 2-char), with `ignore sub`
  guards to protect ASCII divider runs (====, ----, ////, ....) and avoid
  partial mis-triggers inside longer operators.
- `zero` and `ss01`: Dotted zero alternate (`zero` -> `zero.dotted`) for users
  who prefer a dotted zero over Kestrel's default slashed zero.
"""

from __future__ import annotations


# Ordered longest-first: (glyph_sequence_tuple, target_ligature_glyph_name, extra_ignores)
LIGATURE_SPECS: list[tuple[tuple[str, ...], str, list[str]]] = [
    # 4-character ligatures
    (("less", "exclam", "hyphen", "hyphen"), "less_exclam_hyphen_hyphen.liga", [
        "ignore sub less' exclam hyphen hyphen hyphen;",
    ]),

    # 3-character ligatures
    (("equal", "equal", "equal"), "equal_equal_equal.liga", [
        "ignore sub equal equal' equal equal;",
        "ignore sub equal' equal equal equal;",
    ]),
    (("exclam", "equal", "equal"), "exclam_equal_equal.liga", [
        "ignore sub exclam' equal equal equal;",
        "ignore sub exclam exclam' equal equal;",
    ]),
    (("hyphen", "hyphen", "greater"), "hyphen_hyphen_greater.liga", [
        "ignore sub hyphen hyphen' hyphen greater;",
        "ignore sub hyphen' hyphen greater greater;",
    ]),
    (("less", "hyphen", "hyphen"), "less_hyphen_hyphen.liga", [
        "ignore sub less less' hyphen hyphen;",
        "ignore sub less' hyphen hyphen hyphen;",
    ]),
    (("less", "hyphen", "greater"), "less_hyphen_greater.liga", []),
    (("less", "equal", "greater"), "less_equal_greater.liga", []),
    (("equal", "equal", "greater"), "equal_equal_greater.liga", [
        "ignore sub equal equal' equal greater;",
    ]),
    (("less", "equal", "equal"), "less_equal_equal.liga", [
        "ignore sub less' equal equal equal;",
    ]),
    (("colon", "colon", "equal"), "colon_colon_equal.liga", [
        "ignore sub colon colon' colon equal;",
        "ignore sub colon' colon equal equal;",
    ]),
    (("period", "period", "period"), "period_period_period.liga", [
        "ignore sub period period' period period;",
        "ignore sub period' period period period;",
    ]),
    (("hyphen", "hyphen", "hyphen"), "hyphen_hyphen_hyphen.liga", [
        "ignore sub hyphen hyphen' hyphen hyphen;",
        "ignore sub hyphen' hyphen hyphen hyphen;",
        "ignore sub hyphen' hyphen hyphen greater;",
        "ignore sub less hyphen' hyphen hyphen;",
    ]),

    # 2-character ligatures
    (("hyphen", "greater"), "hyphen_greater.liga", [
        "ignore sub hyphen hyphen' greater;",
        "ignore sub hyphen' greater greater;",
    ]),
    (("less", "hyphen"), "less_hyphen.liga", [
        "ignore sub less less' hyphen;",
        "ignore sub less' hyphen hyphen;",
    ]),
    (("equal", "greater"), "equal_greater.liga", [
        "ignore sub equal equal' greater;",
        "ignore sub equal' greater greater;",
    ]),
    (("equal", "equal"), "equal_equal.liga", [
        "ignore sub equal equal' equal;",
        "ignore sub equal' equal equal;",
        "ignore sub exclam equal' equal;",
        "ignore sub less equal' equal;",
        "ignore sub greater equal' equal;",
    ]),
    (("exclam", "equal"), "exclam_equal.liga", [
        "ignore sub exclam exclam' equal;",
        "ignore sub exclam' equal equal;",
    ]),
    (("less", "equal"), "less_equal.liga", [
        "ignore sub less less' equal;",
        "ignore sub less' equal equal;",
        "ignore sub less' equal greater;",
    ]),
    (("greater", "equal"), "greater_equal.liga", [
        "ignore sub greater greater' equal;",
        "ignore sub greater' equal equal;",
    ]),
    (("asciitilde", "equal"), "asciitilde_equal.liga", [
        "ignore sub asciitilde asciitilde' equal;",
        "ignore sub asciitilde' equal equal;",
    ]),
    (("bar", "greater"), "bar_greater.liga", [
        "ignore sub bar bar' greater;",
        "ignore sub bar' greater greater;",
    ]),
    (("less", "bar"), "less_bar.liga", [
        "ignore sub less less' bar;",
        "ignore sub less' bar bar;",
    ]),
    (("colon", "colon"), "colon_colon.liga", [
        "ignore sub colon colon' colon;",
        "ignore sub colon' colon colon;",
        "ignore sub colon' colon equal;",
    ]),
    (("colon", "equal"), "colon_equal.liga", [
        "ignore sub colon colon' equal;",
        "ignore sub colon' equal equal;",
    ]),
    (("less", "less"), "less_less.liga", [
        "ignore sub less less' less;",
        "ignore sub less' less less;",
    ]),
    (("greater", "greater"), "greater_greater.liga", [
        "ignore sub greater greater' greater;",
        "ignore sub greater' greater greater;",
    ]),
    (("plus", "plus"), "plus_plus.liga", [
        "ignore sub plus plus' plus;",
        "ignore sub plus' plus plus;",
    ]),
    (("hyphen", "hyphen"), "hyphen_hyphen.liga", [
        "ignore sub hyphen hyphen' hyphen;",
        "ignore sub hyphen' hyphen hyphen;",
        "ignore sub less hyphen' hyphen;",
        "ignore sub hyphen' hyphen greater;",
    ]),
    (("slash", "slash"), "slash_slash.liga", [
        "ignore sub slash slash' slash;",
        "ignore sub slash' slash slash;",
    ]),
    (("slash", "asterisk"), "slash_asterisk.liga", [
        "ignore sub slash' asterisk slash;",
        "ignore sub slash slash' asterisk;",
    ]),
    (("asterisk", "slash"), "asterisk_slash.liga", [
        "ignore sub slash asterisk' slash;",
        "ignore sub asterisk' slash slash;",
    ]),
    (("bar", "bar"), "bar_bar.liga", [
        "ignore sub bar bar' bar;",
        "ignore sub bar' bar bar;",
    ]),
    (("question", "question"), "question_question.liga", [
        "ignore sub question question' question;",
        "ignore sub question' question question;",
    ]),
    (("question", "period"), "question_period.liga", [
        "ignore sub question question' period;",
        "ignore sub question' period period;",
    ]),
]


def _make_lookup(seq: tuple[str, ...], target: str, extra_ignores: list[str]) -> str:
    """Emit an OpenType chaining contextual lookup for an N-character monospace ligature.

    Uses sequential single-position replacements inside one lookup so that
    slot 0..N-2 become `LIG` and slot N-1 becomes `target` in exact lockstep.
    """
    lname = f"calt_{target.replace('.', '_')}"
    n = len(seq)
    lines = [f"lookup {lname} {{"]
    for ig in extra_ignores:
        lines.append(f"    {ig}")
    # Also guard against re-matching if preceded by LIG
    # Position 0: seq[0]' seq[1] ... seq[n-1] -> LIG
    # Position k (0 < k < n-1): LIG*k seq[k]' seq[k+1] ... seq[n-1] -> LIG
    # Position n-1: LIG*(n-1) seq[n-1]' -> target
    for k in range(n):
        back = " ".join(["LIG"] * k)
        curr = f"{seq[k]}'"
        ahead = " ".join(seq[k + 1:])
        repl = target if k == n - 1 else "LIG"
        parts = [p for p in (back, curr, ahead) if p]
        lines.append(f"    sub {' '.join(parts)} by {repl};")
    lines.append(f"}} {lname};")
    return "\n".join(lines)


def generate_fea() -> str:
    """Generate complete OpenType feature file source for Kestrel Mono."""
    blocks = [
        "languagesystem DFLT dflt;",
        "languagesystem latn dflt;",
        "",
    ]
    for seq, target, ignores in LIGATURE_SPECS:
        blocks.append(_make_lookup(seq, target, ignores))
        blocks.append("")

    blocks.append("feature calt {")
    for _, target, _ in LIGATURE_SPECS:
        lname = f"calt_{target.replace('.', '_')}"
        blocks.append(f"    lookup {lname};")
    blocks.append("} calt;")
    blocks.append("")

    # Dotted zero alternate via `zero` and `ss01`
    blocks.append("feature zero {")
    blocks.append("    sub zero by zero.dotted;")
    blocks.append("} zero;")
    blocks.append("")

    blocks.append("feature ss01 {")
    blocks.append("    sub zero by zero.dotted;")
    blocks.append("} ss01;")
    blocks.append("")

    return "\n".join(blocks)
