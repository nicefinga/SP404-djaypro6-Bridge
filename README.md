# SP404_Bridge for djay Pro 6 (Windows)

[English](#english) | [日本語](#日本語)

---

## 日本語

Roland SP-404MKII を Windows 版 **djay Pro 6** の DJ コントローラーとして動作させるためのタスクトレイ常駐ブリッジアプリです。

### 操作マニュアル（PDF）

パッド配置図・オーディオルーティング・各モードの操作方法は、以下のマニュアルをご覧ください。

- [日本語版マニュアル (`SP-404MK2_djay_Pro_6_User_Manual_JP.pdf`)](./SP-404MK2_djay_Pro_6_User_Manual_JP.pdf)
- [英語版マニュアル (`SP-404MK2_djay_Pro_6_User_Manual_EN.pdf`)](./SP-404MK2_djay_Pro_6_User_Manual_EN.pdf)

> **Roland 公式マッピングからの主な変更点**  
> 付属の `SP404_to_djay.djayMidiMapping` は Roland 公式 Serato マッピング準拠をベースに、以下の2点を変更しています（詳細はマニュアル参照）。
> - **`[SUB PAD]`**: Serato Sampler 機能を **Slicer（スライサー）** へ全面刷新
> - **`[EXIT]` + `[SHIFT]`**: djay には早送り／早戻し機能がないため、該当パッドを **Key 関連操作**（Match Key / Key Up / Key Down / Key Lock）に再割り当て

### 主な機能

- **自動モード切替**: `djayApp.exe` の起動を検知すると SP-404MKII を専用 DJ ミキサーモードへ切り替え、djay 終了時に通常画面へ自動復帰します（djay 未起動時は通常どおりサンプラーとして使えます）。
- **VALUE ノブ変換 & 双方向同期**: djay 側で直接アサインできない VALUE ノブ操作の変換や、OSC 経由での OLED 表示（曲名・BPM・ピッチ・残り時間・再生状態）および各パッド LED の連動に対応します。
- **自動再接続**: USB ケーブルの抜き差しなどで MIDI ポートが途切れても、自動で再接続を試みます。
- **設定の外部化**: `%LOCALAPPDATA%\SP404_Bridge\config.json` からポート名・プロセス名・OSC ポートを変更できます。

---

### 必要な環境・事前に用意するもの

1. **Windows 10 / 11**
2. **Roland SP-404MKII**（USB 接続）
3. **djay Pro 6 (Windows)**
4. **loopMIDI**（仮想 MIDI ポート作成ツール・無料）
   - ダウンロード: https://www.tobias-erichsen.de/software/loopmidi.html
   - ※ライセンスおよびドライバ構成の都合上、本インストーラーには同梱していません。
5. **専用 MIDI マッピングファイル**: `SP404_to_djay.djayMidiMapping`

---

### インストール＆セットアップ手順

#### 1. loopMIDI の設定（仮想 MIDI ポートの作成）

1. 公式サイトから **loopMIDI** をダウンロードしてインストールします。
2. loopMIDI を起動し、画面左下の入力欄に **`SP404_to_djay`** と入力して **`+`** ボタンを押します。
3. 画面右下のタスクトレイにある loopMIDI アイコンを右クリックし、**`Autostart loopMIDI`** にチェックを入れておきます（PC 起動時にポートが自動作成されます）。

#### 2. SP404_Bridge のインストール

1. GitHub の [Releases](https://github.com/nicefinga/SP404-djaypro6-Bridge/releases) ページから `SP404_Bridge_Setup_1.0.0.exe` をダウンロードします。
2. インストーラーを実行し、画面の案内に従ってインストールします。
   - 「Windows ログイン時に自動起動する」にチェックを入れておくと、次回から手動起動が不要になります。
3. 完了画面で「SP404_Bridge を今すぐ起動する」にチェックを入れたまま完了すると、タスクトレイに常駐します。

#### 3. djay Pro 6 側の設定

1. **MIDI マッピングの読み込み**: djay Pro 6 の MIDI 設定から `SP404_to_djay.djayMidiMapping` を読み込み、対象デバイスとして `SP404_to_djay` を選択します。
2. **OSC 出力の有効化**: djay Pro 6 の設定で OSC 出力を ON にし、送信先を **`127.0.0.1`**、ポートを **`9000`** に設定します。
3. **ミキサーモード設定**: オーディオ設定でミキサーモードを **`External`** に設定します。

#### 4. 使い方

- SP-404MKII を PC に接続した状態で djay Pro 6 を起動すると、数秒以内に SP-404MKII が自動で DJ ミキサーモードに切り替わります。
- djay Pro 6 を終了すると、自動で通常画面に戻ります。

---

### タスクトレイメニューの説明

画面右下（`^` の中）のアイコンを右クリックすると、以下の操作ができます。

- **Start with Windows (ログイン時に起動)**: Windows 自動起動の ON / OFF
- **Open config (設定を開く)**: `config.json` を開いて編集
- **Restart bridge (ブリッジ再起動)**: 設定変更後にブリッジ本体だけを再読み込み
- **Open log (ログを開く)**: 動作ログ（`bridge.log`）を表示
- **Quit (終了)**: ブリッジを終了（djay 起動中なら SP を通常画面へ戻します）

---

### 設定ファイル（`config.json`）のカスタマイズ

通常は初期設定のままで動作します。環境に合わせて変更したい場合は **Open config** から編集し、保存後に **Restart bridge** を押してください。

```json
{
  "sp_port_keyword": "SP-404",
  "virtual_midi_port": "SP404_to_djay",
  "djay_process_name": "djayApp.exe",
  "osc_host": "127.0.0.1",
  "osc_port": 9000
}
```

---

### セキュリティ警告（SmartScreen / ウイルス対策ソフト）について

本アプリは個人開発のオープンソースソフトウェアであり、高価なコード署名証明書を付与していません。そのため、初回実行時に Windows の **SmartScreen（「Windows によって PC が保護されました」）** やウイルス対策ソフトの警告が表示される場合があります。

- **SmartScreen が出た場合**: 「詳細情報」→「実行」で起動できます。
- **安全性の確認方法**:
  1. 本リポジトリにすべてのソースコードを公開しているため、ご自身で Python 環境から `build_exe.bat` を使ってビルドすることも可能です。
  2. Releases ページに記載の **SHA-256 ハッシュ値** を使い、ダウンロードしたファイルが改ざんされていないか確認できます（PowerShell で以下を実行）：
     ```powershell
     Get-FileHash .\SP404_Bridge_Setup_1.0.0.exe -Algorithm SHA256
     ```

---

### ソースからのビルド方法（開発者向け）

1. Python 3.10+ および [Inno Setup](https://jrsoftware.org/isinfo.php) をインストールします。
2. `build_exe.bat` を実行して `dist\SP404_Bridge\SP404_Bridge.exe` を生成します。
3. `SP404_Bridge_Setup.iss` を Inno Setup でコンパイル（または `build_installer.bat` を実行）すると `installer_output\` にインストーラーが生成されます。

---

## English

A Windows system-tray bridge application that lets you use the **Roland SP-404MKII** as a dedicated DJ controller with **djay Pro 6 (Windows)**.

### User Manuals (PDF)

Full pad diagrams, audio routing, and control references are available in the manuals below:

- [English User Manual (`SP-404MK2_djay_Pro_6_User_Manual_EN.pdf`)](./SP-404MK2_djay_Pro_6_User_Manual_EN.pdf)
- [Japanese User Manual (`SP-404MK2_djay_Pro_6_User_Manual_JP.pdf`)](./SP-404MK2_djay_Pro_6_User_Manual_JP.pdf)

> **Key Differences from the Official Roland Mapping**  
> The included `SP404_to_djay.djayMidiMapping` is based on Roland's official Serato layout with two customizations (see the User Manual for details):
> - **`[SUB PAD]`**: Replaced the Serato Sampler mode entirely with **Slicer**.
> - **`[EXIT]` + `[SHIFT]`**: Since djay does not have Fast Forward / Rewind actions, those pads are remapped to **Key controls** (Match Key / Key Up / Key Down / Key Lock).

### Features

- **Automatic Mode Switching**: Monitors `djayApp.exe` and automatically switches the SP-404MKII into DJ mixer mode when djay launches, and restores the normal screen when djay closes.
- **VALUE Knob & Two-Way Sync**: Translates the VALUE knob into mappable MIDI CC messages, and syncs track title, BPM, pitch offset, remaining time, play state, and pad LEDs via OSC.
- **Auto-Reconnect**: Automatically detects USB disconnections or missing MIDI ports and reconnects.
- **Configurable**: Customize MIDI port names, djay process name, and OSC port via `%LOCALAPPDATA%\SP404_Bridge\config.json`.

---

### Prerequisites

1. **Windows 10 / 11**
2. **Roland SP-404MKII** (connected via USB)
3. **djay Pro 6 (Windows)**
4. **loopMIDI** (free virtual MIDI port driver by Tobias Erichsen)
   - Download: https://www.tobias-erichsen.de/software/loopmidi.html
   - *Note: loopMIDI is not bundled with this installer.*
5. **Custom MIDI Mapping**: `SP404_to_djay.djayMidiMapping`

---

### Installation & Setup

#### 1. Configure loopMIDI

1. Download and install **loopMIDI** from the official website.
2. Open loopMIDI, enter **`SP404_to_djay`** in the port name box at the bottom left, and click **`+`**.
3. Right-click the loopMIDI icon in the Windows system tray and enable **`Autostart loopMIDI`**.

#### 2. Install SP404_Bridge

1. Download `SP404_Bridge_Setup_1.0.0.exe` from the GitHub [Releases](https://github.com/nicefinga/SP404-djaypro6-Bridge/releases) page.
2. Run the installer and follow the on-screen steps.
   - Check **"Start automatically with Windows"** if you want it to run in the background on login.
3. Keep **"Launch SP404_Bridge now"** checked on the final screen to start the tray app.

#### 3. Configure djay Pro 6

1. **Import MIDI Mapping**: Load `SP404_to_djay.djayMidiMapping` in djay Pro 6 MIDI settings and assign it to `SP404_to_djay`.
2. **Enable OSC Output**: Turn on OSC output in djay Pro 6 settings with Host **`127.0.0.1`** and Port **`9000`**.
3. **Mixer Mode**: Set Audio Mixer Mode to **`External`**.

#### 4. Usage

- With your SP-404MKII connected, simply launch djay Pro 6. The SP-404MKII will switch to DJ mode automatically within a few seconds.
- Closing djay Pro 6 restores the SP-404MKII to its normal screen.

---

### System Tray Menu

Right-click the tray icon to access:

- **Start with Windows**: Toggle auto-start on Windows login
- **Open config**: Open `config.json` in your text editor
- **Restart bridge**: Reload configuration without closing the tray app
- **Open log**: Open `bridge.log` for troubleshooting
- **Quit**: Exit the app and restore the SP-404MKII screen if djay is running

---

### Configuration (`config.json`)

Default values work out of the box. After editing via **Open config**, save the file and click **Restart bridge**.

```json
{
  "sp_port_keyword": "SP-404",
  "virtual_midi_port": "SP404_to_djay",
  "djay_process_name": "djayApp.exe",
  "osc_host": "127.0.0.1",
  "osc_port": 9000
}
```

---

### Windows SmartScreen / Antivirus Warnings

Because this is an independent open-source tool without a paid code-signing certificate, Windows SmartScreen or antivirus software may show a warning on first run.

- **SmartScreen**: Click **More info** -> **Run anyway**.
- **Verification**:
  1. All source code is publicly available in this repository, so you can inspect it or build the executable yourself using `build_exe.bat`.
  2. You can verify the installer's **SHA-256** checksum against the value published on the Releases page using PowerShell:
     ```powershell
     Get-FileHash .\SP404_Bridge_Setup_1.0.0.exe -Algorithm SHA256
     ```

---

### Building from Source

1. Install Python 3.10+ and [Inno Setup](https://jrsoftware.org/isinfo.php).
2. Run `build_exe.bat` to build `dist\SP404_Bridge\SP404_Bridge.exe`.
3. Compile `SP404_Bridge_Setup.iss` in Inno Setup (or run `build_installer.bat`) to generate the installer in `installer_output\`.

---

### License & Disclaimer

Released under the MIT License. This project is an unofficial community tool and is not affiliated with Roland Corporation or Algoriddim GmbH.
