"""Dump the structure of the C# reference Word files to JSON (no Word needed)."""
import json
import sys
import zipfile
from pathlib import Path
from xml.etree import ElementTree

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"


def attr(element, name):
    return None if element is None else element.get(W + name)


def text_of(element):
    return "".join(t.text or "" for t in element.iter(W + "t"))


def control_info(sdt):
    props = sdt.find(W + "sdtPr")
    return {
        "tag": attr(props.find(W + "tag"), "val"),
        "alias": attr(props.find(W + "alias"), "val"),
    }


def paragraph_info(p):
    info = {
        "type": "paragraph",
        "style": attr(p.find(W + "pPr/" + W + "pStyle"), "val"),
        "text": text_of(p),
    }
    controls = [dict(control_info(s), text=text_of(s)) for s in p.iter(W + "sdt")]
    if controls:
        info["controls"] = controls
    fields = "".join(i.text or "" for i in p.iter(W + "instrText")).strip()
    if fields:
        info["fields"] = fields
    if next(p.iter(W + "drawing"), None) is not None:
        info["drawing"] = True
    return info


def blocks_of(parent):
    blocks = []
    for child in parent:
        if child.tag == W + "p":
            blocks.append(paragraph_info(child))
        elif child.tag == W + "tbl":
            rows = [
                [blocks_of(cell) for cell in row.iter(W + "tc")]
                for row in child.findall(W + "tr")
            ]
            blocks.append({"type": "table", "rows": rows})
        elif child.tag == W + "sdt":
            content = child.find(W + "sdtContent")
            blocks.append(dict(control_info(child), type="control",
                               blocks=blocks_of(content)))
    return blocks


def page_info(body):
    section = body.find(W + "sectPr")
    size = section.find(W + "pgSz")
    margin = section.find(W + "pgMar")
    return {
        "width": int(attr(size, "w")),
        "height": int(attr(size, "h")),
        "margins": {
            side: int(attr(margin, side))
            for side in ("top", "right", "bottom", "left", "header", "footer")
        },
        "title_page": section.find(W + "titlePg") is not None,
        "rtl": section.find(W + "bidi") is not None,
    }


def dump_docx(source):
    with zipfile.ZipFile(source) as archive:
        root = ElementTree.fromstring(archive.read("word/document.xml"))
    body = root.find(W + "body")
    return {"page": page_info(body), "blocks": blocks_of(body)}


def dump_folder(folder):
    return {path.stem: dump_docx(path) for path in sorted(Path(folder).glob("*.docx"))}


def main():
    folder, output = sys.argv[1], Path(sys.argv[2])
    result = dump_folder(folder)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(result, ensure_ascii=False, indent=1), encoding="utf-8")
    print("{} files -> {}".format(len(result), output))


if __name__ == "__main__":
    main()
