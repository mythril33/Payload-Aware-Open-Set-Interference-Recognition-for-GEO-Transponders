"""Write the Word style template of the condensed manuscript.

    python paper/geo_cnn_short_reference.py <reference.docx>

Starts from pandoc's default reference document and sets A4 paper, 2 cm
margins, an 11 pt serif body, black headings, 9 pt table text and ruled
tables.  The output is a build intermediate and is not committed.
"""
from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys
import zipfile

FONT = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman" />'


def style(xml: str, style_id: str, ppr: str = "", rpr: str = "") -> str:
    """Replace the paragraph and run properties of one style."""
    pattern = re.compile(r'(<w:style [^>]*w:styleId="%s"[^>]*>)(.*?)(</w:style>)' % style_id, re.S)
    match = pattern.search(xml)
    if match is None:
        raise SystemExit(f"style {style_id} not found in the pandoc reference document")
    body = re.sub(r"<w:pPr>.*?</w:pPr>|<w:pPr />|<w:rPr>.*?</w:rPr>|<w:rPr />", "", match.group(2), flags=re.S)
    body += (f"<w:pPr>{ppr}</w:pPr>" if ppr else "") + (f"<w:rPr>{rpr}</w:rPr>" if rpr else "")
    return xml[: match.start()] + match.group(1) + body + match.group(3) + xml[match.end():]


def size(points: float) -> str:
    half = int(round(points * 2))
    return f'<w:sz w:val="{half}" /><w:szCs w:val="{half}" />'


def main() -> None:
    target = Path(sys.argv[1])
    subprocess.run(["pandoc", "-o", str(target), "--print-default-data-file", "reference.docx"], check=True)
    with zipfile.ZipFile(target) as archive:
        parts = {name: archive.read(name) for name in archive.namelist()}
    xml = parts["word/styles.xml"].decode("utf-8")
    xml = re.sub(r"<w:rPrDefault>.*?</w:rPrDefault>",
                 f'<w:rPrDefault><w:rPr>{FONT}{size(11)}<w:lang w:val="en-GB" w:eastAsia="en-US" w:bidi="ar-SA" /></w:rPr></w:rPrDefault>',
                 xml, flags=re.S)
    xml = re.sub(r"<w:pPrDefault>.*?</w:pPrDefault>",
                 '<w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto" /></w:pPr></w:pPrDefault>',
                 xml, flags=re.S)
    heading = FONT + '<w:b /><w:bCs /><w:color w:val="000000" />'
    keep = "<w:keepNext /><w:keepLines />"
    xml = style(xml, "BodyText", '<w:spacing w:before="0" w:after="110" /><w:jc w:val="both" />')
    xml = style(xml, "Compact", '<w:keepNext /><w:spacing w:before="10" w:after="10" /><w:jc w:val="left" />', size(9))
    xml = style(xml, "Title", keep + '<w:spacing w:before="0" w:after="120" /><w:jc w:val="center" />', heading + size(15))
    xml = style(xml, "Author", keep + '<w:spacing w:before="0" w:after="40" /><w:jc w:val="center" />')
    xml = style(xml, "Date", keep + '<w:spacing w:before="0" w:after="120" /><w:jc w:val="center" />')
    xml = style(xml, "AbstractTitle", keep + '<w:spacing w:before="60" w:after="40" /><w:jc w:val="center" />', "<w:b />" + size(10))
    xml = style(xml, "Abstract", '<w:spacing w:before="0" w:after="110" /><w:ind w:left="340" w:right="340" /><w:jc w:val="both" />', size(10))
    xml = style(xml, "Heading1", keep + '<w:spacing w:before="200" w:after="80" /><w:outlineLvl w:val="0" />', heading + size(13))
    xml = style(xml, "Heading2", keep + '<w:spacing w:before="180" w:after="70" /><w:outlineLvl w:val="1" />', heading + size(12.5))
    xml = style(xml, "Heading3", keep + '<w:spacing w:before="120" w:after="50" /><w:outlineLvl w:val="2" />', heading + size(11.5))
    xml = style(xml, "TableCaption", keep + '<w:spacing w:before="60" w:after="50" /><w:jc w:val="both" />', size(10))
    xml = style(xml, "ImageCaption", '<w:spacing w:before="40" w:after="110" /><w:jc w:val="both" />', size(10))
    xml = style(xml, "CaptionedFigure", keep + '<w:spacing w:before="60" w:after="0" /><w:jc w:val="center" />')
    xml = style(xml, "Bibliography", '<w:spacing w:before="0" w:after="40" /><w:ind w:left="284" w:hanging="284" /><w:jc w:val="left" />', size(9.5))
    xml = style(xml, "Hyperlink", rpr='<w:color w:val="1F3864" />')
    xml = style(xml, "VerbatimChar", rpr='<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New" />' + size(9.5))
    rule = '<w:{side} w:val="single" w:sz="{width}" w:space="0" w:color="000000" />'
    table = re.compile(r'(<w:style [^>]*w:styleId="Table"[^>]*>.*?<w:tblPr>)(.*?)(</w:tblPr>)', re.S)
    borders = "<w:tblBorders>" + rule.format(side="top", width=8) + rule.format(side="bottom", width=8) + "</w:tblBorders>"
    cells = ('<w:tblCellMar><w:top w:w="0" w:type="dxa" /><w:left w:w="60" w:type="dxa" />'
             '<w:bottom w:w="0" w:type="dxa" /><w:right w:w="60" w:type="dxa" /></w:tblCellMar>')
    xml, count = table.subn(lambda m: m.group(1) + '<w:tblInd w:w="0" w:type="dxa" />' + borders + cells + m.group(3), xml)
    if count != 1:
        raise SystemExit("table style not found in the pandoc reference document")
    xml = xml.replace('<w:bottom w:val="single"/>', rule.format(side="bottom", width=4))
    parts["word/styles.xml"] = xml.encode("utf-8")
    document = parts["word/document.xml"].decode("utf-8")
    page = ('<w:sectPr><w:pgSz w:w="11906" w:h="16838" />'
            '<w:pgMar w:top="1134" w:right="1134" w:bottom="1134" w:left="1134" w:header="567" w:footer="567" w:gutter="0" /></w:sectPr>')
    if "<w:sectPr />" not in document:
        raise SystemExit("unexpected section properties in the pandoc reference document")
    parts["word/document.xml"] = document.replace("<w:sectPr />", page).encode("utf-8")
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in parts.items():
            if not name.endswith("/"):
                archive.writestr(name, data)


if __name__ == "__main__":
    main()
