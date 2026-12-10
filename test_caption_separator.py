"""
آزمایش قدم صفر: بررسی فاصله بین برچسب و عدد در Word

این اسکریپت را روی ویندوز با Word نصب‌شده اجرا کنید.
"""

import win32com.client

def test_caption_separator():
    """آزمایش الف و ب از قدم صفر."""
    
    print("=" * 60)
    print("آزمایش قدم صفر: فاصله بین برچسب و عدد")
    print("=" * 60)
    
    # اتصال به Word
    try:
        word = win32com.client.GetActiveObject("Word.Application")
    except:
        word = win32com.client.Dispatch("Word.Application")
    
    word.Visible = True
    
    # ساخت سند جدید برای تست
    doc = word.Documents.Add()
    selection = word.Selection
    
    # درج یک شکل ساده برای تست
    selection.TypeText("این یک شکل آزمایشی است\n\n")
    
    print("\n--- الف) آزمایش با CaptionLabels.Add و InsertCaption ---")
    
    # ساخت برچسب با نام "شکل_"
    try:
        label = doc.Application.CaptionLabels.Add("شکل_")
        print(f"✓ برچسب 'شکل_' ساخته شد")
    except Exception as e:
        # اگر از قبل وجود داشت
        print(f"⚠ برچسب از قبل وجود دارد یا خطا: {e}")
        try:
            label = doc.Application.CaptionLabels["شکل_"]
        except:
            print("✗ نتوانستیم به برچسب دسترسی پیدا کنیم")
            return
    
    # تنظیم NumberStyle به عربی
    try:
        # wdCaptionNumberStyleArabic = 0
        label.NumberStyle = 0
        label.IncludeChapterNumber = False
        print(f"✓ NumberStyle تنظیم شد")
    except Exception as e:
        print(f"⚠ خطا در تنظیم NumberStyle: {e}")
    
    # درج caption با InsertCaption
    try:
        selection.InsertCaption(
            Label="شکل_",
            TitleAutoText="",
            Title=": توضیح تستی",
            Position=0,  # wdCaptionPositionBelow
            ExcludeLabel=0
        )
        print(f"✓ Caption درج شد")
    except Exception as e:
        print(f"✗ خطا در درج caption: {e}")
        doc.Close(SaveChanges=0)
        return
    
    # خواندن متن از GetCrossReferenceItems
    # (selection.Range.Text ممکن است خالی باشد)
    has_space = None
    caption_text = ""
    
    try:
        items = doc.GetCrossReferenceItems("شکل_")
        if items and len(items) > 0:
            caption_text = items[0]
            print(f"\n📝 متن caption (از GetCrossReferenceItems): «{caption_text}»")
            
            # بررسی فاصله
            if "شکل_ 1" in caption_text:
                print("❌ فاصله وجود دارد: 'شکل_ 1'")
                has_space = True
            elif "شکل_1" in caption_text:
                print("✅ فاصله وجود ندارد: 'شکل_1'")
                has_space = False
            else:
                print(f"⚠ فرمت غیرمنتظره!")
        else:
            print("⚠ GetCrossReferenceItems خالی برگشت")
    except Exception as e:
        print(f"✗ خطا در خواندن caption: {e}")
    
    print("\n--- بررسی GetCrossReferenceItems ---")
    print(f"✓ تعداد آیتم‌ها: {len(items) if items else 0}")
    if items:
        print(f"  آیتم اول: {items[0]}")
    
    # آزمایش ب را همیشه انجام بده (برای بررسی روش جایگزین)
    if True:  # has_space or has_space is None:
        print("\n--- ب) آزمایش روش جایگزین: ExcludeLabel + SEQ دستی ---")
        
        # سطر جدید برای تست دوم
        selection.TypeText("\n\nتست روش جایگزین:\n")
        
        # ساخت CaptionLabel برای "شکل" (بدون _)
        try:
            label2 = doc.Application.CaptionLabels.Add("شکل")
            label2.NumberStyle = 0
            print(f"✓ برچسب 'شکل' (بدون _) ساخته شد")
        except:
            print(f"⚠ برچسب 'شکل' از قبل وجود دارد")
        
        # درج متن دستی "شکل_"
        selection.TypeText("شکل_")
        
        # درج فیلد SEQ
        try:
            # استفاده از Fields.Add برای ساخت فیلد SEQ
            # wdFieldSequence = 12
            field_range = selection.Range
            field = doc.Fields.Add(
                Range=field_range,
                Type=12,  # wdFieldSequence
                Text='شکل \\* ARABIC',
                PreserveFormatting=True
            )
            field.Update()
            print(f"✓ فیلد SEQ درج شد")
            
            # خواندن متن نهایی
            selection.MoveLeft(Unit=1, Count=10, Extend=1)  # انتخاب ۱۰ کاراکتر قبلی
            manual_text = selection.Range.Text
            print(f"📝 متن دستی: «{manual_text}»")
            
            # بررسی GetCrossReferenceItems
            items2 = doc.GetCrossReferenceItems("شکل")
            print(f"✓ GetCrossReferenceItems('شکل'): {len(items2) if items2 else 0} آیتم")
            if items2 and len(items2) > 0:
                print(f"  آیتم اول: {items2[0]}")
            
            # آزمایش InsertCrossReference
            selection.Collapse(Direction=0)  # wdCollapseEnd
            selection.TypeText("\n\nارجاع به آن: ")
            
            try:
                selection.InsertCrossReference(
                    ReferenceType="شکل",
                    ReferenceKind=3,  # wdOnlyLabelAndNumber
                    ReferenceItem=1,
                    InsertAsHyperlink=True
                )
                
                # خواندن متن از قبل از Insert (چون selection جابجا می‌شود)
                # به جای آن، برگردیم عقب و بخوانیم
                selection.MoveLeft(Unit=1, Count=5, Extend=1)
                ref_text = selection.Range.Text
                print(f"✓ ارجاع درج شد: «{ref_text}»")
                
                # بررسی فرمت ارجاع
                if "شکل_1" in ref_text:
                    print(f"✅ ارجاع با فرمت صحیح درج شد (بدون فاصله)")
                elif "شکل_ 1" in ref_text:
                    print(f"⚠ ارجاع با فاصله درج شد")
                else:
                    print(f"⚠ فرمت ارجاع: {ref_text}")
                    
            except Exception as e:
                print(f"✗ خطا در InsertCrossReference: {e}")
                
        except Exception as e:
            print(f"✗ خطا در درج فیلد SEQ: {e}")
    
    print("\n" + "=" * 60)
    print("پایان آزمایش")
    print("=" * 60)
    print("\nلطفاً سند را بررسی کنید و بعد ببندید (ذخیره نمی‌شود).")
    
    # سند را باز نگه می‌داریم برای بررسی دستی
    # doc.Close(SaveChanges=0)

if __name__ == "__main__":
    test_caption_separator()