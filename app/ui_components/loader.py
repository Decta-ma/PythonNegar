"""لودر مشترک صفحات PythonNegar."""

import tkinter as tk
import customtkinter as ctk


class PageLoader:

    def __init__(self, parent, theme):
        self.parent = parent
        self.theme = theme

        self.visible = False
        self.angle = 0
        self.after_id = None

        # لایه پوشاننده محتوای صفحه
        self.frame = ctk.CTkFrame(
            parent,
            fg_color=theme.WHITE,
            corner_radius=0,
        )

        # قاب داخلی برای قرارگیری در مرکز
        self.center_frame = ctk.CTkFrame(
            self.frame,
            fg_color="transparent",
            corner_radius=0,
        )

        self.center_frame.place(
            relx=0.5,
            rely=0.5,
            anchor="center",
        )

        # نشانگر چرخشی
        self.canvas = tk.Canvas(
            self.center_frame,
            width=48,
            height=48,
            bg=theme.WHITE,
            highlightthickness=0,
            bd=0,
        )

        self.canvas.pack(
            pady=(0, 12),
        )

        self.arc = self.canvas.create_arc(
            7,
            7,
            41,
            41,
            start=35,
            extent=285,
            style="arc",
            outline=theme.PRIMARY,
            width=3,
        )

        # متن زیر نشانگر
        self.label = ctk.CTkLabel(
            self.center_frame,
            text="لطفاً کمی صبر کنید...",
            font=ctk.CTkFont(
                family=theme.FONT_FAMILY,
                size=12,
            ),
            text_color=theme.MUTED_LIGHT,
        )

        self.label.pack()

    def show(
        self,
        container,
        message="لطفاً کمی صبر کنید...",
    ):
        """نمایش لودر در مرکز محتوای صفحه."""

        self.label.configure(
            text=message,
        )

        if self.visible:
            return

        self.visible = True

        self.parent.update_idletasks()

        self.frame.place(
            in_=container,
            relx=0,
            rely=0,
            relwidth=1,
            relheight=1,
        )

        self.frame.lift()

        self._animate()

    def _animate(self):
        """چرخش نشانگر."""

        if not self.visible:
            return

        self.angle = (
            self.angle + 12
        ) % 360

        try:
            self.canvas.itemconfigure(
                self.arc,
                start=self.angle,
            )

            self.after_id = self.parent.after(
                35,
                self._animate,
            )

        except tk.TclError:
            self.after_id = None

    def hide(self):
        """مخفی کردن لودر."""

        self.visible = False

        if self.after_id is not None:
            try:
                self.parent.after_cancel(
                    self.after_id,
                )
            except tk.TclError:
                pass

            self.after_id = None

        try:
            self.frame.place_forget()
        except tk.TclError:
            pass

    def destroy(self):
        self.hide()

        try:
            self.frame.destroy()
        except tk.TclError:
            pass