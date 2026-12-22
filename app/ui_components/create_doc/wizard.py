"""Wizard ساخت سند جدید."""

import traceback
from .steps.step_6_generation import GenerationStep
from ...create_doc.document_generator import DocumentGenerator
from tkinter import messagebox
import customtkinter as ctk
import tkinter as tk
from ... import theme
from .steps.step_1_bismillah import (
    BismillahStep,
    BISMILLAH_TEMPLATES,
)
from .steps.step_2_document_info import (
    DocumentInfoStep,
    DOCUMENT_TEMPLATES,
    DOCUMENT_TYPES,
)
from .steps.step_3_academic_info import AcademicInfoStep
from .steps.step_4_research_info import ResearchInfoStep
from .steps.step_5_confirmation import ConfirmationStep

import win32gui

STEPS = [
    "بسم الله",
    "مشخصات سند",
    "مشخصات تحصیلی",
    "مشخصات صفحه خالی",
    "تاییدیه",
    "ساخت سند",
]


class CreateDocWizard(ctk.CTkToplevel):
    """پنجره چندمرحله‌ای ساخت سند جدید."""

    def generate_document(self):
        try:
            data = self.collect_document_data()

            # مسیر ساخت بر اساس دانشگاه انتخاب‌شده در فرم تعیین می‌شود،
            # نه بر اساس کارتی که ویزارد را باز کرده است.
            selected = str(data.get("university", "") or "")
            university_key = "azad" if selected.startswith("دانشگاه آزاد") else "yazd"

            if university_key == "azad":
                from ...docgen.azad_action import build_azad_test_document

                output_path, page_errors = build_azad_test_document(
                    self.app.engine, data
                )
            else:
                page_errors = []
                generator = DocumentGenerator(
                    engine=self.app.engine,
                )
                output_path = generator.generate(data)

        except Exception as error:
            traceback.print_exc()
            try:
                if self.winfo_exists():
                    messagebox.showerror(
                        "خطا در ساخت سند",
                        str(error),
                        parent=self,
                    )
            except tk.TclError:
                pass

            return

        try:
            message = "سند با موفقیت ساخته شد:\n\n{}".format(output_path)
            if page_errors:
                message += "\n\nصفحه‌های با خطا:\n" + "\n".join(
                    "{}: {}".format(page, text) for page, text in page_errors
                )
            messagebox.showinfo("ساخت سند", message, parent=self)
        except tk.TclError:
            pass

        self.close()

    def collect_document_data(self):
        """Collect all wizard values into a plain dictionary."""

        fields = [
            "bismillah_template",
            "bismillah_char",
            "document_name",
            "document_template",
            "document_type",
            # اطلاعات دانشگاه و دانشکده
            "university",
            "faculty",
            "faculty_custom",
            "faculty_custom_english",
            # اطلاعات گروه
            "department",
            "department_custom",
            "department_custom_english",
            # اطلاعات تحصیلی
            "education_level",
            "major",
            "major_english",
            "specialization",
            "specialization_english",
            "course",
            # اطلاعات تحقیق
            "title",
            "title_english",
            "author_name",
            "author_name_english",
            "instructor",
            "instructor_english",
            "consultant",
            "consultant_english",
            "presentation_date",
            "presentation_date_english",
        ]

        data = {field: getattr(self, field).get().strip() for field in fields}

        if self.university_key == "azad":
            # واحد دانشگاه آزاد (قالب فعلی: واحد یزد)
            data["branch"] = "یزد"
            data["branch_english"] = "Yazd"

        data["include_preface"] = self.include_preface.get()
        data["include_dedication"] = self.include_dedication.get()
        data["include_acknowledgment"] = self.include_acknowledgment.get()

        data["selected_optional_pages"] = [
            page_id
            for page_id, variable in self.optional_page_vars.items()
            if variable.get()
        ]

        return data

    def __init__(self, app, university_key="yazd"):
        super().__init__(app)

        # "yazd" = یزدنگار (پیش‌فرض قبلی)، "azad" = آزادنگار
        self.university_key = university_key

        self.optional_page_vars = {}
        self.include_preface = ctk.BooleanVar(value=False)
        self.include_dedication = ctk.BooleanVar(value=False)
        self.app = app
        self.current_step = 0
        self.current_step_frame = None
        self.faculty_custom = ctk.StringVar(value="")
        self.faculty_custom_english = ctk.StringVar(value="")

        self.department_custom = ctk.StringVar(value="")
        self.department_custom_english = ctk.StringVar(value="")

        # متغیرهای نگهداری اطلاعات مراحل
        self.bismillah_template = ctk.StringVar(value=BISMILLAH_TEMPLATES[0])

        self.bismillah_char = ctk.StringVar(value="R")

        self.document_name = ctk.StringVar()

        self.document_template = ctk.StringVar(value=DOCUMENT_TEMPLATES[0])

        self.document_type = ctk.StringVar(value=DOCUMENT_TYPES[0])

        self.confirmation_accepted = ctk.BooleanVar(value=False)

        self.include_acknowledgment = ctk.BooleanVar(value=False)

        self.title("ساخت سند جدید")
        self.geometry("750x550")
        self.minsize(650, 400)
        self.resizable(True, True)

        self.configure(fg_color=theme.WHITE)

        self.transient(app)
        self.protocol("WM_DELETE_WINDOW", self.close)

        # متغیرهای مشخصات تحصیلی
        self.university = ctk.StringVar(value="")
        self.faculty = ctk.StringVar(value="")
        self.department = ctk.StringVar(value="")
        self.education_level = ctk.StringVar(value="")

        self.major = ctk.StringVar(value="")
        self.major_english = ctk.StringVar(value="")

        self.specialization = ctk.StringVar(value="")
        self.specialization_english = ctk.StringVar(value="")

        self.course = ctk.StringVar(value="")

        self.title = ctk.StringVar(value="")
        self.title_english = ctk.StringVar(value="")

        self.author_name = ctk.StringVar(value="")
        self.author_name_english = ctk.StringVar(value="")

        self.instructor = ctk.StringVar(value="")
        self.instructor_english = ctk.StringVar(value="")

        self.consultant = ctk.StringVar(value="")
        self.consultant_english = ctk.StringVar(value="")

        self.presentation_date = ctk.StringVar(value="")
        self.presentation_date_english = ctk.StringVar(value="")

        self._build_ui()
        self._center_on_word()

        self.grab_set()
        self.focus_force()

    # --------------------------------------------------
    # رابط اصلی
    # --------------------------------------------------

    def _build_ui(self):

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        # هدر
        self.header = ctk.CTkFrame(
            self,
            fg_color="transparent",
            height=65,
        )
        self.header.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=30,
            pady=(10, 4),
        )
        self.header.grid_columnconfigure(0, weight=1)

        self.title_label = ctk.CTkLabel(
            self.header,
            text="ساخت سند جدید",
            font=(theme.FONT_FAMILY, 21, "bold"),
            text_color=theme.TEXT_LIGHT,
        )
        self.title_label.grid(
            row=0,
            column=0,
            sticky="e",
        )

        # بخش اصلی
        self.main_frame = ctk.CTkFrame(
            self,
            fg_color="transparent",
        )
        self.main_frame.grid(
            row=1,
            column=0,
            sticky="nsew",
            padx=20,
            pady=2,
        )

        self.main_frame.grid_columnconfigure(0, weight=1)
        self.main_frame.grid_rowconfigure(1, weight=1)

        self._build_progress()
        self._build_content()

        # فوتر
        self._build_footer()

        self._update_step()

    # --------------------------------------------------
    # نوار مراحل
    # --------------------------------------------------

    def _build_progress(self):

        self.progress_frame = ctk.CTkFrame(
            self.main_frame,
            fg_color="transparent",
        )
        self.progress_frame.grid(
            row=0,
            column=0,
            sticky="ew",
            pady=(3, 12),
        )

        self.progress_frame.grid_columnconfigure(
            tuple(range(len(STEPS))),
            weight=1,
        )

        self.step_widgets = []

        # نمایش مراحل از راست به چپ
        display_steps = list(reversed(STEPS))

        for index, step_name in enumerate(display_steps):

            step_index = len(STEPS) - 1 - index

            step_frame = ctk.CTkFrame(
                self.progress_frame,
                fg_color="transparent",
            )
            step_frame.grid(
                row=0,
                column=index,
                sticky="ew",
                padx=4,
            )

            circle = ctk.CTkLabel(
                step_frame,
                text=str(index + 1),
                width=30,
                height=30,
                corner_radius=17,
                font=(theme.FONT_FAMILY, 11, "bold"),
                fg_color=theme.GRAY,
                text_color=theme.MUTED_LIGHT,
            )
            circle.pack(pady=(0, 5))

            name = ctk.CTkLabel(
                step_frame,
                text=step_name,
                font=(theme.FONT_FAMILY, 10, "bold"),
                text_color=theme.MUTED_LIGHT,
            )
            name.pack()

            line = ctk.CTkFrame(
                step_frame,
                height=3,
                corner_radius=2,
                fg_color=theme.BORDER,
            )
            line.pack(fill="x", pady=(8, 0))

            self.step_widgets.append(
                {
                    "circle": circle,
                    "name": name,
                    "line": line,
                    "step_index": step_index,
                }
            )

    # --------------------------------------------------
    # محتوای مرحله
    # --------------------------------------------------

    def _build_content(self):

        self.content_frame = ctk.CTkFrame(
            self.main_frame,
            fg_color=theme.GRAY_LIGHT,
            corner_radius=16,
            border_width=1,
            border_color=theme.CARD_BORDER,
        )
        self.content_frame.grid(
            row=1,
            column=0,
            sticky="nsew",
            pady=(0, 15),
        )

        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)

        # محل نمایش اسکرول‌پذیر محتوای مراحل
        self.step_content = ctk.CTkScrollableFrame(
            self.content_frame,
            fg_color="transparent",
            corner_radius=0,
        )
        self.step_content.grid(
            row=0,
            column=0,
            sticky="nsew",
            padx=25,
            pady=25,
        )

        self.step_content.grid_columnconfigure(0, weight=1)

        # تغییر عنوان مرحله چهارم بر اساس نوع سند
        self.document_type.trace_add(
            "write",
            self._update_document_step_name,
        )

    # --------------------------------------------------
    # دکمه‌های پایین
    # --------------------------------------------------

    def _build_footer(self):

        self.footer = ctk.CTkFrame(
            self,
            fg_color="transparent",
            height=65,
        )
        self.footer.grid(
            row=2,
            column=0,
            sticky="ew",
            padx=30,
            pady=(2, 8),
        )

        self.footer.grid_columnconfigure(0, weight=1)

        # دکمه مرحله قبل
        self.previous_button = ctk.CTkButton(
            self.footer,
            text="مرحله قبل",
            width=130,
            height=42,
            font=(theme.FONT_FAMILY, 13),
            fg_color=theme.GRAY,
            hover_color=theme.BORDER,
            text_color=theme.TEXT_LIGHT,
            command=self.previous_step,
        )
        self.previous_button.grid(
            row=0,
            column=1,
            padx=6,
        )

        # دکمه مرحله بعد / ساخت سند
        self.next_button = ctk.CTkButton(
            self.footer,
            text="مرحله بعد",
            width=130,
            height=42,
            font=(theme.FONT_FAMILY, 13, "bold"),
            fg_color=theme.PRIMARY,
            hover_color=theme.PRIMARY_HOVER,
            text_color=theme.WHITE,
            command=self.next_step,
        )
        self.next_button.grid(
            row=0,
            column=2,
            padx=6,
        )

        # نوار وضعیت ساخت سند
        self.generation_status = ctk.CTkFrame(
            self.footer,
            fg_color=theme.GRAY_LIGHT,
            corner_radius=10,
            border_width=1,
            border_color=theme.BORDER,
            height=48,
        )

        self.generation_status.grid_columnconfigure(
            0,
            weight=1,
        )

        self.generation_status_label = ctk.CTkLabel(
            self.generation_status,
            text="در حال آماده‌سازی...",
            font=(theme.FONT_FAMILY, 12, "bold"),
            text_color=theme.PRIMARY,
            anchor="e",
        )
        self.generation_status_label.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=15,
            pady=10,
        )

        self.generation_status.grid_remove()

        # اول با موقعیت دلخواه grid می‌شود؛ بعد پنهان (گزینه‌ها یادش می‌ماند)
        self.generation_status.grid(
            row=0,
            column=0,
            sticky="ew",
            padx=(0, 6),
        )
        self.generation_status.grid_remove()

    # --------------------------------------------------
    # بروزرسانی مرحله فعلی
    # --------------------------------------------------

    def _update_step(self):

        # بروزرسانی نوار مراحل
        for widgets in self.step_widgets:

            index = widgets["step_index"]

            if index < self.current_step:
                # مراحل تکمیل‌شده
                widgets["circle"].configure(
                    text="✓",
                    fg_color=theme.SUCCESS,
                    text_color=theme.WHITE,
                )

                widgets["name"].configure(
                    text_color=theme.SUCCESS,
                )

                widgets["line"].configure(
                    fg_color=theme.SUCCESS,
                )

            elif index == self.current_step:
                # مرحله فعلی
                widgets["circle"].configure(
                    text=str(index + 1),
                    fg_color=theme.PRIMARY,
                    text_color=theme.WHITE,
                )

                widgets["name"].configure(
                    text_color=theme.PRIMARY,
                )

                widgets["line"].configure(
                    fg_color=theme.PRIMARY,
                )

            else:
                # مراحل باقی‌مانده
                widgets["circle"].configure(
                    text=str(index + 1),
                    fg_color=theme.GRAY,
                    text_color=theme.MUTED_LIGHT,
                )

                widgets["name"].configure(
                    text_color=theme.MUTED_LIGHT,
                )

                widgets["line"].configure(
                    fg_color=theme.BORDER,
                )

        # وضعیت دکمه مرحله قبل
        self.previous_button.configure(
            state="normal" if self.current_step > 0 else "disabled"
        )

        # وضعیت دکمه مرحله بعد
        if self.current_step == len(STEPS) - 1:
            self.next_button.configure(
                text="ساخت سند",
                state="normal",
            )
        else:
            self.next_button.configure(
                text="مرحله بعد",
                state="normal",
            )

        # پاک کردن محتوای مرحله قبلی
        for widget in self.step_content.winfo_children():
            widget.destroy()

        self.current_step_frame = None

        # انتخاب کلاس مرحله فعلی
        step_classes = {
            0: BismillahStep,
            1: DocumentInfoStep,
            2: AcademicInfoStep,
            3: ResearchInfoStep,
            4: ConfirmationStep,
            5: GenerationStep,
        }

        step_class = step_classes.get(self.current_step)

        # ساخت مرحله فعلی
        if step_class is not None:

            self.current_step_frame = step_class(
                self.step_content,
                self,
            )

            self.current_step_frame.grid(
                row=0,
                column=0,
                sticky="nsew",
            )

            self.current_step_frame.build()

            if self.current_step in (1, 2, 3):
                self.after(100, self._focus_first_entry)

    def _focus_first_entry(self):
        """فوکوس خودکار روی اولین FormEntry مرحله فعلی."""

        def find_first_entry(parent):
            for widget in parent.winfo_children():

                if hasattr(widget, "entry") and callable(
                    getattr(widget, "focus", None)
                ):
                    return widget

                result = find_first_entry(widget)

                if result is not None:
                    return result

            return None

        if self.current_step_frame is None:
            return

        first_entry = find_first_entry(self.current_step_frame)

        if first_entry is not None:
            first_entry.focus()

    # --------------------------------------------------
    # جابه‌جایی بین مراحل
    # --------------------------------------------------
    def next_step(self):
        if self.current_step == len(STEPS) - 1:
            self.start_generation()
            return

        if self.current_step_frame is not None:
            if hasattr(self.current_step_frame, "validate"):
                if not self.current_step_frame.validate():
                    return

        if self.current_step < len(STEPS) - 1:
            self.current_step += 1
            self._update_step()

    def previous_step(self):

        if self.current_step > 0:
            self.current_step -= 1
            self._update_step()

    # --------------------------------------------------
    # تغییر عنوان مرحله چهارم
    # --------------------------------------------------

    def _update_document_step_name(self, *args):

        selected_type = self.document_type.get()

        step_name = f"مشخصات {selected_type}"

        for widgets in self.step_widgets:

            if widgets["step_index"] == 3:
                widgets["name"].configure(text=step_name)
                break

    # --------------------------------------------------
    # موقعیت پنجره
    # --------------------------------------------------

    def _center_on_word(self):
        self.update_idletasks()

        width = self.winfo_width()
        height = self.winfo_height()

        # پنجره هنوز نمایش داده نشده: اندازهٔ ثبت‌شده با geometry() × Scaling
        if width <= 1 or height <= 1:
            scale = self._get_window_scaling()
            width = round(self._current_width * scale)
            height = round(self._current_height * scale)

        try:
            word_hwnd = self.app.word_hwnd

            if not word_hwnd or not win32gui.IsWindow(word_hwnd):
                raise RuntimeError("پنجره Word در دسترس نیست.")

            left, top, right, bottom = win32gui.GetWindowRect(word_hwnd)

            word_width = right - left
            word_height = bottom - top

            x = left + (word_width - width) // 2
            y = top + (word_height - height) // 2

        except Exception:
            x = self.app.winfo_rootx() + (self.app.winfo_width() - width) // 2
            y = self.app.winfo_rooty() + (self.app.winfo_height() - height) // 2

        # فقط موقعیت؛ اگر اندازه هم داده شود، CTk دوباره آن را در Scaling ضرب می‌کند
        self.geometry(f"+{x}+{y}")

    # --------------------------------------------------
    # بستن پنجره
    # --------------------------------------------------

    def close(self):
        """Close the wizard safely."""

        try:
            if self.winfo_exists():
                self.grab_release()
                self.destroy()

        except tk.TclError:
            pass

    def next_step(self):
        if self.current_step == len(STEPS) - 1:
            self.start_generation()
            return

        if self.current_step_frame is not None:
            if hasattr(self.current_step_frame, "validate"):
                if not self.current_step_frame.validate():
                    return

        if self.current_step < len(STEPS) - 1:
            self.current_step += 1
            self._update_step()

    def start_generation(self):

        self.next_button.configure(state="disabled")
        self.previous_button.configure(state="disabled")

        self.current_step_frame.show_loading()

        self.after(100, self.generate_document)


    def generate_document(self):

        try:
            data = self.collect_document_data()

            generator = DocumentGenerator(
                engine=self.app.engine,
            )
            output_path = generator.generate(data)

        except Exception as error:
            traceback.print_exc()

            self.current_step_frame.hide_loading()

            self.next_button.configure(state="normal")
            self.previous_button.configure(state="normal")

            try:
                if self.winfo_exists():
                    messagebox.showerror(
                        "خطا در ساخت سند",
                        str(error),
                        parent=self,
                    )
            except tk.TclError:
                pass

            return

        try:
            messagebox.showinfo(
                "ساخت سند",
                "سند با موفقیت ساخته شد:\n\n{}".format(output_path),
                parent=self,
            )
        except tk.TclError:
            pass

        self.close()


def show_create_doc_wizard(app, university_key="yazd"):
    """باز کردن Wizard ساخت سند. university_key: "yazd" یا "azad"."""
    return CreateDocWizard(app, university_key=university_key)
