"""CBZ companion for Scenet 0.17.0."""
import argparse
from pathlib import Path
import re
import shutil
import sys
import tempfile
from xml.etree import ElementTree as ET
from zipfile import ZipFile, ZipInfo

import scenet
from scenet.emit.page import render_page
from scenet.frontends.registry import load_document


def metadata(meta, pages, series, number, language):
    root = ET.Element("ComicInfo")
    fields = {"Title": meta.get("title"), "Series": series, "Number": number}
    roles = ("Writer", "Penciller", "Inker", "Colorist", "Letterer", "CoverArtist", "Editor")
    for creator in meta.get("creators") or []:
        role = (creator.get("role") or "").lower().replace(" ", "")
        key = {"artist": "penciller", "author": "writer"}.get(role, role)
        tag = next((r for r in roles if r.lower() == key), None)
        if tag:
            fields.setdefault(tag, []).append(creator["name"])
        else:
            print("Skipped unrecognized creator role:", role, file=sys.stderr)
    if language and not re.fullmatch("[a-z]{2,3}", language):
        raise ValueError("Use a lowercase two- or three-letter language code")
    if len({p.direction for p in pages}) != 1:
        raise ValueError("Mixed reading directions cannot share one Manga flag")
    fields.update(PageCount=str(len(pages)), LanguageISO=language,
                  Manga="YesAndRightToLeft" if pages[0].direction == "rtl" else None)
    for tag in ("Title", "Series", "Number", *roles, "PageCount", "LanguageISO", "Manga"):
        value = fields.get(tag)
        if value:
            ET.SubElement(root, tag).text = ", ".join(value) if isinstance(value, list) else value
    xml = ET.tostring(root, encoding="utf-8", xml_declaration=True)
    ET.fromstring(xml)
    return xml


def build(source, output, series=None, number=None, language=None):
    from resvg_py import svg_to_bytes

    if output.exists():
        raise FileExistsError(output)
    book = scenet.compile(source)
    if not book.pages:
        raise ValueError("Define pages in the scene before exporting")
    xml = metadata(load_document(source).meta, book.pages, series, number, language)
    core, resources = book.core, book.resources
    digits = max(4, len(str(len(book.pages))))
    with tempfile.TemporaryFile() as tmp:
        with ZipFile(tmp, "w") as archive:
            for i, page in enumerate(book.pages):
                width, height = round(page.width), round(page.height)
                if min(width, height) < 1 or width * height > 32_000_000:
                    raise ValueError(f"Unsupported dimensions on page {i+1}")
                svg = render_page(core, i, resources=resources, embed_images=True)
                png = svg_to_bytes(svg_string=svg, width=width, height=height,
                                   skip_system_fonts=True)
                archive.writestr(ZipInfo(f"{i+1:0{digits}d}.png"), png)
            archive.writestr(ZipInfo("ComicInfo.xml"), xml)
        tmp.seek(0)
        with output.open("xb") as dest:
            shutil.copyfileobj(tmp, dest)


def main(args):
    if args[:1] != ["build"] or "--cbz" not in args:
        from scenet.cli import main as upstream
        return upstream(args)
    parser = argparse.ArgumentParser(prog="scenet build")
    parser.add_argument("source", type=Path)
    parser.add_argument("--cbz", action="store_true", required=True)
    parser.add_argument("-o", "--output", required=True, type=Path)
    for key in ("series", "number", "language"):
        parser.add_argument("--" + key)
    opts = parser.parse_args(args[1:])
    try:
        build(opts.source, opts.output, opts.series, opts.number, opts.language)
    except Exception as error:
        parser.error(str(error))
    print("Created", opts.output)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
