def set_content_control_text(doc, tag, text):
    for cc in doc.ContentControls:
        if cc.Tag == tag:
            cc.Range.Text = text
            return True

    return False
