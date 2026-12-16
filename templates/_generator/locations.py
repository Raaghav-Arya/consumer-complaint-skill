"""Location validation and script-aware typography for the three renderers."""
import argparse
import html
import unicodedata
from itertools import groupby


# Unicode blocks with matching Noto Sans and fontspec script names.
SCRIPTS = {
    0x0900: "Devanagari", 0x0980: "Bengali", 0x0A00: "Gurmukhi",
    0x0A80: "Gujarati", 0x0B00: "Oriya", 0x0B80: "Tamil",
    0x0C00: "Telugu", 0x0C80: "Kannada", 0x0D00: "Malayalam",
}


def script_of(char):
    return SCRIPTS.get(ord(char) & ~0x7f)


def runs(value):
    for script, chars in groupby(value, script_of):
        yield script, "".join(chars)


def place_name(value):
    name = unicodedata.normalize("NFC", " ".join(value.split()))
    for char in name:
        if char in "0123456789 .,'’()-/&–":
            continue
        if char.isalpha() and unicodedata.name(char, "").startswith("LATIN "):
            continue
        if script_of(char) and unicodedata.category(char)[0] in "LMN":
            continue
        raise argparse.ArgumentTypeError(f"unsupported place-name character: {char!r}")
    if not any(c.isalpha() for c in name):
        raise argparse.ArgumentTypeError("provide a place name, e.g. New Delhi")
    return name


def pdf_string(value):
    return "<FEFF" + value.encode("utf-16-be").hex() + ">"


def tex_text(value):
    parts = []
    for script, part in runs(value):
        if script:
            parts.append(rf"{{\Place{script} {part}}}")
        else:
            parts.append(part.replace("&", r"\&").replace("{", r"\{").replace("}", r"\}"))
    return "".join(parts)


def shaped_line(page, rect, value, size, latin_font, files, fonts, archive):
    """Draw shaped outlines with a separate logical-order Unicode search layer."""
    import pymupdf as pdf

    spans = []
    css = [f"@font-face {{font-family: base; src:url({files[latin_font]});}}",
           f"* {{margin:0; padding:0; white-space:nowrap; line-height:1.1; "
           f"font-family:base; font-size:{size}pt;}}"]
    for script, part in runs(value):
        if script:
            css.append(f"@font-face {{font-family:{script}; src:url(noto/NotoSans{script}-Bold.ttf);}}")
            spans.append(f'<span style="font-family:{script}">{part}</span>')
        else:
            spans.append(html.escape(part))
    # ActualText alone is interpreted inconsistently for reordered vowels and
    # ligatures. Keep HarfBuzz's visual shaping but don't expose glyph IDs as text.
    with pdf.open() as scratch:
        line = scratch.new_page(width=rect.width, height=rect.height)
        spare, _ = line.insert_htmlbox(line.rect, "".join(spans), css="\n".join(css),
                                       archive=archive, scale_low=0.6)
        if spare < 0:
            raise ValueError(f"Location does not fit: {value}")
        svg = line.get_svg_image(text_as_path=True).encode()
        with pdf.open(stream=svg, filetype="svg") as outlines:
            with pdf.open(stream=outlines.convert_to_pdf(), filetype="pdf") as vector:
                page.show_pdf_page(rect, vector, 0)

    segments = [(script or latin_font, part) for script, part in runs(value)]
    widths = [fonts[key].text_length(part, fontsize=size) for key, part in segments]
    scale = (rect.width - 2) / sum(widths)
    origin = pdf.Point(rect.x0 + 1, rect.y0 + size)
    for (key, part), width in zip(segments, widths):
        if key != latin_font:
            page.insert_font(fontname=key, fontbuffer=fonts[key].buffer)
        page.insert_text(origin, part, fontname=key, fontsize=size, render_mode=3,
                         morph=(origin, pdf.Matrix(scale, 1)))
        origin.x += width * scale
