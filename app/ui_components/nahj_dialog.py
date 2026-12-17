
import customtkinter as ctk
from tkinter import messagebox
import textwrap

import win32gui

from .. import theme
from ..nahj_service import iter_items


BATCH_SIZE = 20


def show_nahj_dialog(parent):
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
    window.title("درج نهج‌البلاغه")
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
        text="درج نهج‌البلاغه",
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
        text="نوع متن و عبارت موردنظر خود را انتخاب کنید.",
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

    # انتخاب نوع متن
    ctk.CTkLabel(
        window,
        text="نوع متن",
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

    categories = ["خطبه‌ها", "حکمت‌ها", "نامه‌ها"]
    selected_category = ctk.StringVar(value=categories[0])

    category_menu = ctk.CTkOptionMenu(
        window,
        values=categories,
        variable=selected_category,
        height=42,
        corner_radius=10,
        fg_color=theme.WHITE,
        button_color=theme.PRIMARY,
        button_hover_color=theme.PRIMARY_HOVER,
        dropdown_fg_color=theme.WHITE,
        dropdown_hover_color=theme.PRIMARY_LIGHT,
        text_color=theme.TEXT_LIGHT,
        font=ctk.CTkFont(
            family="Vazirmatn",
            size=12,
        ),
        dropdown_font=ctk.CTkFont(
            family="Vazirmatn",
            size=11,
        ),
    )

    category_menu.pack(
        fill="x",
        padx=25,
    )

    # عنوان فهرست
    ctk.CTkLabel(
        window,
        text="فهرست مطالب",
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

    # محفظه مطالب
    item_frame = ctk.CTkScrollableFrame(
        window,
        fg_color=theme.WHITE,
        corner_radius=10,
        border_width=1,
        border_color=theme.BORDER,
        scrollbar_button_color=theme.PRIMARY,
        scrollbar_button_hover_color=theme.PRIMARY_HOVER,
    )

    item_frame.pack(
        fill="both",
        expand=True,
        padx=25,
        pady=(0, 10),
    )

    selected_index = ctk.IntVar(value=-1)

    # اطلاعات بارگذاری
    current_items = []
    items_iterator = None
    loading_id = 0
    is_loading = False
    has_more = False

    def select_item(index):
        selected_index.set(index)

    def clear_items():
        for widget in item_frame.winfo_children():
            widget.destroy()

    def show_loader():
        loader_frame = ctk.CTkFrame(
            item_frame,
            fg_color="transparent",
        )

        loader_frame.pack(
            fill="x",
            pady=15,
        )

        progress = ctk.CTkProgressBar(
            loader_frame,
            width=160,
            height=5,
            mode="indeterminate",
            progress_color=theme.PRIMARY,
        )

        progress.pack(pady=8)
        progress.start()

        return loader_frame, progress

    def show_item(index, item):
        row = ctk.CTkFrame(
            item_frame,
            fg_color="transparent",
        )

        row.pack(
            fill="x",
            padx=10,
            pady=10,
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
            command=lambda i=index: select_item(i),
        )

        radio.pack(
            side="right",
            padx=(5, 8),
            pady=3,
        )

        content_frame = ctk.CTkFrame(
            row,
            fg_color="transparent",
        )

        content_frame.pack(
            side="right",
            fill="x",
            expand=True,
        )

        caption = item["caption"] or selected_category.get()

        title_label = ctk.CTkLabel(
            content_frame,
            text=f"{item['number']} - {caption}",
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=12,
                weight="bold",
            ),
            text_color=theme.PRIMARY,
            justify="right",
            anchor="e",
            wraplength=390,
        )

        title_label.pack(
            fill="x",
            anchor="e",
            pady=(0, 8),
        )

        # نمایش حداکثر سه خط از متن
        full_text = item["text"].replace("\n", " ").strip()

        lines = textwrap.wrap(
            full_text,
            width=55,
            break_long_words=False,
            break_on_hyphens=False,
        )

        preview_text = "\n".join(lines[:3])

        if len(lines) > 3:
            preview_text += " ..."

        text_label = ctk.CTkLabel(
            content_frame,
            text=preview_text,
            font=ctk.CTkFont(
                family="Vazirmatn",
                size=12,
            ),
            text_color=theme.TEXT_LIGHT,
            wraplength=390,
            justify="right",
            anchor="e",
        )

        text_label.pack(
            fill="x",
            anchor="e",
        )

        for widget in (
            row,
            content_frame,
            title_label,
            text_label,
        ):
            widget.bind(
                "<Button-1>",
                lambda event, i=index: select_item(i),
            )

        ctk.CTkFrame(
            item_frame,
            height=1,
            fg_color=theme.BORDER,
        ).pack(
            fill="x",
            padx=10,
            pady=(5, 5),
        )

    def load_more(batch_size=BATCH_SIZE):
        nonlocal is_loading, has_more

        if is_loading or not has_more or items_iterator is None:
            return

        is_loading = True

        loader_frame, progress = show_loader()

        def process_batch():
            nonlocal is_loading, has_more

            if not window.winfo_exists():
                return

            loaded_count = 0

            try:
                while loaded_count < batch_size:
                    item = next(items_iterator)

                    current_items.append(item)

                    index = len(current_items) - 1
                    show_item(index, item)

                    loaded_count += 1

            except StopIteration:
                has_more = False

            except Exception as error:
                has_more = False

                progress.stop()
                loader_frame.destroy()
                is_loading = False

                messagebox.showerror(
                    "خطا در دریافت اطلاعات",
                    str(error),
                    parent=window,
                )
                return

            progress.stop()
            loader_frame.destroy()

            is_loading = False

            # بررسی نیاز به بارگذاری دسته بعدی
            window.after(100, check_scroll)

        window.after(100, process_batch)

    def check_scroll():
        if not window.winfo_exists():
            return

        if is_loading or not has_more:
            return

        try:
            canvas = item_frame._parent_canvas
            position = canvas.yview()

            if position[1] >= 0.85:
                load_more()

        except Exception:
            pass

    def load_items(category):
        nonlocal current_items
        nonlocal items_iterator
        nonlocal loading_id
        nonlocal has_more
        nonlocal is_loading

        loading_id += 1
        current_loading_id = loading_id

        current_items = []
        items_iterator = None
        has_more = False
        is_loading = False

        selected_index.set(-1)

        clear_items()

        loader_frame, progress = show_loader()

        def start_loading():
            nonlocal items_iterator, has_more

            if not window.winfo_exists():
                return

            if current_loading_id != loading_id:
                return

            try:
                items_iterator = iter(iter_items(category))

                first_item = next(items_iterator, None)

                if first_item is None:
                    progress.stop()
                    loader_frame.destroy()

                    return

                # اولین مورد
                current_items.append(first_item)
                show_item(0, first_item)

                has_more = True

                progress.stop()
                loader_frame.destroy()

                # ۱۹ مورد دیگر؛ مجموعاً ۲۰ مورد
                load_more(BATCH_SIZE - 1)

            except Exception as error:
                progress.stop()
                loader_frame.destroy()

                messagebox.showerror(
                    "خطا در دریافت اطلاعات",
                    str(error),
                    parent=window,
                )

        window.after(100, start_loading)

    # بررسی اسکرول با چرخ ماوس
    canvas = item_frame._parent_canvas

    def on_mousewheel(event):
        window.after(100, check_scroll)

    canvas.bind(
        "<MouseWheel>",
        on_mousewheel,
        add="+",
    )

    # بررسی اسکرول با نوار کناری
    scrollbar = item_frame._scrollbar

    def scroll_and_check(*args):
        canvas.yview(*args)
        window.after(100, check_scroll)

    scrollbar.configure(command=scroll_and_check)

    # درج متن کامل
    def insert_item():
        index = selected_index.get()

        if index < 0 or index >= len(current_items):
            messagebox.showwarning(
                "انتخاب متن",
                "لطفاً ابتدا یک مورد انتخاب کنید.",
                parent=window,
            )
            return

        # متن کامل از CSV
        text = current_items[index]["text"]

        try:
            active_doc = parent.engine.ensure_ready()

            if active_doc.FullName != document_path:
                raise RuntimeError(
                    "سند فعال Word تغییر کرده است. "
                    "پنجره را ببندید و دوباره باز کنید."
                )

            saved_range.Text = text
            saved_range.ParagraphFormat.Alignment = 2

            saved_range.Collapse(0)
            saved_range.Select()

            window.destroy()

        except Exception as error:
            messagebox.showerror(
                "خطا در درج متن",
                str(error),
                parent=window,
            )

    # دکمه درج
    insert_button = ctk.CTkButton(
        window,
        text="درج متن",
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
        command=insert_item,
    )

    insert_button.pack(
        fill="x",
        padx=25,
        pady=(5, 22),
    )

    # تغییر دسته
    category_menu.configure(
        command=load_items,
    )

    # بارگذاری اولیه
    load_items(categories[0])
