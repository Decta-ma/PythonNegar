"""نشانگر درست برای ورودی‌های فارسی (CTkEntry و tk.Entry)."""

import tkinter as tk


def enable_rtl_cursor(entry):
    """نشانگر درست برای متن فارسی.

    Tk متن فارسی را راست‌به‌چپ نمایش می‌دهد ولی جای نشانگر را چپ‌به‌راست حساب
    می‌کند. پس نشانگر خود Tk مخفی و یک خط باریک در جای درست رسم می‌شود.
    """
    inner = getattr(entry, "_entry", entry)  # CTkEntry یا tk.Entry
    inner.configure(insertwidth=0)
    caret = tk.Frame(inner, width=2)
    blink_job = None

    def measure(text):
        return int(inner.tk.call("font", "measure", inner.cget("font"), text))

    def left_edge():
        # مختصات لبهٔ چپ متن در فیلد راست‌چین
        text = inner.get()
        inset = (
            int(inner.cget("borderwidth")) + int(inner.cget("highlightthickness")) + 1
        )
        if measure(text) <= inner.winfo_width() - 2 * inset:
            return inner.winfo_width() - inset - measure(text)
        return inset - measure(text[: inner.index("@0")])

    def caret_x(index):
        text = inner.get()
        if not text:
            return inner.winfo_width() - 3
        return left_edge() + measure(text) - measure(text[:index])

    def blink(visible=True):
        nonlocal blink_job
        if visible:
            x = max(0, min(caret_x(inner.index("insert")), inner.winfo_width() - 2))
            caret.configure(bg=inner.cget("fg"))
            caret.place(x=x, rely=0.1, relheight=0.8)
        else:
            caret.place_forget()
        blink_job = inner.after(500, blink, not visible)

    def stop(_event=None):
        nonlocal blink_job
        if blink_job is not None:
            inner.after_cancel(blink_job)
            blink_job = None
        caret.place_forget()

    def scroll_to_caret():
        # در متن بلندتر از فیلد، محل تایپ باید در دید بماند
        text = inner.get()
        x = caret_x(inner.index("insert"))
        width = inner.winfo_width()
        if not text or 0 <= x <= width - 2:
            return
        offset = x - left_edge()  # فاصلهٔ نشانگر از ابتدای چیدمان
        target = offset - (10 if x < 0 else width - 10)
        first = 0
        while first < len(text) and measure(text[:first]) < target:
            first += 1
        inner.xview(first)
        inner.update_idletasks()

    def refresh():
        stop()
        if inner.focus_get() is inner:
            scroll_to_caret()
            blink()

    def schedule(_event=None):
        inner.after_idle(refresh)

    def move(step):
        index = inner.index("insert") + step
        inner.selection_clear()
        inner.icursor(max(0, min(index, len(inner.get()))))
        schedule()
        return "break"

    def click(event):
        inner.focus_set()

        def place_cursor():
            positions = range(len(inner.get()) + 1)
            inner.icursor(min(positions, key=lambda i: abs(caret_x(i) - event.x)))
            refresh()

        inner.selection_clear()
        inner.after_idle(place_cursor)
        return "break"

    for sequence in (
        "<FocusIn>",
        "<KeyPress>",
        "<KeyRelease>",
        "<<Paste>>",
        "<<Cut>>",
        "<Configure>",
    ):
        inner.bind(sequence, schedule, add="+")
    inner.bind("<FocusOut>", stop, add="+")
    inner.bind("<Destroy>", stop, add="+")
    # در متن فارسی، جهت چپ یعنی جلو رفتن
    inner.bind("<Left>", lambda _event: move(1))
    inner.bind("<Right>", lambda _event: move(-1))
    inner.bind("<Button-1>", click)
    inner.bind("<B1-Motion>", lambda _event: "break")
