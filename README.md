SP404_Bridge for djay Pro 6 (Windows)
日本語 | English
日本語
Roland SP-404MKII を Windows 版 djay Pro 6 の DJ コントローラーとして動作させるための、タスクトレイ常駐ブリッジアプリです。
対応範囲
対応: Windows 10 / 11 版 djay Pro 6 のみ
非対応: Mac 版、iPad / iPhone 版 djay（MIDI マッピングの取り込みや OSC 出力の仕様が異なるため）
動作確認した SP-404MKII のファームウェア: Ver.5.52
操作マニュアル（PDF）
パッド配置図・オーディオルーティング・各モードの操作方法は、以下のマニュアルをご覧ください。
日本語版マニュアル
英語版マニュアル
マッピングについて
付属の SP404_to_djay.djayMidiMapping は、Roland 公式の Serato 用レイアウトを参考にした独自のマッピングです。大きな変更点は次の2点です（詳細はマニュアル参照）。
[SUB PAD]: Serato Sampler 機能の代わりに Slicer（スライサー） を割り当て
[EXIT] + [SHIFT]: djay には早送り／早戻し機能がないため、Key 関連操作（Match Key / Key Up / Key Down / Key Lock）に再割り当て
主な機能
自動モード切替: djayApp.exe の起動を検知すると SP-404MKII を専用 DJ ミキサーモードへ切り替え、djay 終了時に通常画面へ自動復帰します（djay 未起動時は通常どおりサンプラーとして使えます）。
VALUE ノブ変換 & 双方向同期: djay 側で直接アサインできない VALUE ノブ操作を変換し、OSC 経由で OLED 表示（曲名・BPM・ピッチ・残り時間・再生状態）と各パッド LED を連動させます。
自動再接続: USB ケーブルの抜き差しなどで MIDI ポートが途切れても、自動で再接続を試みます。
設定の外部化: %LOCALAPPDATA%\SP404_Bridge\config.json からポート名・プロセス名・OSC ポートを変更できます。
必要な環境・事前に用意するもの
Windows 10 / 11
Roland SP-404MKII（USB 接続）
djay Pro 6 (Windows)
loopMIDI（仮想 MIDI ポート作成ツール・無料）: ダウンロード
ライセンスおよびドライバ構成の都合上、本インストーラーには同梱していません。
専用 MIDI マッピングファイル SP404_to_djay.djayMidiMapping
Releases の添付ファイル、または本リポジトリのルートからダウンロードできます。
インストール＆セットアップ手順
1. loopMIDI の設定（仮想 MIDI ポートの作成）
公式サイトから loopMIDI をダウンロードしてインストールします。
loopMIDI を起動し、画面左下の入力欄に SP404_to_djay と入力して + ボタンを押します。
タスクトレイの loopMIDI アイコンを右クリックし、Autostart loopMIDI にチェックを入れます（PC 起動時にポートが自動作成されます）。
2. SP404_Bridge のインストール
Releases から SP404_Bridge_Setup_1.0.0.exe をダウンロードします。
インストーラーを実行し、画面の案内に従ってインストールします。
「Windows ログイン時に自動起動する」にチェックを入れると、次回から手動起動が不要になります。
完了画面で「SP404_Bridge を今すぐ起動する」にチェックを入れたまま完了すると、タスクトレイに常駐します。
3. djay Pro 6 側の設定
MIDI マッピングの読み込み
djay Pro 6 を起動し、MIDI 設定を開きます。
マッピングの読み込み（Import）から SP404_to_djay.djayMidiMapping を選びます。
対象デバイスとして SP404_to_djay を選択します。
OSC 出力の有効化: djay Pro 6 の設定で OSC 出力を ON にし、送信先を 127.0.0.1、ポートを 9000 に設定します。
ミキサーモード設定: オーディオ設定でミキサーモードを External に設定します。
4. 使い方
SP-404MKII を PC に接続した状態で djay Pro 6 を起動すると、数秒以内に SP-404MKII が自動で DJ ミキサーモードに切り替わります。
djay Pro 6 を終了すると、自動で通常画面に戻ります。
タスクトレイメニュー
画面右下（^ の中）のアイコンを右クリックすると、以下の操作ができます。
Start with Windows: Windows 自動起動の ON / OFF
Open config: config.json を開いて編集
Restart bridge: 設定変更後にブリッジ本体だけを再読み込み
Open log: 動作ログ（bridge.log）を表示
Quit: ブリッジを終了（djay 起動中なら SP を通常画面へ戻します）
設定ファイル（config.json）
通常は初期設定のままで動作します。変更したい場合は Open config から編集し、保存後に Restart bridge を押してください。
{
  "sp_port_keyword": "SP-404",
  "virtual_midi_port": "SP404_to_djay",
  "djay_process_name": "djayApp.exe",
  "osc_host": "127.0.0.1",
  "osc_port": 9000
}
トラブルシューティング
SP が DJ モードに切り替わらない: loopMIDI のポート SP404_to_djay が存在するか、タスクトレイに SP404_Bridge が常駐しているかを確認してください。
djay が反応しない: djay の MIDI 設定で SP404_to_djay にマッピングが割り当てられているか、OSC 出力が 127.0.0.1:9000 になっているかを確認してください。
画面表示や LED が連動しない: OSC 出力の設定を確認してください。
原因が分からない: タスクトレイメニューの Open log で開く bridge.log を確認してください。Issue に報告する際は、このログを添えてください。
セキュリティ警告（SmartScreen / ウイルス対策ソフト）について
本アプリは個人開発のオープンソースソフトウェアで、コード署名証明書を付与していません。そのため、初回実行時に Windows の SmartScreen（「Windows によって PC が保護されました」）やウイルス対策ソフトの警告が表示される場合があります。
SmartScreen が出た場合: 「詳細情報」→「実行」で起動できます。
安全性は次の方法で確認できます。
全ソースコードを本リポジトリで公開しています。Python 環境から build_exe.bat で自分でビルドすることもできます。
Releases に記載の SHA-256 ハッシュ値 と、ダウンロードしたファイルのハッシュ値を比較します（PowerShell で次を実行）。
Get-FileHash .\SP404_Bridge_Setup_1.0.0.exe -Algorithm SHA256
免責事項
本ツールは非公式のコミュニティ製ツールで、Roland Corporation および Algoriddim GmbH とは無関係です。
SP-404MKII の画面切り替えには、Serato 使用時の USB 通信を解析して得た SysEx メッセージを使用しています。公式に公開された仕様ではないため、ファームウェアや djay の更新で動作しなくなる可能性があります。
本ツールの使用によって生じたいかなる損害についても、作者は責任を負いません。自己責任でご利用ください。
ソースからのビルド方法（開発者向け）
Python 3.10 以上と Inno Setup をインストールします。
build_exe.bat を実行して dist\SP404_Bridge\SP404_Bridge.exe を生成します。
SP404_Bridge_Setup.iss を Inno Setup でコンパイル（または build_installer.bat を実行）すると、installer_output\ にインストーラーが生成されます。
English
A Windows system-tray bridge application that lets you use the Roland SP-404MKII as a DJ controller with djay Pro 6 (Windows).
Supported Environment
Supported: djay Pro 6 on Windows 10 / 11 only
Not supported: djay on Mac, iPad, or iPhone (their MIDI mapping import and OSC output differ)
SP-404MKII firmware tested: Ver.5.52
User Manuals (PDF)
Pad diagrams, audio routing, and control references are in the manuals below:
English User Manual
Japanese User Manual
About the Mapping
The included SP404_to_djay.djayMidiMapping is an original mapping that takes Roland's official Serato layout as a reference. The two main differences are (see the User Manual for details):
[SUB PAD]: Slicer is assigned instead of the Serato Sampler.
[EXIT] + [SHIFT]: Since djay has no fast-forward / rewind actions, these pads are assigned to Key controls (Match Key / Key Up / Key Down / Key Lock).
Features
Automatic Mode Switching: Monitors djayApp.exe. When djay launches, the SP-404MKII switches to DJ mixer mode; when djay closes, the normal screen is restored. While djay is not running, the SP works as a normal sampler.
VALUE Knob and Two-Way Sync: Translates the VALUE knob into MIDI messages that djay can map, and syncs the OLED display (track title, BPM, pitch, remaining time, play state) and pad LEDs via OSC.
Auto-Reconnect: Detects USB disconnection or missing MIDI ports and reconnects automatically.
Configurable: Change MIDI port names, the djay process name, and the OSC port in %LOCALAPPDATA%\SP404_Bridge\config.json.
Prerequisites
Windows 10 / 11
Roland SP-404MKII (connected via USB)
djay Pro 6 (Windows)
loopMIDI (free virtual MIDI port driver by Tobias Erichsen): Download
Not bundled with this installer.
MIDI mapping file SP404_to_djay.djayMidiMapping
Available as an attachment on the Releases page, or in the root of this repository.
Installation and Setup
1. Configure loopMIDI
Download and install loopMIDI from the official website.
Open loopMIDI, enter SP404_to_djay in the port name box at the bottom left, and click +.
Right-click the loopMIDI tray icon and enable Autostart loopMIDI so the port is created at every login.
2. Install SP404_Bridge
Download SP404_Bridge_Setup_1.0.0.exe from Releases.
Run the installer and follow the on-screen steps.
Check "Start automatically with Windows" to run it in the background at login.
Keep "Launch SP404_Bridge now" checked on the final page to start the tray app.
3. Configure djay Pro 6
Import the MIDI mapping
Start djay Pro 6 and open the MIDI settings.
Use Import to load SP404_to_djay.djayMidiMapping.
Select SP404_to_djay as the target device.
Enable OSC output: In djay Pro 6 settings, turn on OSC output with Host 127.0.0.1 and Port 9000.
Mixer mode: In the audio settings, set the mixer mode to External.
4. Usage
With the SP-404MKII connected, launch djay Pro 6. The SP-404MKII switches to DJ mixer mode within a few seconds.
Closing djay Pro 6 returns the SP-404MKII to its normal screen.
System Tray Menu
Right-click the tray icon (it may be under the ^ overflow arrow):
Start with Windows: Toggle auto-start at login
Open config: Open config.json in your text editor
Restart bridge: Reload the settings without closing the tray app
Open log: Open bridge.log
Quit: Exit the app (the SP-404MKII is returned to its normal screen if djay is running)
Configuration (config.json)
The defaults work out of the box. To change them, use Open config, save the file, then choose Restart bridge.
{
  "sp_port_keyword": "SP-404",
  "virtual_midi_port": "SP404_to_djay",
  "djay_process_name": "djayApp.exe",
  "osc_host": "127.0.0.1",
  "osc_port": 9000
}
Troubleshooting
The SP does not switch to DJ mode: Check that the loopMIDI port SP404_to_djay exists and that SP404_Bridge is running in the tray.
djay does not respond: Check that the mapping is assigned to SP404_to_djay in djay's MIDI settings, and that OSC output points to 127.0.0.1:9000.
Display or LEDs do not sync: Check the OSC output settings.
Still stuck: Open bridge.log with Open log in the tray menu. Please attach it when reporting an Issue.
Windows SmartScreen / Antivirus Warnings
This is an independent open-source tool without a paid code-signing certificate, so Windows SmartScreen or antivirus software may show a warning on first run.
SmartScreen: Click More info, then Run anyway.
You can verify the installer in two ways:
All source code is public in this repository. You can inspect it or build the executable yourself with build_exe.bat.
Compare the SHA-256 checksum published on Releases with your download (run in PowerShell):
Get-FileHash .\SP404_Bridge_Setup_1.0.0.exe -Algorithm SHA256
Disclaimer
This is an unofficial community tool and is not affiliated with Roland Corporation or Algoriddim GmbH.
The screen-switching messages (SysEx) were obtained by analyzing USB traffic when using Serato. They are not an officially published specification, so firmware or djay updates may break them.
The author accepts no liability for any damage caused by using this tool. Use it at your own risk.
Building from Source
Install Python 3.10+ and Inno Setup.
Run build_exe.bat to build dist\SP404_Bridge\SP404_Bridge.exe.
Compile SP404_Bridge_Setup.iss in Inno Setup (or run build_installer.bat) to generate the installer in installer_output\.
License
Released under the MIT License.
