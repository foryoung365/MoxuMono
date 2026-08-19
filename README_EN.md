# Moxu Mono

[简体中文](README.md) | English

Moxu Mono is a bilingual monospace font family for code editors and terminals. Google Sans Code has priority, while Maple Mono NF CN supplies missing CJK characters, kana, Bopomofo, symbols, and Nerd Font icons.

![Moxu Mono preview](documentation/MoxuMono-preview.png)

## Features

- Preserves the original outlines, metrics, and OpenType layout features for every character covered by Google Sans Code.
- Uses Maple Mono NF CN only for Unicode codepoints missing from Google Sans Code.
- Maintains a strict 1:2 Latin-to-CJK cell width ratio.
- Includes Nerd Font PUA icons.
- Provides true Regular, Bold, Italic, and Bold Italic static faces.
- Does not use synthetic bold, programmatic slanting, or variable-font tables.

## Download

Download the latest archive from [Releases](https://github.com/foryoung365/MoxuMono/releases/latest).

## Installation

Install all four files together:

```text
MoxuMono-Regular.ttf
MoxuMono-Bold.ttf
MoxuMono-Italic.ttf
MoxuMono-BoldItalic.ttf
```

Select this family name in applications:

```text
Moxu Mono
```

The operating system will automatically select the true Regular, Bold, Italic, or Bold Italic face requested by an application.

Restart editors such as Notepad++ and Visual Studio Code after installing the fonts. Visual Studio Code example:

```json
{
  "editor.fontFamily": "'Moxu Mono', monospace",
  "editor.fontLigatures": true,
  "editor.fontWeight": "400"
}
```

## Glyph Sources

| Style | Primary GSC face | Maple supplement |
|---|---|---|
| Regular | Google Sans Code Regular v7.000 | Maple Mono NF CN Regular v7.200 |
| Bold | Google Sans Code Bold v7.000 | Maple Mono NF CN Bold v7.200 |
| Italic | Google Sans Code Italic v7.000 | Maple Mono NF CN Italic v7.200 |
| Bold Italic | Google Sans Code Bold Italic v7.000 | Maple Mono NF CN Bold Italic v7.200 |

## Building

Python 3.9+ and fontTools are required:

```powershell
py -m pip install -r scripts/requirements.txt
py scripts/build.py --gsc-dir D:\fonts\GoogleSansCode\static --maple-dir D:\fonts\MapleMono-NF-CN --output-dir build
```

`--gsc-dir` must contain the four static Google Sans Code TTF files. `--maple-dir` must contain the four matching static Maple Mono NF CN TTF files.

## Validation

Version 1.000 was validated with:

- fontTools checksum, glyph order, cmap, metrics, and style-bit checks;
- full-font parsing with FontForge;
- private four-face family loading through Windows GDI+;
- availability checks for the true Regular, Bold, Italic, and Bold Italic styles;
- observation of Windows font-driver memory and application event logs.

The final release differs from the user-tested family only in naming, version, and vendor metadata. Functional tables and glyph data are byte-for-byte unchanged.

## License and Trademarks

Google Sans Code and Maple Mono are both licensed under the SIL Open Font License 1.1. The complete license texts are in [`licenses/`](licenses/) and must accompany redistributed font files.

Google Sans Code is a trademark of Google LLC. This project is not affiliated with or endorsed by Google LLC, the Google Sans Code project, or the Maple Mono project. `Moxu Mono` is the new family name used by this modified version.

The font files may not be sold by themselves. Build scripts are licensed under the MIT License.
