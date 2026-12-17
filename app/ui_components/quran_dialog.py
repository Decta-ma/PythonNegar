
import customtkinter as ctk
from tkinter import messagebox

import win32gui

from .. import theme
from ..quran_service import get_surahs, get_ayahs


def show_quran_dialog(parent):
    # ذخیره محل نشانگر در Word
    try:
        doc = parent.engine.ensure_ready()
        saved_range = parent.engine.word.Selection.Range.Duplicate
        document_path = doc.FullName

    except Exception as error:
        messagebox.showerror(
            "خطای اتصال به Word",
            str(error),
            parent=parent,
        )
        return

    window = ctk.CTkToplevel(parent)
    window.title("درج قرآن مجید")
    window.geometry("520x620")
    window.resizable(False, False)
    window.configure(fg_color=theme.GRAY_LIGHT)
    window.transient(parent)
    window.grab_set()

    # قرارگیری در مرکز Word
    parent.update_idletasks()
    window.update_idletasks()

    width = 520
    height = 620

    try:
        word_hwnd = parent.word_hwnd

        if not word_hwnd or not win32gui.IsWindow(word_hwnd):
            raise RuntimeError("پنجره Word در دسترس نیست.")

        left, top, right, bottom = win32gui.GetWindowRect(word_hwnd)

        x = left + ((right - left) - width) // 2
        y = top + ((bottom - top) - height) // 2

    except Exception:
        x = parent.winfo_rootx() + (
            parent.winfo_width() - width
        ) // 2

        y = parent.winfo_rooty() + (
            parent.winfo_height() - height
        ) // 2

    window.geometry(f"{width}x{height}+{x}+{y}")

    # عنوان
    ctk.CTkLabel(
        window,
        text="درج قرآن مجید",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=22,
            weight="bold",
        ),
        text_color=theme.TEXT_LIGHT,
    ).pack(
        anchor="e",
        padx=25,
        pady=(25, 5),
    )

    ctk.CTkLabel(
        window,
        text="سوره و آیه موردنظر خود را انتخاب کنید.",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=11,
        ),
        text_color=theme.MUTED_LIGHT,
    ).pack(
        anchor="e",
        padx=25,
        pady=(0, 22),
    )

    # دریافت سوره‌ها
    try:
        surahs = get_surahs()

    except Exception as error:
        window.destroy()

        messagebox.showerror(
            "خطا در دریافت سوره‌ها",
            str(error),
            parent=parent,
        )
        return

    if not surahs:
        window.destroy()

        messagebox.showwarning(
            "اطلاعات",
            "هیچ سوره‌ای پیدا نشد.",
            parent=parent,
        )
        return

    # عنوان سوره
    ctk.CTkLabel(
        window,
        text="انتخاب سوره",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=12,
            weight="bold",
        ),
        text_color=theme.TEXT_LIGHT,
    ).pack(
        anchor="e",
        padx=25,
        pady=(0, 8),
    )

    # متغیرهای منوی کشویی
    selected_surah = ctk.StringVar(value=surahs[0])
    dropdown_open = False
    dropdown_height = 0
    dropdown_target = 0
    dropdown_after = None

    # دکمه انتخاب سوره
    surah_button = ctk.CTkButton(
        window,
        text=f"{surahs[0]}     ▾",
        height=42,
        corner_radius=10,
        fg_color=theme.WHITE,
        hover_color=theme.PRIMARY_LIGHT,
        text_color=theme.TEXT_LIGHT,
        border_width=1,
        border_color=theme.BORDER,
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=12,
        ),
        anchor="e",
    )

    surah_button.pack(
        fill="x",
        padx=25,
    )

    # منوی کشویی اسکرول‌دار
    dropdown_frame = ctk.CTkScrollableFrame(
        window,
        width=470,
        height=180,
        fg_color=theme.WHITE,
        corner_radius=12,
        border_width=1,
        border_color=theme.BORDER,
        scrollbar_button_color=theme.PRIMARY,
        scrollbar_button_hover_color=theme.PRIMARY_HOVER,
    )

    dropdown_frame.place_forget()

    # عنوان آیات
    ctk.CTkLabel(
        window,
        text="آیات سوره",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=12,
            weight="bold",
        ),
        text_color=theme.TEXT_LIGHT,
    ).pack(
        anchor="e",
        padx=25,
        pady=(20, 8),
    )

    # محفظه آیات
    ayah_frame = ctk.CTkScrollableFrame(
        window,
        fg_color=theme.WHITE,
        corner_radius=10,
        border_width=1,
        border_color=theme.BORDER,
    )

    ayah_frame.pack(
        fill="both",
        expand=True,
        padx=25,
        pady=(0, 10),
    )

    selected_index = ctk.IntVar(value=-1)
    current_ayahs = []

    status_label = ctk.CTkLabel(
        window,
        text="ابتدا یک آیه را انتخاب کنید.",
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=10,
        ),
        text_color=theme.MUTED_LIGHT,
    )

    status_label.pack(
        anchor="e",
        padx=25,
        pady=(0, 5),
    )

    def select_ayah(index):
        selected_index.set(index)

        status_label.configure(
            text="آیه انتخاب شد.",
            text_color=theme.SUCCESS,
        )

    def load_surah(surah_name):
        nonlocal current_ayahs

        for widget in ayah_frame.winfo_children():
            widget.destroy()

        current_ayahs = []
        selected_index.set(-1)

        try:
            current_ayahs = get_ayahs(surah_name)

        except Exception as error:
            messagebox.showerror(
                "خطا در دریافت آیات",
                str(error),
                parent=window,
            )
            return

        if not current_ayahs:
            ctk.CTkLabel(
                ayah_frame,
                text="آیه‌ای برای این سوره پیدا نشد.",
                font=ctk.CTkFont(
                    family="Vazirmatn",
                    size=11,
                ),
                text_color=theme.MUTED_LIGHT,
            ).pack(pady=20)

            status_label.configure(
                text="آیه‌ای برای انتخاب وجود ندارد.",
                text_color=theme.MUTED_LIGHT,
            )
            return

        for index, ayah in enumerate(current_ayahs):

            row = ctk.CTkFrame(
                ayah_frame,
                fg_color="transparent",
            )

            row.pack(
                fill="x",
                padx=10,
                pady=8,
            )

            radio = ctk.CTkRadioButton(
                row,
                text="",
                variable=selected_index,
                value=index,
                width=24,
                height=24,
                fg_color=theme.PRIMARY,
                hover_color=theme.PRIMARY_HOVER,
                border_color=theme.BORDER,
                radiobutton_width=18,
                radiobutton_height=18,
                command=lambda i=index: select_ayah(i),
            )

            radio.pack(
                side="right",
                padx=(5, 8),
                pady=3,
            )

            number_text = (
                "بسم‌الله"
                if ayah["number"] == 0
                else f"آیه {ayah['number']}"
            )

            label = ctk.CTkLabel(
                row,
                text=f"{number_text} - {ayah['text']}",
                font=ctk.CTkFont(
                    family="Vazirmatn",
                    size=13,
                ),
                text_color=theme.TEXT_LIGHT,
                wraplength=400,
                justify="right",
                anchor="e",
            )

            label.pack(
                side="right",
                fill="x",
                expand=True,
                padx=(5, 0),
            )

            label.bind(
                "<Button-1>",
                lambda event, i=index: select_ayah(i),
            )

            if index < len(current_ayahs) - 1:
                ctk.CTkFrame(
                    ayah_frame,
                    height=1,
                    fg_color=theme.BORDER,
                ).pack(
                    fill="x",
                    padx=10,
                )

        status_label.configure(
            text=f"{len(current_ayahs)} آیه پیدا شد.",
            text_color=theme.MUTED_LIGHT,
        )

    # انیمیشن منوی کشویی
    def animate_dropdown():
        nonlocal dropdown_height, dropdown_after

        dropdown_after = None

        if not window.winfo_exists():
            return

        difference = dropdown_target - dropdown_height

        if abs(difference) <= 4:
            dropdown_height = dropdown_target
        else:
            dropdown_height += int(difference * 0.35)

        if dropdown_height > 0:
            dropdown_frame.place(
                x=25,
                y=surah_button.winfo_y() + surah_button.winfo_height() + 5,
            )

            dropdown_frame.configure(
                height=max(1, dropdown_height),
            )

            dropdown_frame.lift()

        else:
            dropdown_frame.place_forget()

        if dropdown_height != dropdown_target:
            dropdown_after = window.after(
                12,
                animate_dropdown,
            )
            
    def toggle_dropdown():
        nonlocal dropdown_open, dropdown_target

        dropdown_open = not dropdown_open

        if dropdown_open:
            dropdown_target = 180
            surah_button.configure(
                text=f"{selected_surah.get()}     ▴",
            )
        else:
            dropdown_target = 0
            surah_button.configure(
                text=f"{selected_surah.get()}     ▾",
            )

        if dropdown_after is None:
            animate_dropdown()

    def choose_surah(surah_name):
        nonlocal dropdown_open, dropdown_target

        selected_surah.set(surah_name)

        surah_button.configure(
            text=f"{surah_name}     ▾",
        )

        dropdown_open = False
        dropdown_target = 0

        if dropdown_after is None:
            animate_dropdown()

        load_surah(surah_name)

    # ساخت گزینه‌های سوره
    for surah in surahs:

        is_selected = surah == selected_surah.get()

        item = ctk.CTkButton(
            dropdown_frame,
            text=surah,
            height=34,
            corner_radius=7,
            fg_color=(
                theme.PRIMARY_LIGHT
                if is_selected
                else "transparent"
            ),
            hover_color=theme.PRIMARY_LIGHT,
            text_color=(
                theme.PRIMARY
                if is_selected
                else theme.TEXT_LIGHT
            ),
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=11,
                weight="bold" if is_selected else "normal",
            ),
            anchor="e",
            command=lambda s=surah: choose_surah(s),
        )

        item.pack(
            fill="x",
            padx=5,
            pady=2,
        )

    surah_button.configure(
        command=toggle_dropdown,
    )

    # بستن منو با کلیک بیرون از آن
    def close_dropdown_on_outside(event):
        nonlocal dropdown_open, dropdown_target

        if not dropdown_open:
            return

        widget = event.widget

        while widget is not None:
            if widget in (surah_button, dropdown_frame):
                return

            try:
                widget = widget.master
            except AttributeError:
                break

        dropdown_open = False
        dropdown_target = 0

        surah_button.configure(
            text=f"{selected_surah.get()}     ▾",
        )

        if dropdown_after is None:
            animate_dropdown()

    window.bind(
        "<Button-1>",
        close_dropdown_on_outside,
        add="+",
    )

    def insert_ayah():
        index = selected_index.get()

        if index < 0 or index >= len(current_ayahs):
            messagebox.showwarning(
                "انتخاب آیه",
                "لطفاً ابتدا یک آیه انتخاب کنید.",
                parent=window,
            )
            return

        ayah_text = current_ayahs[index]["text"]

        try:
            active_doc = parent.engine.ensure_ready()

            if active_doc.FullName != document_path:
                raise RuntimeError(
                    "سند فعال Word تغییر کرده است. "
                    "پنجره را ببندید و دوباره باز کنید."
                )

            # درج متن آیه
            saved_range.Text = ayah_text

            # راست‌چین کردن پاراگراف
            saved_range.ParagraphFormat.Alignment = 2

            # انتقال نشانگر به انتهای متن
            saved_range.Collapse(0)
            saved_range.Select()

            window.destroy()

        except Exception as error:
            messagebox.showerror(
                "خطا در درج آیه",
                str(error),
                parent=window,
            )

    # دکمه درج
    insert_button = ctk.CTkButton(
        window,
        text="درج آیه",
        height=44,
        corner_radius=9,
        fg_color=theme.PRIMARY,
        hover_color=theme.PRIMARY_HOVER,
        text_color=theme.WHITE,
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=12,
            weight="bold",
        ),
        command=insert_ayah,
    )

    insert_button.pack(
        fill="x",
        padx=25,
        pady=(5, 22),
    )

    # بارگذاری اولین سوره
    load_surah(surahs[0])
