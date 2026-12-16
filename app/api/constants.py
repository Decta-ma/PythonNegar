"""ثابت‌های ارتباط با سرور شیوانگار."""

BASE_URL = "https://shivanegar.ir/api"

# نوع سند در درخواست /save. فعلاً برای همهٔ سندها ۱۱ است.
DOCUMENT_TYPE = 11

# کلید = name در جدول universites ، مقدار = id همان ردیف
TABS = {
    "shivanegar": 3,
    "maghalenegar": 4,
    "yazdnegar": 5,
    "azadnegar": 6,
}

PROFILE_URL = f"{BASE_URL}/profile"