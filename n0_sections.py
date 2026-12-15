"""N0: فهرست بخش‌های یک docx با نوع و شماره‌گذاری صفحهٔ هر بخش (فقط‌خواندنی)."""

import sys
import zipfile
from xml.etree import ElementTree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def attr(element, name):
    return None if element is None else element.get(W + name)


def describe(sect, first_text):
    numbering = sect.find(W + "pgNumType")
    return {
        "first_text": first_text[:40],
        "break": attr(sect.find(W + "type"), "val") or "nextPage",
        "num_format": attr(numbering, "fmt"),
        "num_start": attr(numbering, "start"),
        "footers": len(sect.findall(W + "footerReference")),
        "headers": len(sect.findall(W + "headerReference")),
        "title_page": sect.find(W + "titlePg") is not None,
    }


def list_sections(path):
    with zipfile.ZipFile(path) as archive:
        root = ElementTree.fromstring(archive.read("word/document.xml"))
    body = root.find(W + "body")

    sections = []
    first_text = ""
    for paragraph in body.iter(W + "p"):
        text = "".join(t.text or "" for t in paragraph.iter(W + "t")).strip()
        if text and not first_text:
            first_text = text
        sect = paragraph.find(W + "pPr/" + W + "sectPr")
        if sect is not None:
            sections.append(describe(sect, first_text))
            first_text = ""

    last = body.find(W + "sectPr")
    if last is not None:
        sections.append(describe(last, first_text))
    return sections


def main():
    for index, info in enumerate(list_sections(sys.argv[1]), 1):
        print(index, info)


if __name__ == "__main__":
    main()