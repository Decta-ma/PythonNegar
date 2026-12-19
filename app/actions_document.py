"""اکشن‌های مربوط به مدیریت سند (Mixin رابط کاربری)."""
import logging
import os
from tkinter import filedialog, messagebox
from pathlib import Path
from .document_export import EXPORT_FORMATS, ensure_extension, suggest_export_name
import customtkinter as ctk


log = logging.getLogger(__name__)


class DocumentActions:
    """اکشن‌های سند؛ به‌صورت Mixin به‌همراه ctk.CTk استفاده می‌شود."""
    def open_saved_files_action(self):
        """باز کردن پوشهٔ فایل‌های ذخیره‌شده در فایل اکسپلورر."""
        base_path = Path.home() / "Documents" / "نگارها"
        try:
            base_path.mkdir(parents=True, exist_ok=True)   # اگه هست، کاری نمی‌کنه
            os.startfile(base_path)
        except OSError as exc:
            log.exception("باز نشدن پوشه %s", base_path)
            messagebox.showerror("خطا", f"پوشه باز نشد:\n{exc}", parent=self)

    # ------------------------------------------------------------ اکشن‌ها
    def create_doc_action(self):
        try:
            path = filedialog.asksaveasfilename(
                parent=self,
                title="ذخیره سند جدید با امضای نرم‌افزار",
                defaultextension=".docx",
                filetypes=[("Word Document", "*.docx")],
            )
            if path:
                doc_name = self.engine.create_new_signed_doc(path)
                self.update_status("سند ایجاد و متصل شد", is_connected=True, doc_name=doc_name)
                self.refresh_document_controls()
                messagebox.showinfo("موفقیت", f"سند «{doc_name}» با موفقیت ایجاد و امضا شد.")
        except Exception as e:
            self.refresh_document_controls()
            messagebox.showerror("خطا", str(e), parent=self)

    def connect_doc_action(self):
        try:
            doc_name = self.engine.connect_to_active()
            self.update_status("اتصال به سند برقرار شد", is_connected=True, doc_name=doc_name)
            self.refresh_document_controls()
            messagebox.showinfo("تأیید امضا", f"امضای سند «{doc_name}» با موفقیت تأیید شد.")
        except Exception as e:
            self.refresh_document_controls()
            messagebox.showerror("خطای اتصال و لایسنس", str(e), parent=self)

    def rename_doc_action(self):
        try:
            current_doc = self.engine.ensure_ready()
            current_name = current_doc.Name

            # باز کردن دیالوگ دریافت نام جدید
            dialog = ctk.CTkInputDialog(
                text=f"نام فعلی: {current_name}\n\nنام جدید سند را وارد کنید:",
                title="تغییر نام رسمی سند",
            )
            new_name = dialog.get_input()

            if new_name and new_name.strip():
                updated_name = self.engine.rename_active_document(new_name.strip())
                self.update_status("نام سند به‌روزرسانی شد", is_connected=True, doc_name=updated_name)
                messagebox.showinfo(
                    "موفقیت",
                    f"نام فایل به «{updated_name}» تغییر کرد و کلید امنیتی با موفقیت به‌روزرسانی شد.",
                    parent=self,
                )
        except Exception as e:
            self.update_status("وضعیت: سندی متصل نیست", is_connected=False)
            messagebox.showerror("خطا در تغییر نام", str(e), parent=self)

    def export_doc_action(self, fmt):
        """گرفتن خروجی (docx یا pdf) از سند متصل."""
        try:
            doc = self.engine.ensure_ready()
            info = EXPORT_FORMATS[fmt]

            chosen = filedialog.asksaveasfilename(
                parent=self,
                title="مکان و نام خروجی را مشخص کنید",
                initialfile=suggest_export_name(doc.Name, fmt),
                defaultextension=info["ext"],
                filetypes=[(info["label"], "*" + info["ext"])],
            )
            if not chosen:  # کاربر انصراف داد
                return
            out_path = str(ensure_extension(chosen, fmt))

            self.update_status("در حال گرفتن خروجی...")
            self.update_idletasks()

            if fmt == "pdf":
                result = self.engine.export_pdf(out_path)
            else:
                result = self.engine.export_docx_copy(out_path)

            self.update_status("خروجی ساخته شد", is_connected=True, doc_name=doc.Name)
            messagebox.showinfo("خروجی سند", f"فایل ساخته شد:\n{result}", parent=self)
        except Exception as e:
            log.exception("خطا در خروجی سند")
            self.update_status("خطا در گرفتن خروجی", is_connected=False)
            messagebox.showerror("خطا در خروجی", str(e), parent=self)


    def update_doc_action(self):
        """بروزرسانی فیلدها، فهرست‌ها و نمایه‌های سند متصل."""
        try:
            doc = self.engine.ensure_ready()

            self.update_status("در حال بروزرسانی سند...")
            self.update_idletasks()

            message = self.engine.update_document()

            self.update_status("سند بروزرسانی شد", is_connected=True, doc_name=doc.Name)
            messagebox.showinfo("بروزرسانی سند", message, parent=self)
        except Exception as e:
            log.exception("خطا در بروزرسانی سند")
            self.update_status("خطا در بروزرسانی سند", is_connected=False)
            messagebox.showerror("خطا در بروزرسانی", str(e), parent=self)

            
    def fix_spaces_action(self):
        try:
            msg = self.engine.fix_extra_spaces()
            self.update_status(msg)
            messagebox.showinfo("نتیجه", msg, parent=self)
        except Exception as e:
            self.update_status("خطا در پاکسازی فاصله‌ها", is_connected=False)
            messagebox.showerror("خطا", str(e), parent=self)

    def make_red_action(self):
        try:
            msg = self.engine.set_selection_red()
            self.update_status(msg)
            messagebox.showinfo("نتیجه", msg, parent=self)
        except Exception as e:
            self.update_status("خطا در تغییر رنگ متن", is_connected=False)
            messagebox.showerror("خطا", str(e), parent=self)