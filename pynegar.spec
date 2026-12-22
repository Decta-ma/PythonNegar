# ساخت: python -m PyInstaller --noconfirm --clean pynegar.spec
from PyInstaller.utils.hooks import collect_all, collect_submodules

# فایل‌های ظاهری customtkinter
datas, binaries, hiddenimports = collect_all("customtkinter")
# features و journals پویا import می‌شوند
hiddenimports += collect_submodules("app", filter=lambda n: ".tests" not in n)
# ذخیرهٔ توکن در ویندوز
hiddenimports += collect_submodules("keyring.backends")
hiddenimports += ["win32timezone"]

datas += [
    ("csv", "csv"),
    ("app/create_doc/assets", "app/create_doc/assets"),
    ("app/create_doc/templates", "app/create_doc/templates"),
    ("app/docgen/universities", "app/docgen/universities"),
]
    
a = Analysis(["main.py"], datas=datas, binaries=binaries,
             hiddenimports=hiddenimports, excludes=["pytest"])
pyz = PYZ(a.pure)
exe = EXE(pyz, a.scripts, [], exclude_binaries=True,
          name="PythonNegar", console=False, upx=False)
coll = COLLECT(exe, a.binaries, a.datas, name="PythonNegar", upx=False)