"""مرحله پنجم ساخت سند: تأیید اطلاعات."""

import customtkinter as ctk

from .base_step import BaseStep
from .... import theme


class ConfirmationStep(BaseStep):
    """نمایش خلاصه اطلاعات برای تأیید نهایی کاربر."""

    def build(self):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=0)

        # بخش نمایش اطلاعات
        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color=theme.PRIMARY,
            scrollbar_button_hover_color=theme.PRIMARY_HOVER,
        )
        self.scroll_frame.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=10,
            pady=(5, 8),
        )

        self.scroll_frame.grid_columnconfigure((0, 1), weight=1)

        # کارت‌های اطلاعات
        self._build_section(
            self.scroll_frame,
            "مشخصات سند",
            [
                ("نام سند", "document_name"),
                ("قالب بسم‌الله", "bismillah_template"),
                ("قالب سند", "document_template"),
                ("نوع سند", "document_type"),
            ],
            0,
        )

        self._build_section(
            self.scroll_frame,
            "مشخصات تحصیلی",
            [
                ("دانشگاه", "university"),
                ("دانشکده", "faculty"),
                ("گروه آموزشی", "department"),
                ("مقطع تحصیلی", "education_level"),
                ("رشته فارسی", "major"),
                ("رشته انگلیسی", "major_english"),
                ("گرایش فارسی", "specialization"),
                ("گرایش انگلیسی", "specialization_english"),
            ],
            1,
        )

        self._build_section(
            self.scroll_frame,
            "مشخصات تحقیق درسی",
            [
                ("درس", "course"),
                ("عنوان فارسی", "title"),
                ("عنوان انگلیسی", "title_english"),
                ("نام نگارنده فارسی", "author_name"),
                ("نام نگارنده انگلیسی", "author_name_english"),
                ("نام استاد فارسی", "instructor"),
                ("نام استاد انگلیسی", "instructor_english"),
                ("تاریخ ارائه فارسی", "presentation_date"),
                ("تاریخ ارائه انگلیسی", "presentation_date_english"),
            ],
            2,
        )

        # بخش پایینی؛ خارج از کارت‌های اطلاعات
        self.bottom_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )
        self.bottom_frame.grid(
            row=1,
            column=0,
            sticky="ew",
            padx=15,
            pady=(0, 8),
        )

        self.bottom_frame.grid_columnconfigure(0, weight=1)

        self.confirmation_checkbox = ctk.CTkCheckBox(
            self.bottom_frame,
            text="اطلاعات واردشده را بررسی و تأیید می‌کنم.",
            variable=self.wizard.confirmation_accepted,
            font=(theme.FONT_FAMILY, 12),
            text_color=theme.TEXT_LIGHT,
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            command=self._update_next_button,
        )
        self.confirmation_checkbox.grid(
            row=0,
            column=0,
            sticky="e",
            pady=(3, 6),
        )

        self.guide_label = ctk.CTkLabel(
            self.bottom_frame,
            text="مشاهده شیوه‌نامه نگارش",
            font=(theme.FONT_FAMILY, 11),
            text_color=theme.PRIMARY,
            cursor="hand2",
        )
        self.guide_label.grid(
            row=1,
            column=0,
            sticky="e",
            pady=(0, 2),
        )

        self._update_next_button()

        # --------------------------------------------------
        # ساخت کارت اطلاعات
        # --------------------------------------------------

    def _build_section(
        self,
        parent,
        title,
        items,
        row,
        column=0,
        columnspan=2,
    ):

        section = ctk.CTkFrame(
            parent,
            fg_color=theme.WHITE,
            corner_radius=12,
            border_width=1,
            border_color=theme.CARD_BORDER,
        )

        section.grid(
            row=row,
            column=column,
            columnspan=columnspan,
            sticky="ew",
            pady=(0, 12),
        )

        section.grid_columnconfigure((0, 1), weight=1)

        # عنوان کارت
        heading = ctk.CTkLabel(
            section,
            text=title,
            font=(theme.FONT_FAMILY, 13, "bold"),
            text_color=theme.PRIMARY,
            anchor="e",
        )
        heading.grid(
            row=0,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=15,
            pady=(13, 10),
        )

        # جداکننده عنوان
        separator = ctk.CTkFrame(
            section,
            height=1,
            fg_color=theme.BORDER,
        )
        separator.grid(
            row=1,
            column=0,
            columnspan=2,
            sticky="ew",
            padx=15,
            pady=(0, 10),
        )

        # نمایش اطلاعات
        for index, (label, variable_name) in enumerate(items):

            current_row = 2 + index // 2
            current_column = 1 - (index % 2)

            variable = getattr(self.wizard, variable_name)
            value = variable.get().strip()

            # مقادیر خالی
            if not value:
                value = "—"

            item_frame = ctk.CTkFrame(
                section,
                fg_color="transparent",
            )
            item_frame.grid(
                row=current_row,
                column=current_column,
                sticky="ew",
                padx=15,
                pady=(0, 12),
            )

            item_frame.grid_columnconfigure(0, weight=1)

            label_widget = ctk.CTkLabel(
                item_frame,
                text=label,
                font=(theme.FONT_FAMILY, 10),
                text_color=theme.MUTED_LIGHT,
                anchor="e",
                justify="right",
            )
            label_widget.grid(
                row=0,
                column=0,
                sticky="ew",
            )

            value_widget = ctk.CTkLabel(
                item_frame,
                text=value,
                font=(theme.FONT_FAMILY, 12, "bold"),
                text_color=theme.TEXT_LIGHT,
                anchor="e",
                justify="right",
                wraplength=260,
            )
            value_widget.grid(
                row=1,
                column=0,
                sticky="ew",
                pady=(4, 0),
            )

    # --------------------------------------------------
    # وضعیت تأیید
    # --------------------------------------------------

    def _update_next_button(self):

        accepted = self.wizard.confirmation_accepted.get()

        self.wizard.next_button.configure(state="normal" if accepted else "disabled")
