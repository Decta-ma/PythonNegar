# app/utils.py
"""توابع کمکی برای مدیریت مسیرها و دسته‌بندی"""

from pathlib import Path


def get_category_path(category_name):
    """
    مسیر پوشه دسته را برمیگرداند و اگر وجود نداشت میسازد
    
    مثال: get_category_path("مقاله نگار")
    """
    base_dir = Path.home() / "Documents" / "نگارها" / category_name
    base_dir.mkdir(parents=True, exist_ok=True)
    return base_dir
