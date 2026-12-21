"""داده‌های دانشکده‌ها و گروه‌های دانشگاه آزاد اسلامی (از Universities.xml نسخهٔ C#).

واحد یزد (id=1) و تهران مرکزی (id=2) در نسخهٔ C# فهرست یکسان دارند: برابر بودن تأیید شد.
این فایل با tools/gen_azad_departments.py ساخته شده؛ دستی ویرایش نکنید."""

from .models import Department, Group

AZAD_DEPARTMENTS = (
    Department(
        "دانشکده فنی مهندسی",
        "Department of Engineering",
        (
            Group("مهندسی برق", "Electrical Engineering"),
            Group("مهندسی پزشکی", "Biomedical Engineering"),
            Group("مهندسی صنایع", "Industrial Engineering"),
            Group("مهندسی عمران", "Civil Engineering"),
            Group("مهندسی کامپیوتر", "Computer Engineering"),
            Group("مهندسی کشاورزی", "Agricultural Engineering"),
            Group("مهندسی مکانیک", "Mechanical Engineering"),
            Group("مهندسی مواد و متالورژی", "Materials and Metallurgical Engineering"),
            Group("مهندسی نساجی و پلیمر", "Textile and Polymer Engineering"),
        ),
    ),
    Department(
        "دانشکده هنر و معماری",
        "Department of Arts and Architecture",
        (
            Group("مرمت و شهرسازی", "Restoration and Urban Planning"),
            Group("معماری", "Architecture"),
            Group("طراحی پارچه", "Textile Design"),
            Group("گرافیک و نقاشی", "Graphic Design and Painting"),
        ),
    ),
    Department(
        "دانشکده علوم انسانی",
        "Department of Humanities",
        (
            Group("مشاوره", "Counseling"),
            Group("آموزش معلمان", "Teacher Education"),
            Group("مدیریت", "Management"),
            Group("حسابداری", "Accounting"),
            Group("جغرافیا", "Geography"),
            Group("ارتباطات اجتماعی", "Social Communications"),
            Group("تربیت بدنی", "Physical Education"),
            Group("روانشناسی", "Psychology"),
            Group("ادبیات", "Literature"),
            Group("زبان انگلیسی", "English Language"),
            Group("حقوق", "Law"),
            Group("معارف", "Religious Studies"),
        ),
    ),
    Department(
        "دانشکده علوم پایه",
        "Department of Basic Sciences",
        (
            Group("فیزیک", "Physics"),
            Group("شیمی و مهندسی شیمی", "Chemistry and Chemical Engineering"),
            Group("ریاضی", "Mathematics"),
        ),
    ),
    Department(
        "دانشکده مهارت و کارآفرینی",
        "Department of Skills and Entrepreneurship",
        (
        ),
    ),
    Department(
        "دانشکده پزشکی",
        "Department of Medicine",
        (
        ),
    ),
    Department(
        "دانشکده پیراپزشکی",
        "Department of Paramedical Sciences",
        (
            Group("هوشبری", "Anesthesia"),
            Group("تکنولوژی اتاق عمل", "Surgical Operating Room Technology"),
        ),
    ),
    Department(
        "دانشکده پرستاری",
        "Department of Nursing",
        (
        ),
    ),
    Department(
        "دانشکده تعلیم و تربیت اسلامی",
        "Department of Islamic Education and Training",
        (
        ),
    ),
)
