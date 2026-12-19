
from app.create_doc.word_builder import WordDocumentBuilder

with WordDocumentBuilder() as builder:
    builder.add_logo()

    builder.add_paragraph(
        "دانشگاه یزد",
        font_size=18,
        bold=True,
        alignment=1,
    )

    builder.add_paragraph(
        "دانشکده علوم ریاضی",
        font_size=14,
        alignment=2,
        rtl=True,
    )

    builder.add_paragraph(
        "Computer Science - دانشگاه یزد",
        font_size=12,
        alignment=2,
        rtl=True,
    )

    builder.add_paragraph(
        "PythonNegar Word Engine",
        font_name="Times New Roman",
        font_size=12,
        alignment=0,
        rtl=False,
    )

    builder.save("output/test_document.docx")

print("Document created successfully.")
