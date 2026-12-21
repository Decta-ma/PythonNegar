"""Extract Word template pages (docx) into JSON page specs.

Usage:
    python tools/extract_templates.py <templates_xml> <template_id> <docx_dir> <out_dir>

Example (Azad Yazd, template id 1):
    python tools/extract_templates.py app/create_doc/templates_src/Templates.xml 1 \
        app/create_doc/templates_src/azad_yazd app/create_doc/templates/azad_yazd

Only the Python standard library is used.
"""

import json
import os
import shutil
import sys
import xml.etree.ElementTree as ET
import zipfile

W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
R = "{http://schemas.openxmlformats.org/officeDocument/2006/relationships}"
REL = "{http://schemas.openxmlformats.org/package/2006/relationships}"
WP = "{http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing}"
A = "{http://schemas.openxmlformats.org/drawingml/2006/main}"

ALIGN_MAP = {
    "left": "left", "start": "left",
    "right": "right", "end": "right",
    "center": "center",
    "both": "justify", "distribute": "justify",
}


def load_pages(templates_xml, template_id):
    """Return the template's folder name and its ordered page list from Templates.xml."""
    root = ET.parse(templates_xml).getroot()
    for template in root.iter("template"):
        if template.get("id") == str(template_id):
            pages = []
            for sub in template.iter("subTemplate"):
                pages.append({
                    "order": int(sub.get("order", "0")),
                    "page_id": sub.get("id"),
                    "file_name": sub.get("fileName"),
                    "disabled": sub.get("isDisable") == "true",
                })
            pages.sort(key=lambda p: p["order"])
            return template.get("path", ""), pages
    raise SystemExit("template id {} not found".format(template_id))


def run_props(rpr):
    """Read formatting from a run's w:rPr element."""
    props = {}
    if rpr is None:
        return props
    if rpr.find(W + "b") is not None and rpr.find(W + "b").get(W + "val") not in ("0", "false"):
        props["bold"] = True
    size = rpr.find(W + "sz")
    if size is not None:
        props["size"] = int(size.get(W + "val")) / 2
    fonts = rpr.find(W + "rFonts")
    if fonts is not None:
        name = fonts.get(W + "cs") or fonts.get(W + "ascii")
        if name:
            props["font"] = name
    color = rpr.find(W + "color")
    if color is not None and color.get(W + "val") not in (None, "auto", "000000"):
        props["color"] = color.get(W + "val")
    return props


def read_run(run, rels, media_dir, tag=None):
    """Turn one w:r into a list of blocks (text / page_break / image)."""
    out = []
    formatting = run_props(run.find(W + "rPr"))
    for child in run:
        if child.tag == W + "t":
            if child.text:
                item = {"type": "text", "text": child.text}
                item.update(formatting)
                if tag:
                    item["tag"] = tag
                out.append(item)
        elif child.tag == W + "instrText":
            # دستور فیلد پیچیده (مثلاً TOC \o "1-9" ...)
            if child.text:
                out.append({"type": "field", "instr": child.text})
        elif child.tag == W + "tab":
            out.append({"type": "text", "text": "\t"})
        elif child.tag == W + "br" and child.get(W + "type") == "page":
            out.append({"type": "page_break"})
        elif child.tag == W + "drawing":
            blip = child.find(".//" + A + "blip")
            if blip is not None:
                rel_id = blip.get(R + "embed")
                target = rels.get(rel_id)
                if target:
                    name = os.path.basename(target)
                    src = os.path.join(media_dir, name)
                    out.append({"type": "image", "file": name, "exists": os.path.exists(src)})
    return out


def read_paragraph(p, rels, media_dir, block_tag=None):
    """Turn one w:p into a paragraph block.

    block_tag: tag of a block-level content control that wraps this paragraph.
    """
    ppr = p.find(W + "pPr")
    para = {"type": "paragraph", "runs": []}

    if ppr is not None:
        jc = ppr.find(W + "jc")
        if jc is not None:
            para["align"] = ALIGN_MAP.get(jc.get(W + "val"), "left")
        if ppr.find(W + "bidi") is not None:
            para["rtl"] = True
        style = ppr.find(W + "pStyle")
        if style is not None:
            para["style"] = style.get(W + "val")
        spacing = ppr.find(W + "spacing")
        if spacing is not None:
            if spacing.get(W + "before"):
                para["space_before"] = int(spacing.get(W + "before")) / 20
            if spacing.get(W + "after"):
                para["space_after"] = int(spacing.get(W + "after")) / 20
        if ppr.find(W + "pageBreakBefore") is not None:
            para["page_break_before"] = True

    if block_tag:
        para.setdefault("controls", []).append(block_tag)

    for child in p:
        if child.tag == W + "r":
            para["runs"].extend(read_run(child, rels, media_dir, tag=block_tag))
        elif child.tag == W + "sdt":
            # Inline content control (run level): keep its tag on every run inside.
            sdt_pr = child.find(W + "sdtPr")
            tag_el = sdt_pr.find(W + "tag") if sdt_pr is not None else None
            tag = tag_el.get(W + "val") if tag_el is not None else None
            content = child.find(W + "sdtContent")
            if content is None:
                continue
            for run in content.iter(W + "r"):
                para["runs"].extend(read_run(run, rels, media_dir, tag=tag))
            if tag:
                para.setdefault("controls", []).append(tag)
        elif child.tag == W + "fldSimple":
            para["runs"].append({"type": "field", "instr": child.get(W + "instr", "")})
        elif child.tag == W + "hyperlink":
            for run in child.iter(W + "r"):
                para["runs"].extend(read_run(run, rels, media_dir))

    return para


