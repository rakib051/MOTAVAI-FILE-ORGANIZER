; MotaVai File Organizer - Inno Setup Installer Script
; Made by MotaVai in Bangladesh

[Setup]
AppName=MotaVai File Organizer
AppVersion=1.0.0
AppPublisher=MotaVai
AppPublisherURL=https://www.motavai.com
AppSupportURL=https://www.motavai.com/support
AppUpdatesURL=https://www.motavai.com/updates
DefaultDirName={autopf}\MotaVai File Organizer
DefaultGroupName=MotaVai
AllowNoIcons=yes
OutputDir=Installer_Output
OutputBaseFilename=MotaVai_File_Organizer_Setup_v1.0.0
SetupIconFile=motavai_icon.ico
UninstallDisplayIcon={app}\MotaVai File Organizer.exe
Compression=lzma2/max
SolidCompression=yes
WizardStyle=modern
ArchitecturesInstallIn64BitMode=x64
PrivilegesRequired=admin
DisableProgramGroupPage=yes

[Languages]
Name: "english"; MessagesFile: "compiler:Default.isl"

[Tasks]
Name: "desktopicon"; Description: "{cm:CreateDesktopIcon}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: unchecked

[Files]
Source: "dist\MotaVai File Organizer.exe"; DestDir: "{app}"; Flags: ignoreversion
Source: "README_FOR_USERS.txt"; DestDir: "{app}"; DestName: "README.txt"; Flags: ignoreversion isreadme
Source: "motavai_icon.ico"; DestDir: "{app}"; Flags: ignoreversion

[Icons]
Name: "{group}\MotaVai File Organizer"; Filename: "{app}\MotaVai File Organizer.exe"
Name: "{group}\{cm:ProgramOnTheWeb,MotaVai}"; Filename: "https://www.motavai.com"
Name: "{group}\{cm:UninstallProgram,MotaVai File Organizer}"; Filename: "{uninstallexe}"
Name: "{autodesktop}\MotaVai File Organizer"; Filename: "{app}\MotaVai File Organizer.exe"; Tasks: desktopicon

[Run]
Filename: "{app}\MotaVai File Organizer.exe"; Description: "{cm:LaunchProgram,MotaVai File Organizer}"; Flags: nowait postinstall skipifsilent

[Messages]
WelcomeLabel2=This will install [name/ver] on your computer.%n%nMade by MotaVai in Bangladesh %nwith pride and innovation!
FinishedHeadingLabel=Completing the [name] Setup
FinishedLabel=[name] has been installed on your computer.%n%nClick Finish to exit Setup and start organizing your files!

[Code]
function InitializeSetup(): Boolean;
begin
  Result := True;
  if MsgBox('Welcome to MotaVai File Organizer!' + #13#10 + #13#10 + 
            'AI-Powered Media Management' + #13#10 + 
            'Made by MotaVai in Bangladesh' + #13#10 + #13#10 + 
            'Continue with installation?', 
            mbConfirmation, MB_YESNO) = IDYES then
  begin
    Result := True;
  end
  else
  begin
    Result := False;
  end;
end;
