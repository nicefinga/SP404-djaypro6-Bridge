#define MyAppName "SP404_Bridge"
#define MyAppVersion "2.0.0"
#define MyAppExeName "SP404_Bridge.exe"

[Setup]
AppId={{8F4C2A1E-9B6D-4E3A-A7C1-5D2E8F904042}
AppName={#MyAppName}
AppVersion={#MyAppVersion}
DefaultDirName={autopf}\{#MyAppName}
DefaultGroupName={#MyAppName}
DisableDirPage=no
DisableProgramGroupPage=yes
PrivilegesRequired=lowest
AppMutex=SP404_Bridge_App_Mutex
CloseApplications=yes
InfoBeforeFile=setup_info.txt
OutputDir=installer_output
OutputBaseFilename=SP404_Bridge_Setup_{#MyAppVersion}
Compression=lzma
SolidCompression=yes
WizardStyle=modern
UninstallDisplayIcon={app}\{#MyAppExeName}

[Languages]
Name: "japanese"; MessagesFile: "compiler:Languages\Japanese.isl"
Name: "english"; MessagesFile: "compiler:Default.isl"

[CustomMessages]
japanese.TaskStartup=Windows ログイン時に自動起動する (スタートアップ登録)
english.TaskStartup=Start automatically with Windows (Add to Startup)
japanese.RunLaunch=SP404_Bridge を今すぐ起動する
english.RunLaunch=Launch SP404_Bridge now
japanese.RunLoopMidi=loopMIDI の公式ダウンロードページを開く（未導入の場合）
english.RunLoopMidi=Open loopMIDI official download page (if not installed)
japanese.RemoveDataPrompt=設定ファイル (config.json) とログ (bridge.log) も削除しますか？
english.RemoveDataPrompt=Do you also want to delete your config (config.json) and log (bridge.log) files?

[Tasks]
Name: "startup"; Description: "{cm:TaskStartup}"; GroupDescription: "{cm:AdditionalIcons}"; Flags: checkedonce

[Files]
Source: "dist\SP404_Bridge\*"; DestDir: "{app}"; Flags: ignoreversion recursesubdirs createallsubdirs

[Icons]
Name: "{group}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"
Name: "{group}\Uninstall {#MyAppName}"; Filename: "{uninstallexe}"
Name: "{userstartup}\{#MyAppName}"; Filename: "{app}\{#MyAppExeName}"; WorkingDir: "{app}"; Tasks: startup

[Run]
Filename: "{app}\{#MyAppExeName}"; Description: "{cm:RunLaunch}"; Flags: nowait postinstall skipifsilent
Filename: "https://www.tobias-erichsen.de/software/loopmidi.html"; Description: "{cm:RunLoopMidi}"; Flags: shellexec postinstall unchecked skipifsilent

[UninstallRun]
Filename: "{app}\{#MyAppExeName}"; Parameters: "--stop"; Flags: runhidden; RunOnceId: "StopBridge"

[UninstallDelete]
Type: files; Name: "{userstartup}\{#MyAppName}.lnk"

[Code]
procedure CurUninstallStepChanged(CurUninstallStep: TUninstallStep);
var
  DataDir: String;
begin
  if CurUninstallStep = usPostUninstall then
  begin
    DataDir := ExpandConstant('{localappdata}\SP404_Bridge');
    if DirExists(DataDir) and (not UninstallSilent) then
    begin
      if MsgBox(ExpandConstant('{cm:RemoveDataPrompt}'), mbConfirmation, MB_YESNO) = IDYES then
      begin
        DelTree(DataDir, True, True, True);
      end;
    end;
  end;
end;
