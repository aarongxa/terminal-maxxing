"""OpenType GSUB feature generator (.fea) for Carbon Mono.

- `calt`: 34 programming ligatures using monospace `LIG` spacers (540u/slot)
- `zero` / `ss01`: Slashed zero alternate (`zero` -> `zero.slashed`)
"""

from __future__ import annotations

LIGATURE_SPECS: list[tuple[tuple[str, ...], str, list[str]]] = [
    (("less", "exclam", "hyphen", "hyphen"), "less_exclam_hyphen_hyphen.liga", [
        "ignore sub less' exclam hyphen hyphen hyphen;",
    ]),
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
    lname = f"calt_{target.replace('.', '_')}"
    n = len(seq)
    lines = [f"lookup {lname} {{"]
    for ig in extra_ignores:
        lines.append(f"    {ig}")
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
    blocks = ["languagesystem DFLT dflt;", "languagesystem latn dflt;", ""]
    for seq, target, ignores in LIGATURE_SPECS:
        blocks.append(_make_lookup(seq, target, ignores))
        blocks.append("")

    blocks.append("feature calt {")
    for _, target, _ in LIGATURE_SPECS:
        blocks.append(f"    lookup calt_{target.replace('.', '_')};")
    blocks.append("} calt;")
    blocks.append("")

    blocks.append("feature zero {\n    sub zero by zero.slashed;\n} zero;\n")
    blocks.append("feature ss01 {\n    sub zero by zero.slashed;\n} ss01;\n")
    return "\n".join(blocks)
