"""Give every table of a two-column Word document fixed cell widths.

    python paper/geo_cnn_ieee_tables.py <document.docx> [column width in DXA]

pandoc writes relative column widths as a table grid with a percentage table
width and no cell widths; Word and LibreOffice then lay the table out
automatically and may squeeze a numeric column until its values wrap.  This
rescales each table's grid to the width of one text column (default 5040 DXA,
3.5 in), sets the table width in absolute units, fixes the layout and writes
the width of every cell, so that both programs render the same columns.
"""
from __future__ import annotations

from pathlib import Path
import re
import sys
import zipfile


def fix_table(table: str, width: int) -> str:
    grid = [int(w) for w in re.findall(r'<w:gridCol w:w="(\d+)"', table)]
    if not grid:
        return table
    scale = width / sum(grid)
    columns = [int(round(w * scale)) for w in grid]
    columns[-1] += width - sum(columns)
    table = re.sub(r"<w:tblGrid>.*?</w:tblGrid>",
                   "<w:tblGrid>" + "".join(f'<w:gridCol w:w="{w}" />' for w in columns) + "</w:tblGrid>", table, count=1, flags=re.S)
    table = re.sub(r"<w:tblW [^>]*/>", f'<w:tblW w:w="{width}" w:type="dxa" />', table, count=1)
    if "<w:tblLayout" not in table:
        table = table.replace("</w:tblPr>", '<w:tblLayout w:type="fixed" /></w:tblPr>', 1)

    def fix_row(match: re.Match) -> str:
        row = match.group(0)
        cells = iter(columns)

        def cell(m: re.Match) -> str:
            w = next(cells, columns[-1])
            inner = m.group(1) or ""
            inner = re.sub(r"<w:tcW [^>]*/>", "", inner)
            return f'<w:tcPr><w:tcW w:w="{w}" w:type="dxa" />{inner}</w:tcPr>'

        return re.sub(r"<w:tcPr>(.*?)</w:tcPr>|<w:tcPr />", lambda m: cell(m), row, flags=re.S)

    return re.sub(r"<w:tr>.*?</w:tr>|<w:tr [^>]*>.*?</w:tr>", fix_row, table, flags=re.S)


def main() -> None:
    target = Path(sys.argv[1])
    width = int(sys.argv[2]) if len(sys.argv) > 2 else 5040
    with zipfile.ZipFile(target) as archive:
        parts = {name: archive.read(name) for name in archive.namelist()}
        infos = archive.infolist()
    document = parts["word/document.xml"].decode("utf-8")
    document, count = re.subn(r"<w:tbl>.*?</w:tbl>", lambda m: fix_table(m.group(0), width), document, flags=re.S)
    parts["word/document.xml"] = document.encode("utf-8")
    with zipfile.ZipFile(target, "w", zipfile.ZIP_DEFLATED) as archive:
        for info in infos:
            archive.writestr(info, parts[info.filename])
    print(f"{target.name}: {count} tables set to {width} DXA with fixed cell widths")


if __name__ == "__main__":
    main()
