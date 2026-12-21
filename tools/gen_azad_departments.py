# -*- coding: utf-8 -*-
"""اجرا:  python tools/gen_azad_departments.py <Universities.xml> <خروجی .py>
دانشکده‌ها و گروه‌های دانشگاه آزاد (id=1 یزد) را از Universities.xml نسخهٔ C# می‌خواند
و فایل app/yazd/departments_azad_data.py را می‌سازد. (id=2 تهران مرکزی دقیقاً همین‌هاست.)"""
import sys
import xml.etree.ElementTree as ET


def q(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"') + '"'


def main(xml_path, out_path):
    root = ET.parse(xml_path).getroot()
    uni = None
    for u in root.iter("university"):
        if u.get("id") == "1":
            uni = u
    if uni is None:
        raise SystemExit("university id=1 not found")
    # اطمینان از یکسان بودن داده‌ی id=2
    other = [u for u in root.iter("university") if u.get("id") == "2"][0]

    def dump(u):
        return [(d.get("persian"), d.get("english"),
                 [(g.get("persian"), g.get("english")) for g in d.findall("group")])
                for d in u.find("departments").findall("department")]
    same = dump(uni) == dump(other)

    lines = ['"""داده‌های دانشکده‌ها و گروه‌های دانشگاه آزاد اسلامی (از Universities.xml نسخهٔ C#).',
             '',
             'واحد یزد (id=1) و تهران مرکزی (id=2) در نسخهٔ C# فهرست یکسان دارند: %s.' % (
                 "برابر بودن تأیید شد" if same else "توجه: دو فهرست با هم فرق دارند!"),
             'این فایل با tools/gen_azad_departments.py ساخته شده؛ دستی ویرایش نکنید."""',
             '',
             'from .models import Department, Group',
             '',
             'AZAD_DEPARTMENTS = (']
    for fa, en, groups in dump(uni):
        lines.append('    Department(')
        lines.append('        %s,' % q(fa))
        lines.append('        %s,' % q(en))
        lines.append('        (')
        for gf, ge in groups:
            lines.append('            Group(%s, %s),' % (q(gf), q(ge)))
        lines.append('        ),')
        lines.append('    ),')
    lines.append(')')
    with open(out_path, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print("ok: %d departments, same_as_id2=%s" % (len(dump(uni)), same))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
