"""نشانگر درست برای ورودی‌های فارسی (CTkEntry و tk.Entry)."""

import tkinter as tk


def enable_rtl_cursor(entry):
    """نشانگر درست برای متن فارسی."""

    inner = getattr(entry, "_entry", entry)
    inner.configure(insertwidth=0)

    caret = tk.Frame(inner, width=2)
    blink_job = None
    destroyed = False

    def exists(widget):
        try:
            return bool(widget.winfo_exists())
        except tk.TclError:
            return False

    def is_alive():
        return not destroyed and exists(inner)

    def measure(text):
        return int(inner.tk.call("font", "measure", inner.cget("font"), text))

    def left_edge():
        text = inner.get()
        inset = (
            int(inner.cget("borderwidth"))
            + int(inner.cget("highlightthickness"))
            + 1
        )

        if measure(text) <= inner.winfo_width() - 2 * inset:
            return inner.winfo_width() - inset - measure(text)

        return inset - measure(text[:inner.index("@0")])

    def caret_x(index):
        text = inner.get()

        if not text:
            return inner.winfo_width() - 3

        return left_edge() + measure(text) - measure(text[:index])

    def blink(visible=True):
        nonlocal blink_job

        blink_job = None

        if not is_alive():
            return

        try:
            if visible:
                x = max(
                    0,
                    min(caret_x(inner.index("insert")), inner.winfo_width() - 2),
                )
                caret.configure(bg=inner.cget("fg"))
                caret.place(x=x, rely=0.1, relheight=0.8)
            else:
                if exists(caret):
                    caret.place_forget()

            if is_alive():
                blink_job = inner.after(500, blink, not visible)

        except tk.TclError:
            stop()

    def stop(_event=None):
        nonlocal blink_job

        if blink_job is not None:
            try:
                if is_alive():
                    inner.after_cancel(blink_job)
            except tk.TclError:
                pass

            blink_job = None

        if exists(caret):
            try:
                caret.place_forget()
            except tk.TclError:
                pass

    def on_destroy(event):
        nonlocal destroyed

        if event.widget is inner:
            destroyed = True
            stop()

    def scroll_to_caret():
        if not is_alive():
            return

        text = inner.get()
        x = caret_x(inner.index("insert"))
        width = inner.winfo_width()

        if not text or 0 <= x <= width - 2:
            return

        offset = x - left_edge()
        target = offset - (10 if x < 0 else width - 10)

        first = 0
        while first < len(text) and measure(text[:first]) < target:
            first += 1

        inner.xview(first)
        inner.update_idletasks()

    def refresh():
        if not is_alive():
            return

        stop()

        inner.configure(insertwidth=0, insertbackground=inner.cget("bg"))

        if inner.focus_get() is inner:
            scroll_to_caret()
            blink()

    def schedule(_event=None):
        if is_alive():
            try:
                inner.after_idle(refresh)
            except tk.TclError:
                pass

    def move(step):
        if not is_alive():
            return "break"

        index = inner.index("insert") + step
        inner.selection_clear()
        inner.icursor(max(0, min(index, len(inner.get()))))
        schedule()

        return "break"

    def click(event):
        if not is_alive():
            return "break"

        inner.focus_set()

        def place_cursor():
            if not is_alive():
                return

            try:
                positions = range(len(inner.get()) + 1)
                inner.icursor(
                    min(positions, key=lambda i: abs(caret_x(i) - event.x))
                )
                refresh()
            except tk.TclError:
                pass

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
    inner.bind("<Destroy>", on_destroy, add="+")

    # در متن فارسی، جهت چپ یعنی جلو رفتن
    inner.bind("<Left>", lambda _event: move(1))
    inner.bind("<Right>", lambda _event: move(-1))
    inner.bind("<Button-1>", click)
    inner.bind("<B1-Motion>", lambda _event: "break")