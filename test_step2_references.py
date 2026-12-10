"""
آزمایش قدم ۲: تست insert_cross_reference

این اسکریپت باید روی ویندوز با Word اجرا شود.
"""

import sys
import os

# اضافه کردن مسیر app به sys.path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'app'))

import win32com.client
from app.features.cross_reference import (
    insert_caption,
    get_caption_items,
    insert_cross_reference,
    LABEL_FIGURE,
    LABEL_TABLE,
    LABEL_EQUATION
)


def test_cross_references():
    """آزمایش درج ارجاع به caption‌ها."""
    
    print("=" * 60)
    print("آزمایش قدم ۲: درج ارجاع‌ها")
    print("=" * 60)
    
    # اتصال به Word
    try:
        word = win32com.client.GetActiveObject("Word.Application")
    except:
        word = win32com.client.Dispatch("Word.Application")
    
    word.Visible = True
    
    # ساخت سند جدید
    doc = word.Documents.Add()
    selection = word.Selection
    
    # === ساخت caption‌ها ===
    print("\n--- ساخت caption‌های نمونه ---")
    
    # شکل 1
    selection.TypeText("شکل اول:\n")
    insert_caption(doc, selection, LABEL_FIGURE, "نمودار دما", position_below=True)
    print("✓ شکل 1 درج شد")
    
    # شکل 2
    selection.TypeText("\nشکل دوم:\n")
    insert_caption(doc, selection, LABEL_FIGURE, "نمودار فشار", position_below=True)
    print("✓ شکل 2 درج شد")
    
    # جدول 1
    selection.TypeText("\nجدول:\n")
    insert_caption(doc, selection, LABEL_TABLE, "مقایسه نتایج", position_below=False)
    print("✓ جدول 1 درج شد")
    
    # معادله 1
    selection.TypeText("\nمعادله: E = mc²\n")
    insert_caption(doc, selection, LABEL_EQUATION, "", position_below=True, add_parentheses=True)
    print("✓ معادله 1 درج شد")
    
    # === دریافت لیست ===
    print("\n--- دریافت لیست caption‌ها ---")
    figures = get_caption_items(doc, LABEL_FIGURE)
    tables = get_caption_items(doc, LABEL_TABLE)
    equations = get_caption_items(doc, LABEL_EQUATION)
    
    print(f"شکل‌ها: {len(figures)} آیتم")
    print(f"جداول: {len(tables)} آیتم")
    print(f"معادلات: {len(equations)} آیتم")
    
    # === درج ارجاع‌ها ===
    print("\n--- درج ارجاع‌ها ---")
    
    selection.TypeText("\n\n" + "="*40 + "\n")
    selection.TypeText("بخش ارجاع‌ها:\n\n")
    
    # ارجاع به شکل 1
    try:
        selection.TypeText("همان‌طور که در ")
        insert_cross_reference(doc, selection, LABEL_FIGURE, 1, insert_as_hyperlink=True)
        selection.TypeText(" مشاهده می‌شود، دما افزایش یافته است.\n\n")
        print("✓ ارجاع به شکل 1 درج شد")
    except Exception as e:
        print(f"✗ خطا در ارجاع به شکل 1: {e}")
        import traceback
        traceback.print_exc()
    
    # ارجاع به شکل 2
    try:
        selection.TypeText("مطابق ")
        insert_cross_reference(doc, selection, LABEL_FIGURE, 2, insert_as_hyperlink=True)
        selection.TypeText(" فشار کاهش یافته است.\n\n")
        print("✓ ارجاع به شکل 2 درج شد")
    except Exception as e:
        print(f"✗ خطا در ارجاع به شکل 2: {e}")
    
    # ارجاع به جدول
    try:
        selection.TypeText("نتایج در ")
        insert_cross_reference(doc, selection, LABEL_TABLE, 1, insert_as_hyperlink=True)
        selection.TypeText(" خلاصه شده‌اند.\n\n")
        print("✓ ارجاع به جدول درج شد")
    except Exception as e:
        print(f"✗ خطا در ارجاع به جدول: {e}")
    
    # ارجاع به معادله (با پرانتز)
    try:
        selection.TypeText("با استفاده از معادله ")
        insert_cross_reference(doc, selection, LABEL_EQUATION, 1, insert_as_hyperlink=True, with_parentheses=True)
        selection.TypeText(" می‌توان انرژی را محاسبه کرد.\n\n")
        print("✓ ارجاع به معادله درج شد")
    except Exception as e:
        print(f"✗ خطا در ارجاع به معادله: {e}")
    
    # === بررسی hyperlink ===
    print("\n--- بررسی hyperlink‌ها ---")
    try:
        hyperlinks_count = doc.Hyperlinks.Count
        print(f"✓ تعداد hyperlink‌ها: {hyperlinks_count}")
        
        if hyperlinks_count >= 4:
            print("✓ همه ارجاع‌ها به‌صورت hyperlink درج شده‌اند")
        else:
            print(f"⚠ تعداد hyperlink کمتر از انتظار است (انتظار: 4، واقعی: {hyperlinks_count})")
    except Exception as e:
        print(f"✗ خطا در بررسی hyperlink: {e}")
    
    print("\n" + "=" * 60)
    print("پایان آزمایش")
    print("=" * 60)
    print("\nلطفاً سند را بررسی کنید:")
    print("  - آیا ارجاع‌ها با فرمت صحیح درج شده‌اند؟")
    print("    • 'شکل_1' (بدون فاصله)")
    print("    • '(معادله_1)' (با پرانتز)")
    print("  - آیا hyperlink‌ها کار می‌کنند؟ (Ctrl+کلیک)")
    print("  - آیا رنگ ارجاع‌ها آبی است؟")
    print("\nسند را ببندید (ذخیره نمی‌شود).")


if __name__ == "__main__":
    test_cross_references()