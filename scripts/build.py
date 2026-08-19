from __future__ import annotations

import argparse
from pathlib import Path

from fontTools.misc.transform import Transform
from fontTools.pens.recordingPen import DecomposingRecordingPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.ttLib import TTFont
from fontTools.ttLib.scaleUpem import scale_upem
from fontTools.ttLib.tables._c_m_a_p import CmapSubtable


STYLES = (
    ("Regular", "Regular"),
    ("Bold", "Bold"),
    ("Italic", "Italic"),
    ("BoldItalic", "Bold Italic"),
)


def unicode_cmap(font: TTFont) -> dict[int, str]:
    result: dict[int, str] = {}
    for table in font["cmap"].tables:
        if table.isUnicode() and table.format != 14:
            result.update(table.cmap)
    return result


def set_name(font: TTFont, name_id: int, value: str) -> None:
    font["name"].names = [record for record in font["name"].names if record.nameID != name_id]
    font["name"].setName(value, name_id, 3, 1, 0x0409)
    font["name"].setName(value, name_id, 1, 0, 0)


def unique_name(existing: set[str], source_name: str) -> str:
    stem = f"supp.{source_name}"[:58]
    candidate = stem
    index = 1
    while candidate in existing:
        suffix = f".{index}"
        candidate = stem[: 63 - len(suffix)] + suffix
        index += 1
    existing.add(candidate)
    return candidate


def decomposed_glyph(glyph_set, source_name: str, delta_x: int):
    recording = DecomposingRecordingPen(glyph_set)
    glyph_set[source_name].draw(recording)
    pen = TTGlyphPen(None)
    recording.replay(TransformPen(pen, Transform(1, 0, 0, 1, delta_x, 0)))
    return pen.glyph()


def merge_face(
    gsc_path: Path,
    maple_path: Path,
    output_path: Path,
    family: str,
    version: str,
    style_token: str,
    style_name: str,
) -> None:
    base = TTFont(gsc_path, recalcBBoxes=True, recalcTimestamp=False)
    supplement = TTFont(maple_path, recalcBBoxes=True, recalcTimestamp=False)
    scale_upem(supplement, base["head"].unitsPerEm)

    original_order = base.getGlyphOrder().copy()
    base_map = unicode_cmap(base)
    supplement_map = unicode_cmap(supplement)
    missing = {cp: name for cp, name in supplement_map.items() if cp not in base_map}

    existing = set(original_order)
    source_to_target: dict[str, str] = {}
    added_map: dict[int, str] = {}
    glyph_set = supplement.getGlyphSet()

    for codepoint, source_name in sorted(missing.items()):
        target_name = source_to_target.get(source_name)
        if target_name is None:
            target_name = unique_name(existing, source_name)
            source_to_target[source_name] = target_name

            source_advance, _ = supplement["hmtx"][source_name]
            if source_advance == 0:
                target_advance = 0
            elif source_advance <= 1500:
                target_advance = 1200
            else:
                target_advance = 2400
            glyph = decomposed_glyph(
                glyph_set,
                source_name,
                (target_advance - source_advance) // 2,
            )
            base["glyf"][target_name] = glyph
            if glyph.numberOfContours:
                glyph.recalcBounds(base["glyf"])
                lsb = glyph.xMin
            else:
                lsb = 0
            base["hmtx"][target_name] = (target_advance, lsb)
        added_map[codepoint] = target_name

    base.setGlyphOrder(original_order + list(source_to_target.values()))

    full_map = {**base_map, **added_map}
    for table in base["cmap"].tables:
        if not table.isUnicode() or table.format == 14:
            continue
        if table.format == 4:
            table.cmap.update({cp: name for cp, name in added_map.items() if cp <= 0xFFFF})
        elif table.format in (12, 13):
            table.cmap.update(added_map)
    for platform_id, encoding_id in ((0, 4), (3, 10)):
        table = CmapSubtable.newSubtable(12)
        table.platformID = platform_id
        table.platEncID = encoding_id
        table.language = 0
        table.cmap = full_map.copy()
        base["cmap"].tables.append(table)

    if "STAT" in base:
        del base["STAT"]
    base["name"].names = [record for record in base["name"].names if record.nameID < 256]

    ps_family = family.replace(" ", "")
    ps_name = f"{ps_family}-{style_token}"
    set_name(base, 0, "Copyright 2025 The Google Sans Code Project Authors; Copyright 2022 The Maple Mono Project Authors.")
    set_name(base, 1, family)
    set_name(base, 2, style_name)
    set_name(base, 3, f"{version};MOXU;{ps_name}")
    set_name(base, 4, family if style_token == "Regular" else f"{family} {style_name}")
    set_name(base, 5, f"Version {version}")
    set_name(base, 6, ps_name)
    set_name(base, 7, "Google Sans Code is a trademark of Google LLC. Maple Mono is provided by the Maple Mono Project Authors.")
    set_name(base, 8, "Google Sans Code Project Authors; Maple Mono Project Authors")
    set_name(base, 9, "Google Sans Code Project Authors; Maple Mono Project Authors")
    set_name(base, 10, f"{family} {style_name}: Google Sans Code with missing codepoints supplied by Maple Mono NF CN.")
    set_name(base, 11, "https://github.com/googlefonts/googlesans-code; https://github.com/subframe7536/maple-font")
    set_name(base, 13, "This Font Software is licensed under the SIL Open Font License, Version 1.1.")
    set_name(base, 14, "https://openfontlicense.org")
    set_name(base, 16, family)
    set_name(base, 17, style_name)

    base["head"].fontRevision = float(version)
    base["head"].flags |= 0b10
    base["hhea"].advanceWidthMax = 2400
    base["maxp"].numGlyphs = len(base.getGlyphOrder())
    base["OS/2"].achVendID = "MOXU"
    base["OS/2"].xAvgCharWidth = 1200
    base["OS/2"].panose.bProportion = 9
    base["OS/2"].recalcUnicodeRanges(base)
    base["OS/2"].recalcCodePageRanges(base)
    base["post"].formatType = 3.0
    base["post"].extraNames = []
    base["post"].mapping = {}
    base["post"].isFixedPitch = 1

    output_path.parent.mkdir(parents=True, exist_ok=True)
    base.save(output_path, reorderTables=True)
    validate_face(output_path, family, style_name)
    print(f"built {output_path}: {len(added_map)} codepoints added")


