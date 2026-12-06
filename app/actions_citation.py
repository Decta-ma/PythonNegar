"""مدیریت منوی انتخاب سبک ارجاع‌دهی."""

import tkinter.messagebox as messagebox
import customtkinter as ctk
import traceback

from app.ui_components.citation_style_dropdown import CitationStyleDropdown

CITATION_STYLE_MENU = [
    ("APA", "APA"),
    ("Chicago Sixteenth Edition", "Chicago"),
    ("GB7714 2005", "GB7714"),
    ("GOST-Name Sort 2003", "GOST - Name Sort"),
    ("GOST-Title Sort 2008", "GOST - Title Sort"),
    ("Harvard-Anglia", "Harvard - Anglia"),
    ("IEEE 2006", "IEEE"),
    ("ISO 690 - First Element and Date 1987", "ISO 690 - First Element Date"),
    ("ISO 690 - Numerical Reference", "ISO 690 - Numerical Reference"),
    ("MLA Seventh Edition 2003", "MLA"),
    ("SIST02", "SISTO2"),
    ("Turabian Sixth Edition", "Turabian"),
]


class CitationActions:

    def citation_style_menu_action(self, anchor):
        """باز کردن منوی انتخاب سبک ارجاع‌دهی."""

        if (
            hasattr(self, "_citation_style_popup")
            and self._citation_style_popup
            and self._citation_style_popup.is_open
        ):
            self._citation_style_popup.close()
            return

        try:
            scale = ctk.ScalingTracker.get_window_scaling(self)
        except Exception:
            scale = 1.0

        try:
            self._citation_style_popup = CitationStyleDropdown(
                self,
                anchor,
                CITATION_STYLE_MENU,
                on_select=self._on_citation_style_select,
                scale=scale,
            )
            self._citation_style_popup.open()

        except Exception as error:
            traceback.print_exc()
            messagebox.showerror("خطا", f"باز کردن منو با مشکل مواجه شد:\n{error!r}")

    def _on_citation_style_select(self, selected_style):
        """اعمال سبک انتخاب‌شده در Word."""

        display_name, word_style = selected_style

        try:
            self.engine.set_bibliography_style(word_style)

            messagebox.showinfo(
                "سبک ارجاع‌دهی",
                f"سبک «{display_name}» با موفقیت انتخاب شد.",
                parent=self,
            )

        except Exception as error:
            messagebox.showerror(
                "خطا در تغییر سبک ارجاع‌دهی",
                str(error),
                parent=self,
            )
