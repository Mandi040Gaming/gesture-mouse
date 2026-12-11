#ifndef AppVersion
  #error AppVersion must be provided
#endif
#ifndef ReleaseTag
  #error ReleaseTag must be provided
#endif
[Setup]
AppId={{8ACBAF13-76E2-4DA5-A053-90D912B0D922}
AppName=Gesture Mouse
AppVersion={#AppVersion}
SetupIconFile=gesture_mouse.ico
AppPublisher=Mandi040Gaming
AppPublisherURL=https://github.com/Mandi040Gaming/gesture-mouse
DefaultDirName={localappdata}\Programs\GestureMouse
DefaultGroupName=Gesture Mouse
PrivilegesRequired=lowest
OutputDir=..\installer-output
OutputBaseFilename=GestureMouse-Setup-{#ReleaseTag}
Compression=lzma2
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\GestureMouse.exe
CloseApplications=yes
[Files]
Source: "..\dist\GestureMouse\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs
[Icons]
Name: "{group}\Gesture Mouse"; Filename: "{app}\GestureMouse.exe"
Name: "{group}\Einstellungen"; Filename: "{app}\GestureMouse.exe"; Parameters: "--settings"
Name: "{autodesktop}\Gesture Mouse"; Filename: "{app}\GestureMouse.exe"; Tasks: desktopicon
[Tasks]
Name: desktopicon; Description: "Desktop-Verknüpfung erstellen"; Flags: unchecked
[Run]
Filename: "{app}\GestureMouse.exe"; Description: "Gesture Mouse starten"; Flags: nowait postinstall skipifsilent