def validate_face(path: Path, family: str, style_name: str) -> None:
    font = TTFont(path, checkChecksums=2)
    cmap = unicode_cmap(font)
    required = "Hello, world! 0123456789 中文测试，。かなカナ→│─\ue0b0\uf101\uf0c9"
    absent = [f"U+{ord(char):04X}" for char in required if ord(char) not in cmap]
    if absent:
        raise RuntimeError(f"{path.name}: missing {absent}")
    if font["name"].getDebugName(1) != family or font["name"].getDebugName(2) != style_name:
        raise RuntimeError(f"{path.name}: name mismatch")
    if any(tag in font for tag in ("fvar", "gvar", "HVAR", "MVAR", "STAT")):
        raise RuntimeError(f"{path.name}: variable table remains")
    if not (font["head"].flags & 0b10):
        raise RuntimeError(f"{path.name}: head.flags bit 1 is clear")
    glyf = font["glyf"]
    for glyph_name in font.getGlyphOrder():
        glyph = glyf[glyph_name]
        if glyph.numberOfContours == 0:
            continue
        glyph.recalcBounds(glyf)
        if font["hmtx"][glyph_name][1] != glyph.xMin:
            raise RuntimeError(f"{path.name}: LSB/xMin mismatch at {glyph_name}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build the four-face Moxu Mono family.")
    parser.add_argument("--gsc-dir", type=Path, required=True)
    parser.add_argument("--maple-dir", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, default=Path("build"))
    parser.add_argument("--family", default="Moxu Mono")
    parser.add_argument("--version", default="1.000")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    outputs = []
    for style_token, style_name in STYLES:
        output = args.output_dir / f"{args.family.replace(' ', '')}-{style_token}.ttf"
        merge_face(
            args.gsc_dir / f"GoogleSansCode-{style_token}.ttf",
            args.maple_dir / f"MapleMono-NF-CN-{style_token}.ttf",
            output,
            args.family,
            args.version,
            style_token,
            style_name,
        )
        outputs.append(output)

    fonts = [TTFont(path) for path in outputs]
    if {font["name"].getDebugName(1) for font in fonts} != {args.family}:
        raise RuntimeError("family linkage failed")
    print("family build complete")


if __name__ == "__main__":
    main()
