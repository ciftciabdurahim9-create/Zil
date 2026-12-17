; Inno Setup betiği - Setup.exe üretir
; Derleme GitHub Actions'da ISCC ile yapılır.

[Setup]
AppName=Akıllı Okul Zil Sistemi
AppVersion=1.0.0
AppPublisher=Okul Zil Sistemi
DefaultDirName={autopf}\AkilliOkulZil
DefaultGroupName=Akıllı Okul Zil
OutputDir=output
OutputBaseFilename=Setup
Compression=lzma2
SolidCompression=yes
PrivilegesRequired=admin
MinVersion=6.1sp1
WizardStyle=modern
DisableProgramGroupPage=yes

[Languages]
Name: "turkish"; MessagesFile: "compiler:Languages\Turkish.isl"

[Tasks]
Name: "desktopicon"; Description: "Masaüstüne kısayol oluştur"; Flags: unchecked
Name: "autostart"; Description: "Windows açılışında sistem tepsisinde başlat"; Flags: checkedonce

[Files]
Source: "..\dist\AkilliOkulZil\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\Akıllı Okul Zil"; Filename: "{app}\AkilliOkulZil.exe"
Name: "{group}\Akıllı Okul Zil Kaldır"; Filename: "{uninstallexe}"
Name: "{autodesktop}\Akıllı Okul Zil"; Filename: "{app}\AkilliOkulZil.exe"; Tasks: desktopicon
Name: "{userstartup}\Akıllı Okul Zil"; Filename: "{app}\AkilliOkulZil.exe"; Parameters: "--tepsi"; Tasks: autostart

[Run]
Filename: "{app}\AkilliOkulZil.exe"; Description: "Akıllı Okul Zil Sistemini şimdi başlat"; Flags: nowait postinstall skipifsilent
