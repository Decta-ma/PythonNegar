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

SARDABIR_APPROVED = 1
SARDABIR_REJECTED = 2
SARDABIR_PENDING = 3

PROFILE_URL = f"{BASE_URL}/profile"

def sardabir_url(name, uni_id, status):
    return "{}/get-data/{}/{}/sardabir/{}".format(
        BASE_URL, name, uni_id, status
    )