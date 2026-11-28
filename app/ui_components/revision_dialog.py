
"""پنجره بررسی و تأیید پیشنهادهای ویراستاری."""

import customtkinter as ctk


class RevisionDialog:
    """نمایش اصلاحات پیشنهادی و دریافت تصمیم کاربر."""

    def __init__(self, parent):
        self.parent = parent
        self.choice = None

        self.window = ctk.CTkToplevel(parent)
        self.window.title("بررسی پیشنهادهای ویراستاری")
        self.window.geometry("540x300")
        self.window.resizable(False, False)

        self.window.transient(parent)
        self.window.protocol(
            "WM_DELETE_WINDOW",
            self._reject_all,
        )

        self._choice_var = ctk.StringVar(value="")

        self._build_ui()

        self.window.withdraw()

    def _build_ui(self):
        """ساخت اجزای پنجره."""

        main = ctk.CTkFrame(
            self.window,
            corner_radius=12,
        )
        main.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=18,
        )

        self.title_label = ctk.CTkLabel(
            main,
            text="پیشنهاد اصلاح متن",
            font=ctk.CTkFont(
                size=18,
                weight="bold",
            ),
        )
        self.title_label.pack(pady=(15, 5))

        self.counter_label = ctk.CTkLabel(
            main,
            text="",
            text_color="gray",
        )
        self.counter_label.pack(pady=(0, 15))

        self.original_label = ctk.CTkLabel(
            main,
            text="",
            text_color="#EF4444",
            font=ctk.CTkFont(
                size=17,
                weight="bold",
            ),
            wraplength=450,
        )
        self.original_label.pack(pady=5)

        self.arrow_label = ctk.CTkLabel(
            main,
            text="↓",
            font=ctk.CTkFont(size=20),
        )
        self.arrow_label.pack()

        self.replacement_label = ctk.CTkLabel(
            main,
            text="",
            text_color="#22C55E",
            font=ctk.CTkFont(
                size=17,
                weight="bold",
            ),
            wraplength=450,
        )
        self.replacement_label.pack(pady=5)

        buttons = ctk.CTkFrame(
            main,
            fg_color="transparent",
        )
        buttons.pack(
            fill="x",
            padx=12,
            pady=(20, 12),
        )

        buttons.grid_columnconfigure(
            (0, 1, 2, 3),
            weight=1,
        )

        ctk.CTkButton(
            buttons,
            text="رد کلمه",
            fg_color="#991B1B",
            hover_color="#7F1D1D",
            command=self._reject_one,
        ).grid(
            row=0,
            column=0,
            padx=4,
            sticky="ew",
        )

        ctk.CTkButton(
            buttons,
            text="تأیید کلمه",
            fg_color="#15803D",
            hover_color="#166534",
            command=self._accept_one,
        ).grid(
            row=0,
            column=1,
            padx=4,
            sticky="ew",
        )

        ctk.CTkButton(
            buttons,
            text="رد همه",
            fg_color="#991B1B",
            hover_color="#7F1D1D",
            command=self._reject_all,
        ).grid(
            row=0,
            column=2,
            padx=4,
            sticky="ew",
        )

        ctk.CTkButton(
            buttons,
            text="تأیید همه",
            fg_color="#15803D",
            hover_color="#166534",
            command=self._accept_all,
        ).grid(
            row=0,
            column=3,
            padx=4,
            sticky="ew",
        )

    
    def ask(self, original, replacement, current, total):
        """نمایش یک پیشنهاد و انتظار برای تصمیم کاربر."""

        self.choice = None
        self._choice_var.set("")

        self.original_label.configure(
            text=f"متن فعلی: {original}",
        )

        self.replacement_label.configure(
            text=f"پیشنهاد: {replacement}",
        )

        self.counter_label.configure(
            text=f"پیشنهاد شماره {current}",
        )

        self.window.deiconify()
        self.window.lift()
        self.window.grab_set()

        self.window.wait_variable(self._choice_var)

        return self.choice


    def _set_choice(self, choice):
        self.choice = choice
        self._choice_var.set(choice)

    def _accept_one(self):
        self._set_choice("accept")

    def _reject_one(self):
        self._set_choice("reject")

    def _accept_all(self):
        self._set_choice("accept_all")

    def _reject_all(self):
        self._set_choice("reject_all")

    def close(self):
        """بستن پنجره."""

        try:
            self.window.grab_release()
        except Exception:
            pass

        try:
            self.window.destroy()
        except Exception:
            pass
