import re 
import unicodedata

ORCID_MAX_CHARS = 16
MIN_LENGTH = 3

EMAIL_RE = re.compile(
        r"[A-Za-z0-9_%+-]+(\.[A-Za-z0-9_%+-]+)*"
        r"@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}"
)

def validate_required_text(text):
    text = (text or "").strip()
    if not text:
        return "فیلد نباید خالی باشد"
    if len(text) < MIN_LENGTH:
        return f"حداقل {MIN_LENGTH} حرف وارد کنید"

def validate_email(email, required=False):
    email = (email or "").strip()
    if not email :
        return "ایمیل الزامی است" if required else None
    if not EMAIL_RE.fullmatch(email):
        return "ساختار ایمیل معتبر نیست"
    return None

def normalize_orcid(text):
    value = (text or "").strip()
    value = re.sub(r"^(https?://)?(www\.)?orcid\.org/", "", value, flags=re.IGNORECASE)
    value = value.replace("-", "").replace(" ", "").upper()
    if not re.fullmatch(r"\d{15}[\dX]", value):
        return None
    return f"{value[0:4]}-{value[4:8]}-{value[8:12]}-{value[12:16]}"


def extract_orcid_chars(text):
    """فقط ارقام را نگه می‌دارد؛ X فقط در جایگاه ۱۶ مجاز است (مثل C#)."""
    out = []
    for c in text or "":
        if c.isdecimal():
            out.append(str(unicodedata.decimal(c)))  # ارقام فارسی هم تبدیل می‌شوند
        elif c in "xX" and len(out) == 15:
            out.append("X")
        if len(out) == ORCID_MAX_CHARS:
            break
    return "".join(out)


def format_orcid(raw):
    """قالب 4-4-4-4 را می‌سازد."""
    return "-".join(raw[i:i + 4] for i in range(0, len(raw), 4))

def validate_authors(author, others=()):
    """نویسنده را بررسی می‌کند. خروجی: لیست پیام‌های خطا."""

    errors = []

    # نام فارسی و انگلیسی اجباری هستند.
    for label, value in (
        ("نام نویسنده", author.name_fa),
        ("نام انگلیسی نویسنده", author.name_en),
    ):
        msg = validate_required_text(value)
        if msg:
            errors.append(f"{label}: {msg}")

    # ایمیل و ORCID برای نویسندهٔ مسئول اجباری‌اند.
    msg = validate_email(author.email, required=author.is_responsible)
    if msg:
        errors.append(msg)

    orcid = (author.orcid or "").strip()
    if not orcid:
        if author.is_responsible:
            errors.append("شناسه ارکید برای نویسنده مسئول الزامی است")
    elif normalize_orcid(orcid) is None:
        errors.append("شناسه ارکید معتبر نیست. قالب صحیح: 0000-0000-0000-0000")

    others = [o for o in others if o is not author]

    email = (author.email or "").strip().lower()

    if email and any(
        (o.email or "").strip().lower() == email
        for o in others
    ):
        errors.append("این ایمیل قبلاً برای نویسنده دیگری ثبت شده است.")

    if author.is_responsible and any(
        o.is_responsible for o in others
    ):
        errors.append("قبلاً یک نویسنده مسئول ثبت شده است.")

    return errors
