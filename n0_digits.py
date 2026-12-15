import win32com.client

WD_HEADER_FOOTER_PRIMARY = 1
WD_ALIGN_PAGE_NUMBER_CENTER = 1
PERSIAN_DIGITS = "۰۱۲۳۴۵۶۷۸۹"


def main():
    word = win32com.client.Dispatch("Word.Application")
    word.Visible = True
    doc = word.Documents.Add()

    footer = doc.Sections(1).Footers(WD_HEADER_FOOTER_PRIMARY)
    footer.PageNumbers.Add(WD_ALIGN_PAGE_NUMBER_CENTER, True)

    for style in range(0, 70):
        try:
            footer.PageNumbers.NumberStyle = style
            footer.Range.Fields.Update()
            text = footer.Range.Text.strip()
        except Exception as error :
            print("سبک", style, "خطا:", error)
            continue
        print("سبک", style, "->", text)            

    print("تموم شد")

if __name__ == "__main__":
    main()