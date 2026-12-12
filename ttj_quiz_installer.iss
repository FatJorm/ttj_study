#define AppName "ttj_study"
#define AppVersion "2.0.0"
#define AppPublisher "TTJ Study Quiz"

[Setup]
AppId={{E4D49335-4BF4-4B5D-B24A-28A01DD58391}
AppName={#AppName}
AppVersion={#AppVersion}
AppPublisher={#AppPublisher}
DefaultDirName={localappdata}\Programs\TTJTagfardsquiz
DefaultGroupName={#AppName}
UninstallDisplayIcon={app}\ttj_study.exe
OutputDir=dist
OutputBaseFilename=ttj_study-setup
ArchitecturesInstallIn64BitMode=x64compatible
PrivilegesRequired=lowest
WizardStyle=modern
Compression=lzma
SolidCompression=yes

[Files]
Source: "dist\ttj_study.exe"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\{#AppName}"; Filename: "{app}\ttj_study.exe"
Name: "{autodesktop}\{#AppName}"; Filename: "{app}\ttj_study.exe"; Tasks: desktopicon

[Tasks]
Name: "desktopicon"; Description: "Skapa en genväg på skrivbordet"; GroupDescription: "Genvägar:"

[Run]
Filename: "{app}\ttj_study.exe"; Description: "Starta {#AppName}"; Flags: postinstall nowait skipifsilent
