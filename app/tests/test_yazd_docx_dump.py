import io
import zipfile

from app.yazd.docx_dump import dump_docx

DOCUMENT = """<w:document xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main">
<w:body>
<w:sdt><w:sdtPr><w:tag w:val="_field_Title_Fa"/></w:sdtPr><w:sdtContent>
<w:p><w:pPr><w:pStyle w:val="Title"/></w:pPr><w:r><w:t>عنوان</w:t></w:r></w:p>
</w:sdtContent></w:sdt>
<w:sectPr><w:pgSz w:w="11907" w:h="16839"/>
<w:pgMar w:top="1" w:right="2" w:bottom="3" w:left="4" w:header="5" w:footer="6"/>
<w:bidi/></w:sectPr>
</w:body></w:document>"""


def make_docx():
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("word/document.xml", DOCUMENT.encode("utf-8"))
    return buffer


def test_dump_reads_page_setup():
    page = dump_docx(make_docx())["page"]
    assert page["margins"]["right"] == 2
    assert page["rtl"] and not page["title_page"]


def test_dump_reads_controls_and_paragraphs():
    control = dump_docx(make_docx())["blocks"][0]
    assert control["tag"] == "_field_Title_Fa"
    assert control["blocks"] == [{"type": "paragraph", "style": "Title", "text": "عنوان"}]