def read_document(docx_path, out_media_dir):
    """Return (blocks, media_names) for one docx file."""
    with zipfile.ZipFile(docx_path) as archive:
        document = ET.fromstring(archive.read("word/document.xml"))

        rels = {}
        rel_path = "word/_rels/document.xml.rels"
        if rel_path in archive.namelist():
            for rel in ET.fromstring(archive.read(rel_path)).iter(REL + "Relationship"):
                rels[rel.get("Id")] = rel.get("Target")

        os.makedirs(out_media_dir, exist_ok=True)
        for name in archive.namelist():
            if name.startswith("word/media/"):
                target = os.path.join(out_media_dir, os.path.basename(name))
                with archive.open(name) as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst)

    media_dir = out_media_dir
    body = document.find(W + "body")
    blocks = []
    read_block_children(body, rels, media_dir, blocks, block_tag=None)
    return blocks


def sdt_tag(sdt):
    """Return the w:tag value of a w:sdt element, or None."""
    sdt_pr = sdt.find(W + "sdtPr")
    tag_el = sdt_pr.find(W + "tag") if sdt_pr is not None else None
    return tag_el.get(W + "val") if tag_el is not None else None


def read_block_children(container, rels, media_dir, blocks, block_tag):
    """Walk body-level children. Block-level w:sdt is unwrapped (recursively)."""
    for element in container:
        if element.tag == W + "p":
            blocks.append(read_paragraph(element, rels, media_dir, block_tag=block_tag))
        elif element.tag == W + "tbl":
            # Tables are recorded as a marker only; they are handled in a later step.
            blocks.append({"type": "table", "unsupported_yet": True})
        elif element.tag == W + "sdt":
            tag = sdt_tag(element) or block_tag
            content = element.find(W + "sdtContent")
            if content is not None:
                read_block_children(content, rels, media_dir, blocks, block_tag=tag)


def main():
    if len(sys.argv) != 5:
        raise SystemExit(__doc__)

    templates_xml, template_id, docx_dir, out_dir = sys.argv[1:]
    folder_name, pages = load_pages(templates_xml, template_id)
    media_dir = os.path.join(out_dir, "media")
    os.makedirs(out_dir, exist_ok=True)

    summary = []
    for page in pages:
        src = os.path.join(docx_dir, page["file_name"])
        if not os.path.exists(src):
            summary.append((page["page_id"], "MISSING FILE", src))
            continue

        blocks = read_document(src, media_dir)
        spec = {
            "page_id": page["page_id"],
            "order": page["order"],
            "source_file": page["file_name"],
            "disabled": page["disabled"],
            "blocks": blocks,
        }
        target = os.path.join(out_dir, page["page_id"] + ".json")
        with open(target, "w", encoding="utf-8") as fh:
            json.dump(spec, fh, ensure_ascii=False, indent=2)

        controls = sum(len(b.get("controls", [])) for b in blocks)
        tables = sum(1 for b in blocks if b["type"] == "table")
        summary.append((page["page_id"], "ok", "paragraphs={} controls={} tables={}".format(
            len(blocks), controls, tables)))

    index = {
        "template_folder": folder_name,
        "pages": [{"page_id": p["page_id"], "order": p["order"], "disabled": p["disabled"]}
                  for p in pages],
    }
    with open(os.path.join(out_dir, "index.json"), "w", encoding="utf-8") as fh:
        json.dump(index, fh, ensure_ascii=False, indent=2)

    for page_id, status, info in summary:
        print("{:24} {:14} {}".format(page_id, status, info))
    print("done:", len(summary), "pages ->", out_dir)


if __name__ == "__main__":
    main()
