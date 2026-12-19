"""Write the Word style template for the IEEE-style two-column documents.

    python paper/geo_cnn_ieee_reference.py <reference.docx>

Starts from pandoc's default reference document and sets US Letter paper,
IEEE conference margins (0.75 in top, 1 in bottom, 0.625 in sides), two
columns of 3.5 in with a 0.25 in gap, a 10 pt Times-compatible serif body,
centred small-capital section headings, 8 pt captions and references and
ruled tables.  The output is a build intermediate and is not committed.
"""
from __future__ import annotations

from pathlib import Path
import re
import subprocess
import sys
import zipfile

FONT = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:eastAsia="Times New Roman" w:cs="Times New Roman" />'
PAGE = ('<w:pgSz w:w="12240" w:h="15840" />'
        '<w:pgMar w:top="1080" w:right="900" w:bottom="1440" w:left="900" w:header="540" w:footer="720" w:gutter="0" />')
COLUMNS = '<w:cols w:num="2" w:space="360" />'


def style(xml: str, style_id: str, ppr: str = "", rpr: str = "") -> str:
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
                 f'<w:rPrDefault><w:rPr>{FONT}{size(10)}<w:lang w:val="en-US" w:eastAsia="en-US" w:bidi="ar-SA" /></w:rPr></w:rPrDefault>',
                 xml, flags=re.S)
    xml = re.sub(r"<w:pPrDefault>.*?</w:pPrDefault>",
                 '<w:pPrDefault><w:pPr><w:spacing w:after="0" w:line="240" w:lineRule="auto" /></w:pPr></w:pPrDefault>',
                 xml, flags=re.S)
    keep = "<w:keepNext /><w:keepLines />"
    black = '<w:color w:val="000000" />'
    xml = style(xml, "BodyText", '<w:spacing w:before="0" w:after="0" /><w:ind w:firstLine="200" /><w:jc w:val="both" />')
    xml = style(xml, "FirstParagraph", '<w:spacing w:before="0" w:after="0" /><w:ind w:firstLine="0" /><w:jc w:val="both" />')
    xml = style(xml, "Compact", '<w:keepNext /><w:spacing w:before="0" w:after="0" /><w:ind w:firstLine="0" /><w:jc w:val="left" />', size(8))
    xml = style(xml, "Title", keep + '<w:spacing w:before="0" w:after="200" /><w:jc w:val="center" />', FONT + black + size(24))
    xml = style(xml, "Author", keep + '<w:spacing w:before="0" w:after="60" /><w:jc w:val="center" />', size(11))
    xml = style(xml, "Date", keep + '<w:spacing w:before="0" w:after="160" /><w:jc w:val="center" />', size(10))
    xml = style(xml, "Heading1", keep + '<w:spacing w:before="200" w:after="100" /><w:jc w:val="center" /><w:outlineLvl w:val="0" />',
                FONT + black + "<w:smallCaps />" + size(10))
    xml = style(xml, "Heading2", keep + '<w:spacing w:before="120" w:after="60" /><w:outlineLvl w:val="1" />', FONT + black + "<w:i />" + size(10))
    xml = style(xml, "Heading3", keep + '<w:spacing w:before="80" w:after="40" /><w:outlineLvl w:val="2" />', FONT + black + "<w:i />" + size(10))
    xml = style(xml, "TableCaption", keep + '<w:spacing w:before="120" w:after="60" /><w:jc w:val="center" />', "<w:smallCaps />" + size(8))
    xml = style(xml, "ImageCaption", '<w:spacing w:before="60" w:after="120" /><w:jc w:val="both" />', size(8))
    xml = style(xml, "CaptionedFigure", keep + '<w:spacing w:before="120" w:after="0" /><w:jc w:val="center" />')
    xml = style(xml, "Bibliography", '<w:spacing w:before="0" w:after="20" /><w:ind w:left="300" w:hanging="300" /><w:jc w:val="both" />', size(8))
    xml = style(xml, "Hyperlink", rpr=black)
    xml = style(xml, "VerbatimChar", rpr='<w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New" />' + size(9))
    rule = '<w:{side} w:val="single" w:sz="{width}" w:space="0" w:color="000000" />'
    table = re.compile(r'(<w:style [^>]*w:styleId="Table"[^>]*>.*?<w:tblPr>)(.*?)(</w:tblPr>)', re.S)
    borders = "<w:tblBorders>" + rule.format(side="top", width=8) + rule.format(side="bottom", width=8) + "</w:tblBorders>"
    cells = ('<w:tblCellMar><w:top w:w="0" w:type="dxa" /><w:left w:w="50" w:type="dxa" />'
             '<w:bottom w:w="0" w:type="dxa" /><w:right w:w="50" w:type="dxa" /></w:tblCellMar>')
    xml, count = table.subn(lambda m: m.group(1) + '<w:tblInd w:w="0" w:type="dxa" /><w:jc w:val="center" />' + borders + cells + m.group(3), xml)
    if count != 1:
        raise SystemExit("table style not found in the pandoc reference document")
    xml = xml.replace('<w:bottom w:val="single"/>', rule.format(side="bottom", width=4))
    parts["word/styles.xml"] = xml.encode("utf-8")
    document = parts["word/document.xml"].decode("utf-8")
    if "<w:sectPr />" not in document:
        raise SystemExit("unexpected section properties in the pandoc reference document")
    parts["word/document.xml"] = document.replace("<w:sectPr />", f"<w:sectPr>{PAGE}{COLUMNS}</w:sectPr>").encode("utf-8")
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for name, data in parts.items():
            if not name.endswith("/"):
                archive.writestr(name, data)


if __name__ == "__main__":
    main()
