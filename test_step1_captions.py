"""
آزمایش قدم ۱: تست توابع insert_caption و get_caption_items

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
    get_all_caption_items,
    LABEL_FIGURE,
    LABEL_TABLE,
    LABEL_EQUATION
)


def test_caption_insertion():
    """آزمایش درج caption‌های مختلف."""
    
    print("=" * 60)
    print("آزمایش قدم ۱: درج و دریافت caption‌ها")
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
    
    # === تست ۱: درج شکل ===
    print("\n--- تست ۱: درج caption شکل ---")
    selection.TypeText("این یک شکل آزمایشی است\n")
    
    try:
        insert_caption(
            doc=doc,
            selection=selection,
            label_name=LABEL_FIGURE,
            caption_text="نمودار خطی نتایج آزمایش",
            position_below=True
        )
        print("✓ Caption شکل درج شد")
    except Exception as e:
        print(f"✗ خطا در درج caption شکل: {e}")
        return
    
    # === تست ۲: درج جدول ===
    print("\n--- تست ۲: درج caption جدول ---")
    selection.TypeText("\nاین یک جدول آزمایشی است\n")
    
    try:
        insert_caption(
            doc=doc,
            selection=selection,
            label_name=LABEL_TABLE,
            caption_text="مقایسه نتایج",
            position_below=False  # جدول: caption بالا
        )
        print("✓ Caption جدول درج شد")
    except Exception as e:
        print(f"✗ خطا در درج caption جدول: {e}")
        return
    
    # === تست ۳: درج معادله ===
    print("\n--- تست ۳: درج caption معادله ---")
    selection.TypeText("\nاین یک معادله آزمایشی است: E = mc²\n")
    
    try:
        insert_caption(
            doc=doc,
            selection=selection,
            label_name=LABEL_EQUATION,
            caption_text="",  # معادله معمولاً توضیح ندارد
            position_below=True,
            add_parentheses=True  # معادله با پرانتز
        )
        print("✓ Caption معادله درج شد")
    except Exception as e:
        print(f"✗ خطا در درج caption معادله: {e}")
        return
    
    # === تست ۴: درج شکل دوم ===
    print("\n--- تست ۴: درج شکل دوم ---")
    selection.TypeText("\nشکل دوم\n")
    
    try:
        insert_caption(
            doc=doc,
            selection=selection,
            label_name=LABEL_FIGURE,
            caption_text="نمودار میله‌ای",
            position_below=True
        )
        print("✓ Caption شکل دوم درج شد")
    except Exception as e:
        print(f"✗ خطا در درج caption شکل دوم: {e}")
        return
    
    # === تست ۵: دریافت لیست caption‌ها ===
    print("\n--- تست ۵: دریافت لیست caption‌ها ---")
    
    try:
        all_items = get_all_caption_items(doc)
        
        for label, items in all_items.items():
            print(f"\n{label}: {len(items)} آیتم")
            for index, text in items:
                print(f"  [{index}] {text}")
        
        # بررسی تعداد
        figures = all_items.get(LABEL_FIGURE, [])
        tables = all_items.get(LABEL_TABLE, [])
        equations = all_items.get(LABEL_EQUATION, [])
        
        if len(figures) == 2:
            print(f"\n✓ تعداد شکل‌ها صحیح است: 2")
        else:
            print(f"\n✗ تعداد شکل‌ها نادرست: {len(figures)} (انتظار: 2)")
        
        if len(tables) == 1:
            print(f"✓ تعداد جداول صحیح است: 1")
        else:
            print(f"✗ تعداد جداول نادرست: {len(tables)} (انتظار: 1)")
        
        if len(equations) == 1:
            print(f"✓ تعداد معادلات صحیح است: 1")
        else:
            print(f"✗ تعداد معادلات نادرست: {len(equations)} (انتظار: 1)")
        
        # بررسی فرمت
        if figures:
            first_figure = figures[0][1]
            if "شکل_1" in first_figure:
                print(f"✓ فرمت شکل صحیح است (بدون فاصله)")
            elif "شکل_ 1" in first_figure:
                print(f"✗ فرمت شکل نادرست است (فاصله وجود دارد)")
            else:
                print(f"⚠ فرمت شکل: {first_figure}")
        
        if equations:
            first_equation = equations[0][1]
            if "(معادله_1)" in first_equation:
                print(f"✓ فرمت معادله صحیح است (با پرانتز)")
            else:
                print(f"⚠ فرمت معادله: {first_equation}")
        
    except Exception as e:
        print(f"✗ خطا در دریافت caption‌ها: {e}")
        import traceback
        traceback.print_exc()
        return
    
    print("\n" + "=" * 60)
    print("پایان آزمایش")
    print("=" * 60)
    print("\nلطفاً سند را بررسی کنید:")
    print("  - آیا caption‌ها با فونت B Zar و italic هستند؟")
    print("  - آیا شماره‌گذاری صحیح است؟ (شکل_1، شکل_2، جدول_1، (معادله_1))")
    print("  - آیا Style به Caption تنظیم شده است?")
    print("\nسند را ببندید (ذخیره نمی‌شود).")


if __name__ == "__main__":
    test_caption_insertion()