#define AppName "PythonNegar"
#define AppVersion "1.0.0"
#ifdef X86
  #define DistDir "dist-win7-32"
  #define Suffix "win7-x86"
#else
  #define DistDir "dist-win7"
  #define Suffix "win7"
#endif
[Setup]
AppId={{7B0E3C52-9A4D-4F6B-8E1A-2C5D9F4A6B31}
AppName={#AppName}
AppVersion={#AppVersion}
DefaultDirName={autopf}\{#AppName}
DefaultGroupName={#AppName}
PrivilegesRequired=admin
MinVersion=6.1sp1
#ifndef X86
    ArchitecturesAllowed=x64compatible
    ArchitecturesInstallIn64BitMode=x64compatible
#endif
OutputDir=installer_output
OutputBaseFilename={#AppName}-Setup-{#AppVersion}-{#Suffix}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\{#AppName}.exe

[Files]
Source: "{#DistDir}\{#AppName}\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
Source: "fonts\Vazirmatn-Regular.ttf"; DestDir: "{commonfonts}"; FontInstall: "Vazirmatn"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "fonts\Vazirmatn-Bold.ttf"; DestDir: "{commonfonts}"; FontInstall: "Vazirmatn Bold"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "fonts\BZar.ttf"; DestDir: "{commonfonts}"; FontInstall: "B Zar"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "fonts\BMitra.ttf"; DestDir: "{commonfonts}"; FontInstall: "B Mitra"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "fonts\BNazanin.ttf"; DestDir: "{commonfonts}"; FontInstall: "B Nazanin"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "fonts\irlotus.ttf"; DestDir: "{commonfonts}"; FontInstall: "IRLotus"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "fonts\irlotusbold.ttf"; DestDir: "{commonfonts}"; FontInstall: "IRLotus Bold"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "fonts\irmitra.ttf"; DestDir: "{commonfonts}"; FontInstall: "IRMitra"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "fonts\irmitrabold.ttf"; DestDir: "{commonfonts}"; FontInstall: "IRMitra Bold"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "fonts\Besmellah_1.ttf"; DestDir: "{commonfonts}"; FontInstall: "Besmellah 1"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "fonts\Besmellah_2.ttf"; DestDir: "{commonfonts}"; FontInstall: "Besmellah 2"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "fonts\Besmellah_3.ttf"; DestDir: "{commonfonts}"; FontInstall: "Besmellah 3"; Flags: onlyifdoesntexist uninsneveruninstall
Source: "fonts\Besmellah_4.ttf"; DestDir: "{commonfonts}"; FontInstall: "Besmellah 4"; Flags: onlyifdoesntexist uninsneveruninstall

[Tasks]
Name: "desktopicon"; Description: "Create a desktop shortcut"

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\{#AppName}.exe"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\{#AppName}.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\{#AppName}.exe"; Description: "Run {#AppName}"; Flags: nowait postinstall skipifsilent