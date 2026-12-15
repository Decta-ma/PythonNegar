import win32com.client
WD_STYLE_HEADING_1 = -2
WD_SECTION_BREAK_NEXT_PAGE = 2
WD_HEADER_FOOTER_PRIMARY = 1
WD_ALIGN_PAGE_NUMBER_CENTER = 1

SECTION_TITLES = ("روکش", "چکیده", "فصل 1")

def number_sections(doc):
    for section in doc.Sections:
        footer = section.Footers(WD_HEADER_FOOTER_PRIMARY)
        if section.Index > 1:
            footer.LinkToPrevious = False
        footer.PageNumbers.RestartNumberingAtSection = True
        footer.PageNumbers.StartingNumber = 1

    for section in doc.Sections:
        footer = section.Footers(WD_HEADER_FOOTER_PRIMARY)
        footer.PageNumbers.Add(WD_ALIGN_PAGE_NUMBER_CENTER, True)
        footer.Range.Font.Name = "B Zar"
        footer.Range.Font.NameBi = "B Zar"
        print("بخش", section.Index, "پاصفحه:", footer.Range.Text.strip())

def main():
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = True
    doc = word.Documents.Add()
    selection = word.Selection

    for index, title in enumerate(SECTION_TITLES):
        selection.TypeText(title)
        selection.Style = doc.Styles(WD_STYLE_HEADING_1)
        selection.TypeParagraph()
        if index < len(SECTION_TITLES) - 1:
            selection.InsertBreak(WD_SECTION_BREAK_NEXT_PAGE)


    number_sections(doc)

    toc = doc.TablesOfContents.Add(
        Range=doc.Range(0, 0),
        UseHeadingStyles=True,
        UpperHeadingLevel=1,
        LowerHeadingLevel=3,
    )
    toc.Update()
    print("تعداد فهرست‌ها:", doc.TablesOfContents.Count)

    print("تعداد بخش‌ها:", doc.Sections.Count)

if __name__ == "__main__":
    main()