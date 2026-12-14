"""داده‌های دانشکده‌ها و گروه‌های دانشگاه یزد (از Universities.xml نسخهٔ C#، بدون تغییر)."""

from .models import Department, Group

DEPARTMENTS = (
    Department(
        "دانشکده اقتصاد، مدیریت و حسابداری",
        "Department of Economics, Management And Accounting",
        (
            Group("علوم اقتصادی", "Economics"),
            Group("حسابداری و مالی", "Accounting and Finance"),
            Group("مدیریت جهانگردی", "Tourism Management"),
            Group("مدیریت بازرگانی", "Business Management"),
            Group("مدیریت صنعتی", "Industrial Management"),
        ),
    ),
    Department(
        "دانشکده الهیات",
        "Department of Theology",
        (
            Group("علوم قرآن و حدیث", "Quranic and Hadith Sciences"),
            Group("فقه و حقوق اسلامی", "Jurisprudence and Islamic Law"),
        ),
    ),
    Department(
        "دانشکده حقوق، علوم سیاسی و تاریخ",
        "Department of Law, Political Science and History",
        (
            Group("حقوق", "Law"),
            Group("علوم سیاسی", "Political Science"),
            Group("تاریخ", "History"),
        ),
    ),
    Department(
        "دانشکده روانشناسی و علوم تربیتی",
        "Department of Psychology And Educational Sciences",
        (
            Group("علوم تربیتی", "Educational Sciences"),
            Group("روانشناسی و مشاوره", "Psychology and Counseling"),
            Group("تربیت بدنی و علوم ورزشی", "Physical Education and Sports Sciences"),
            Group("علم اطلاعات و دانش شناسی", "Library and Information Science"),
        ),
    ),
    Department(
        "دانشکده زبان و ادبیات",
        "Department of Foreign Languages",
        (
            Group("زبان و ادبیات فارسی", "Persian Language and Literature"),
            Group("زبان و ادبیات عرب", "Arabic Language and Literature"),
            Group("زبان و ادبیات انگلیسی", "English Language and Literature"),
        ),
    ),
    Department(
        "دانشکده شیمی",
        "Department of Chemistry",
        (
            Group("شیمی فیزیک", "Physical Chemistry"),
            Group("شیمی آلی", "Organic Chemistry"),
            Group("شیمی تجزیه", "Analytical Chemistry"),
            Group("شیمی معدنی", "Inorganic Chemistry"),
        ),
    ),
    Department(
        "دانشکده علوم اجتماعی",
        "Department of Social Sciences",
        (
            Group("تعاون و رفاه اجتماعی", "Cooperation and Social Welfare"),
            Group("جامعه‌شناسی", "Sociology"),
            Group("مردم‌شناسی", "Anthropology"),
        ),
    ),
    Department(
        "دانشکده علوم ریاضی",
        "Department of Mathematical Sciences",
        (
            Group("ریاضی محض", "Pure Mathematics"),
            Group("ریاضی کاربردی", "Applied Mathematics"),
            Group("علوم کامپیوتر", "Computer Science"),
            Group("آمار", "Statistics"),
        ),
    ),
    Department(
        "دانشکده فیزیک",
        "Department of Physics",
        (
            Group("اتمی مولکولی", "Atomic and Molecular"),
            Group("حالت جامد", "Condensed Matter"),
            Group("ذرات بنیادی", "Particle Physics"),
            Group("هسته‌ای", "Nuclear"),
            Group("فیزیک فضا", "Space Physics"),
        ),
    ),
    Department(
        "دانشکده منابع طبیعی و کویرشناسی",
        "School of Natural Resources And Desert Studies",
        (
            Group("گروه محیط زیست", "Environmental Group"),
            Group("گروه مرتع و آبخیزداری", "Rangeland and Watershed Management Group"),
            Group("گروه احیا و مدیریت مناطق خشک و بیابانی", "Rehabilitation and Management of Arid and Desert Regions Group"),
        ),
    ),
    Department(
        "دانشکده مهندسی برق",
        "Department of Electrical engineering",
        (
            Group("قدرت", "Power"),
            Group("مخابرات", "Telecommunications"),
            Group("الکترونیک و کنترل", "Electronics and Control"),
        ),
    ),
    Department(
        "دانشکده مهندسی عمران",
        "Department of Civil engineering",
        (
            Group("ژئوتکنیک و راه", "Geotechnical and Transportation"),
            Group("سازه", "Structures"),
            Group("آب", "Water"),
        ),
    ),
    Department(
        "دانشکده مهندسی کامپیوتر",
        "Department of Computer engineering",
        (
        ),
    ),
    Department(
        "دانشکده مهندسی معدن و متالورژی",
        "Department of mining And metallurgy engineering",
        (
            Group("استخراج", "Extraction"),
            Group("اکتشاف", "Exploration"),
            Group("مواد و متالورژی صنعتی", "Materials and Industrial Metallurgy"),
        ),
    ),
    Department(
        "دانشکده مهندسی مکانیک",
        "Department of Mechanical engineering",
        (
            Group("دینامیک و کنترل", "Dynamics and Control"),
            Group("جامدات و ساخت", "Solids and Manufacturing"),
            Group("تبدیل انرژی", "Energy Conversion"),
        ),
    ),
    Department(
        "دانشکده مهندسی نساجی",
        "Department of Textile engineering",
        (
            Group("فناوری نساجی", "Textile Technology"),
            Group("شیمی نساجی", "Textile Chemistry"),
            Group("پوشاک", "Clothing"),
        ),
    ),
    Department(
        "دانشکده هنر و معماری",
        "School of Arts And Architecture",
        (
            Group("گروه شهرسازی", "Urban Planning Group"),
            Group("گروه معماری", "Architecture Group"),
            Group("گروه هنرهای تجسمی", "Visual Arts Group"),
        ),
    ),
    Department(
        "گروه جغرافیا",
        "",
        (
            Group("آمایش سرزمین", "Land Use Planning"),
            Group("برنامه‌ریزی محیطی", "Environmental Planning"),
        ),
    ),
    Department(
        "گروه زمین‌شناسی",
        "",
        (
        ),
    ),
    Department(
        "گروه زیست‌شناسی",
        "",
        (
        ),
    ),
    Department(
        "گروه مهندسی شیمی و پلیمر",
        "",
        (
        ),
    ),
    Department(
        "گروه مهندسی صنایع",
        "",
        (
        ),
    ),
)
