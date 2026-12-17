# SP404_Bridge for djay Pro 6 (Windows)

> **Looking for the iPadOS / iOS version?**
> Check out [nicefinga/SP404-djayPro-iOS-Bridge](https://github.com/nicefinga/SP404-djayPro-iOS-Bridge) (for iPadOS / iOS djay Pro using AUM & StreamByter).
>
> **iPadOS / iOS 版をお探しの方はこちら：**
> [nicefinga/SP404-djayPro-iOS-Bridge](https://github.com/nicefinga/SP404-djayPro-iOS-Bridge)（AUM ＋ StreamByter を使った iPadOS / iOS 版 djay Pro 専用）

---

[English](#english) | [日本語](#日本語)

---

<a id="日本語"></a>
## 日本語

Roland SP-404MKII を **Windows 版 djay Pro 6 専用**の DJ コントローラーとして動作させるためのタスクトレイ常駐ブリッジアプリです。  
各パッドモードの詳細な操作方法・パッド配列については、GitHub Releases に同梱の操作マニュアル（PDF）を参照してください。

### 主な機能（v2.0.0）
- **自動モード切替 & 手動サンプラー復帰**: `djayApp.exe` の起動を検知すると SP-404MKII を専用 DJ ミキサーモードへ切り替え、djay 終了時に通常画面へ自動復帰します。djay 起動中でも **`[BANK C/H]` を 3 秒長押し**すると手動で通常のサンプラー画面へ戻せます（同じ djay 起動中は自動で DJ モードに戻らず、djay 終了検知で解除状態がリセットされます）。
- **2 ポート MIDI 構成 & リアルタイム LED 同期**: 操作送信用（`SP404_to_djay`）と LED フィードバック受信用（`djay_to_SP404`）の 2 ポート構成に対応。戻り MIDI を設定すると、Hot Cue（Magic Cue Points 動的カラー対応）・Sync 状態・Slicer のビート進行に合わせてパッド LED がリアルタイムに連動します。
- **VALUE ノブ変換 & OSC OLED 表示**: djay 側で直接アサインできない VALUE ノブ操作の変換、および OSC 経由での OLED 表示（曲名・BPM・元 BPM からのピッチ変化率・残り時間・再生状態）に対応します。
  - ※OLED の曲名表示は正規化後の ASCII 印字可能文字（最大 12 文字）に対応します。
- **自動再接続**: USB ケーブルの抜き差しやポート消失を検知し、ブリッジ本体のポート監視とトレイ側の自動再起動で再接続を試みます。
- **設定の外部化**: `%LOCALAPPDATA%\SP404_Bridge\config.json` からポート名・プロセス名・OSC ポートを変更できます。

---

### 通信経路の概要

| 通信経路 | ポート / アドレス（既定） | 役割 | 必須 / 任意 |
|---|---|---|---|
| **操作用 MIDI** | 仮想ポート `SP404_to_djay` | SP-404MKII の操作信号を djay Pro 6 へ送信 | **必須** |
| **OSC** | `127.0.0.1:9000` | 曲名・BPM・ピッチ変化率・残り時間・再生状態等を SP の OLED 等へ表示 | **必須** |
| **戻り MIDI** | 仮想ポート `djay_to_SP404` | Hot Cue（Magic Cue 色）・Sync・Slicer の LED 状態を djay から受信 | **任意**（全機能を使う場合に設定） |

※戻りポート（`djay_to_SP404`）は基本動作に必須ではありません。未設定の場合、Hot Cue・Sync・Slicer の LED は SP 側の操作に基づく簡易表示（Hot Cue は固定 8 色フォールバック）になります。

---

### 必要な環境・事前に用意するもの
1. **Windows 10 / 11**
2. **Roland SP-404MKII**（USB 接続）
3. **djay Pro 6 (Windows)**
4. **loopMIDI**（仮想 MIDI ポート作成ツール・無料）
   - ダウンロード: https://www.tobias-erichsen.de/software/loopmidi.html
   - ※ライセンスおよびドライバ構成の都合上、本インストーラーには同梱していません。
5. **専用 MIDI マッピングファイル**（GitHub Releases / リポジトリ配布）:
   - 操作用: `SP404_to_djay.djayMidiMapping`（対応ポート: `SP404_to_djay`）
   - 戻り LED 用（全機能用・任意）: `djay_to_SP404.djayMidiMapping`（対応ポート: `djay_to_SP404`）

---

### インストール＆初回セットアップ手順

#### 1. loopMIDI の設定（仮想 MIDI ポートの作成）
1. 公式サイトから **loopMIDI** をダウンロードしてインストールします。
2. loopMIDI を起動し、画面左下の入力欄に **`SP404_to_djay`** と入力して **`+`** ボタンを押します。
3. 全機能（Magic Cue 動的カラー、Sync LED 連動、Slicer ビート追従）を使う場合は、続けて **`djay_to_SP404`** も作成します。
4. 画面右下のタスクトレイにある loopMIDI アイコンを右クリックし、**`Autostart loopMIDI`** にチェックを入れておきます（PC 起動時にポートが自動作成されます）。

> **あとから `djay_to_SP404` ポートを追加した場合**  
> ブリッジ起動後にポートを作成したときは、タスクトレイの SP404_Bridge アイコンを右クリックして **Restart bridge** を実行してください。

#### 2. SP404_Bridge のインストール
1. GitHub の [Releases](https://github.com/nicefinga/SP404-djaypro6-Bridge/releases) ページから `SP404_Bridge_Setup_2.0.0.exe` をダウンロードします。
2. インストーラーを実行し、画面の案内に従ってインストールします。
   - 「Windows ログイン時に自動起動する」にチェックを入れておくと、次回から手動起動が不要になります。
3. 完了画面で「SP404_Bridge を今すぐ起動する」にチェックを入れたまま完了すると、タスクトレイに常駐します。

#### 3. djay Pro 6 側の設定
1. **MIDI マッピングの配置と確認**:
   1. djay Pro 6 を完全に終了します。
   2. エクスプローラーのアドレスバー（または `Win + R`）に以下のパスを入力して `MIDI Mappings` フォルダを開きます。
      ```text
      %USERPROFILE%\Music\djay\MIDI Mappings
      ```
   3. `SP404_to_djay.djayMidiMapping` と `djay_to_SP404.djayMidiMapping`（戻り MIDI を使う場合）をこのフォルダへ配置します。
      - ※誤上書きを防ぎたい場合は、各ファイルを右クリック →「プロパティ」から「読み取り専用」にチェックを入れてください（後から djay 上でマッピングを編集したい場合は外します）。
   4. loopMIDI を起動した状態で djay Pro 6 を開き、`Settings > MIDI Devices` に **`SP404_to_djay`** が表示されることを確認します。戻り MIDI を使う場合は **`djay_to_SP404`** も確認します。
      - マッピングは各ファイルに記録されたポート名に従って自動で適用されるため、手動での割り当ては不要です。
      - Censor を使う場合のみ、djay の Instant FX 設定が別途必要です（操作マニュアル p.9）。
2. **OSC 出力の有効化**:
   - djay Pro 6 の `Settings > Advanced > OSC` を開き、送信先を **`127.0.0.1`**、ポートを **`9000`** に設定して送信を開始（ボタンが `Stop` 表示）にします。
3. **ミキサーモード設定**:
   - `Settings > Audio Devices` でミキサーモードを **`External`** に設定します。

---

### 動作確認（3 系統チェック）
SP-404MKII を USB 接続して djay Pro 6 を起動すると、数秒以内に自動で DJ ミキサーモードに切り替わります。初回セットアップ後は、以下の 3 系統を順に確認してください。

1. **操作用 MIDI の確認**: `[VALUE]` ノブで選曲し、`[BANK A/F]` を押して Deck 1 へロードできること。
2. **OSC（OLED 表示）の確認**: **英数字を含む曲名**のトラックをロードし、OLED に曲名・BPM・残り時間が表示されること。
3. **戻り MIDI（LED 同期）の確認**（`djay_to_SP404` 設定時）: djay Pro 6 画面側で Sync のオン／オフを切り替え、SP-404MKII の対応パッド LED がリアルタイムに追従すること。

---

### タスクトレイメニューの説明
画面右下（`^` の中）のアイコンを右クリックすると、以下の操作ができます。

- **Start with Windows (ログイン時に起動)**: Windows 自動起動の ON / OFF
- **Open config (設定を開く)**: `config.json` を開いて編集
- **Restart bridge (ブリッジ再起動)**: 設定変更後やポート追加後にブリッジ本体を再読み込み
- **Open log (ログを開く)**: 動作ログ（`bridge.log`）を表示
- **Quit (終了)**: ブリッジを終了（djay 起動中なら SP を通常画面へ戻します）

---

### 設定ファイル（`config.json`）のカスタマイズ
通常は初期設定のままで動作します。環境に合わせて変更したい場合は **Open config** から編集し、保存後に **Restart bridge** を押してください。

```json
{
  "sp_port_keyword": "SP-404",
  "virtual_midi_port": "SP404_to_djay",
  "feedback_midi_port": "djay_to_SP404",
  "djay_process_name": "djayApp.exe",
  "osc_host": "127.0.0.1",
  "osc_port": 9000
}
```

---

### トラブルシューティング

| 症状 | 確認すべき系統・対処法 |
|---|---|
| **SP の操作が djay に効かない** | **操作用 MIDI**: loopMIDI に `SP404_to_djay` が存在するか、`SP404_to_djay.djayMidiMapping` が MIDI Mappings フォルダに配置され、djay の `Settings > MIDI Devices` に `SP404_to_djay` が表示されているか確認してください。 |
| **OLED が更新されない** | **OSC**: djay 側の OSC 出力が開始されているか、`127.0.0.1:9000` と `config.json` の設定が一致しているか確認してください。 |
| **Hot Cue 色・Sync・Slicer の LED だけ追従しない** | **戻り MIDI**: loopMIDI に `djay_to_SP404` があるか、`djay_to_SP404.djayMidiMapping` が MIDI Mappings フォルダに配置されているか確認し、トレイから **Restart bridge** を実行してください。 |
| **操作も OLED も両方動かない** | **OSC ポート競合・起動失敗**: OSC 受信ポート（既定 `9000`）の初期化に失敗するとブリッジ本体が起動できず、MIDI 転送も始まりません。トレイの **Open log** でエラーを確認し、他アプリとのポート競合を解消してください。 |
| **USB 抜き差し後に自動復帰しない** | 自動再接続は MIDI ポート一覧からの消失を監視しています。ポート一覧に名前が残ったままの通信不良は自動検知されない場合があるため、トレイから **Restart bridge** を実行してください。 |

---

### セキュリティ警告（SmartScreen / ウイルス対策ソフト）について
本アプリは個人開発のオープンソースソフトウェアであり、コード署名証明書を付与していません。初回実行時に Windows の **SmartScreen** やウイルス対策ソフトの警告が表示される場合があります。

- **SmartScreen が出た場合**: 「詳細情報」→「実行」で起動できます。
- **安全性の確認方法**:
  1. 本リポジトリにすべてのソースコードを公開しているため、ご自身で Python 環境から `build_exe.bat` を使ってビルドすることも可能です。
  2. Releases ページ記載の **SHA-256 ハッシュ値**（`SHA256SUMS.txt`）と一致するか、PowerShell で確認できます：
     ```powershell
     Get-FileHash .\SP404_Bridge_Setup_2.0.0.exe -Algorithm SHA256
     ```

---

### ソースからのビルド＆リリース手順（開発者向け）
1. Python 3.10+ および [Inno Setup](https://jrsoftware.org/isinfo.php) をインストールします。
2. `build_exe.bat` を実行して `dist\SP404_Bridge\SP404_Bridge.exe` を生成します。
3. `installer_output\` に旧バージョンの `.exe` が残っている場合は退避・削除します。
4. `SP404_Bridge_Setup.iss` のバージョンを確認し、Inno Setup でコンパイル（または `build_installer.bat` を実行）して `installer_output\` にインストーラーを生成します。
5. `make_hash.bat` を実行し、`SHA256SUMS.txt` を更新します。

---

<a id="english"></a>
## English

A Windows system-tray bridge application that lets you use the **Roland SP-404MKII** as a dedicated DJ controller exclusively for **djay Pro 6 (Windows)**.  
For full pad layouts and mode-by-mode controls, refer to the User Manual (PDF) included in GitHub Releases.

### Key Features (v2.0.0)
- **Auto Mode Switching & Manual Sampler Exit**: Detects `djayApp.exe` to automatically switch the SP-404MKII into DJ mixer mode, and restores the normal screen when djay closes. You can also **hold `[BANK C/H]` for 3 seconds** while djay is running to manually return to normal sampler mode (the bridge stays out of DJ mode until djay is closed and restarted).
- **Dual-Port MIDI & Real-Time LED Sync**: Supports a dual virtual MIDI port setup (`SP404_to_djay` for controls and `djay_to_SP404` for LED feedback). With the feedback port enabled, pad LEDs sync in real time with Hot Cues (including dynamic Magic Cue Points colors), Sync state, and Slicer beat progression.
- **VALUE Knob & OSC OLED Sync**: Translates the VALUE knob into mappable MIDI CC messages and displays track title, BPM, pitch offset (percentage change from original BPM), remaining time, and play state on the SP-404MKII OLED via OSC.
  - *Note: Track titles on the OLED are normalized to printable ASCII characters (up to 12 characters).*
- **Auto-Reconnect**: Combines MIDI port monitoring in the bridge with automatic process restart from the tray app.
- **External Configuration**: Customize port names, process name, and OSC port in `%LOCALAPPDATA%\SP404_Bridge\config.json`.

---

### Signal Routing Overview

| Signal Path | Port / Address (Default) | Role | Required / Optional |
|---|---|---|---|
| **Control MIDI** | Virtual port `SP404_to_djay` | Sends SP-404MKII control inputs to djay Pro 6 | **Required** |
| **OSC** | `127.0.0.1:9000` | Sends track title, BPM, pitch offset, remaining time, play state, etc. to SP OLED | **Required** |
| **Feedback MIDI** | Virtual port `djay_to_SP404` | Receives LED states (Magic Cue colors, Sync, Slicer) from djay Pro 6 | **Optional** (for full LED sync) |

*The feedback port (`djay_to_SP404`) is optional for basic operation. Without it, Hot Cue, Sync, and Slicer LEDs fall back to local SP-side feedback (fixed 8-color fallback for Hot Cues).*

---

### Prerequisites
1. **Windows 10 / 11**
2. **Roland SP-404MKII** (connected via USB)
3. **djay Pro 6 (Windows)**
4. **loopMIDI** (free virtual MIDI port driver by Tobias Erichsen)
   - Download: https://www.tobias-erichsen.de/software/loopmidi.html
   - *Note: loopMIDI is not bundled with this installer.*
5. **Custom MIDI Mapping Files** (available in GitHub Releases / repository):
   - Control mapping: `SP404_to_djay.djayMidiMapping` (for port `SP404_to_djay`)
   - Feedback mapping (optional, for full LED sync): `djay_to_SP404.djayMidiMapping` (for port `djay_to_SP404`)

---

### Installation & Initial Setup

#### 1. Configure loopMIDI
1. Download and install **loopMIDI** from the official website.
2. Open loopMIDI, enter **`SP404_to_djay`** in the port name box, and click **`+`**.
3. For full LED sync (Magic Cue colors, Sync LED, Slicer beat tracking), create a second port named **`djay_to_SP404`**.
4. Right-click the loopMIDI tray icon and enable **`Autostart loopMIDI`**.

> **Adding `djay_to_SP404` later?**  
> Right-click the SP404_Bridge tray icon and click **Restart bridge** after creating the port.

#### 2. Install SP404_Bridge
1. Download `SP404_Bridge_Setup_2.0.0.exe` from the GitHub [Releases](https://github.com/nicefinga/SP404-djaypro6-Bridge/releases) page.
2. Run the installer and follow the on-screen steps.
   - Check **"Start automatically with Windows"** if you want it to run in the background on login.
3. Keep **"Launch SP404_Bridge now"** checked on the final screen to start the tray app.

#### 3. Configure djay Pro 6
1. **Install and Confirm MIDI Mappings**:
   1. Completely quit djay Pro 6.
   2. Open the `MIDI Mappings` folder by pasting the following path into the Windows Explorer address bar (or `Win + R`):
      ```text
      %USERPROFILE%\Music\djay\MIDI Mappings
      ```
   3. Copy `SP404_to_djay.djayMidiMapping` and `djay_to_SP404.djayMidiMapping` (if using feedback LEDs) into this folder.
      - *Optional: To prevent accidental overwrites, right-click each file -> Properties -> check **Read-only** (uncheck it if you later edit the mapping inside djay).*
   4. With loopMIDI running, launch djay Pro 6 and confirm that **`SP404_to_djay`** appears in `Settings > MIDI Devices`. If you use feedback LEDs, also confirm **`djay_to_SP404`**.
      - Each mapping file stores its target port name, so the mapping is applied automatically. No manual assignment is needed.
      - To use Censor, a one-time Instant FX setting in djay is also required (see User Manual p.9).
2. **Enable OSC Output**:
   - In `Settings > Advanced > OSC`, set Host to **`127.0.0.1`** and Port to **`9000`**, then start sending (button shows `Stop`).
3. **Mixer Mode**:
   - In `Settings > Audio Devices`, set Audio Mixer Mode to **`External`**.

---

### Verification (3-Path Check)
With your SP-404MKII connected, launch djay Pro 6. The unit switches to DJ mode within a few seconds. Verify all three paths:

1. **Control MIDI**: Turn `[VALUE]` to browse tracks and press `[BANK A/F]` to load a track onto Deck 1.
2. **OSC (OLED)**: Load a track with an **alphanumeric title** and confirm the title, BPM, and remaining time appear on the OLED.
3. **Feedback MIDI (LED Sync)** *(when `djay_to_SP404` is configured)*: Toggle Sync in the djay Pro 6 UI and confirm the corresponding SP-404MKII pad LED updates in real time.

---

### System Tray Menu
Right-click the tray icon to access:
- **Start with Windows**: Toggle auto-start on Windows login
- **Open config**: Open `config.json` in your text editor
- **Restart bridge**: Reload configuration or detect newly added MIDI ports
- **Open log**: Open `bridge.log` for troubleshooting
- **Quit**: Exit the app and restore the SP-404MKII screen if djay is running

---

### Configuration (`config.json`)
Default values work out of the box. After editing via **Open config**, save the file and click **Restart bridge**.

```json
{
  "sp_port_keyword": "SP-404",
  "virtual_midi_port": "SP404_to_djay",
  "feedback_midi_port": "djay_to_SP404",
  "djay_process_name": "djayApp.exe",
  "osc_host": "127.0.0.1",
  "osc_port": 9000
}
```

---

### Troubleshooting

| Symptom | Path to Check & Fix |
|---|---|
| **SP controls do not respond in djay** | **Control MIDI**: Verify `SP404_to_djay` exists in loopMIDI, `SP404_to_djay.djayMidiMapping` is in the MIDI Mappings folder, and `SP404_to_djay` appears in `Settings > MIDI Devices` in djay Pro 6. |
| **OLED does not update** | **OSC**: Verify OSC output is running in djay Pro 6 and matches `127.0.0.1:9000` in `config.json`. |
| **Only Hot Cue colors / Sync / Slicer LEDs fail to sync** | **Feedback MIDI**: Verify `djay_to_SP404` exists in loopMIDI and `djay_to_SP404.djayMidiMapping` is in the MIDI Mappings folder, then run **Restart bridge** from the tray menu. |
| **Neither controls nor OLED work** | **OSC Port Conflict / Startup Failure**: If binding the OSC port (default `9000`) fails, the bridge exits before MIDI forwarding starts. Check **Open log** for errors and resolve any port conflict. |
| **Does not recover after USB reconnect** | Auto-reconnect monitors port disappearance from the OS port list. If a stale port remains listed after a disconnect, run **Restart bridge** manually. |

---

### Windows SmartScreen / Antivirus Warnings
Because this is an independent open-source tool without a paid code-signing certificate, Windows SmartScreen or antivirus software may show a warning on first run.

- **SmartScreen**: Click **More info** -> **Run anyway**.
- **Verification**:
  1. All source code is publicly available in this repository; you can inspect it or build the executable yourself using `build_exe.bat`.
  2. Verify the installer's **SHA-256** checksum against `SHA256SUMS.txt` on the Releases page using PowerShell:
     ```powershell
     Get-FileHash .\SP404_Bridge_Setup_2.0.0.exe -Algorithm SHA256
     ```

---

### Building & Releasing from Source
1. Install Python 3.10+ and [Inno Setup](https://jrsoftware.org/isinfo.php).
2. Run `build_exe.bat` to build `dist\SP404_Bridge\SP404_Bridge.exe`.
3. Remove or move any older `.exe` files from `installer_output\` before building.
4. Confirm the version in `SP404_Bridge_Setup.iss` and compile it in Inno Setup (or run `build_installer.bat`) to generate the installer in `installer_output\`.
5. Run `make_hash.bat` to regenerate `SHA256SUMS.txt`.

---

### License & Disclaimer
Released under the MIT License. This project is an unofficial community tool and is not affiliated with Roland Corporation or Algoriddim GmbH.
