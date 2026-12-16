"""SP404ブリッジ 単体アプリ（タスクトレイ常駐）。
  (引数なし)           タスクトレイに常駐し、ブリッジを起動・監視する
  --bridge             ブリッジ本体を実行（内部用）
  --launcher           トレイなしで起動（デバッグ用）
  --stop               動作中のブリッジを止め、SPを通常画面へ戻す
  --exit-screen        SPを通常画面へ戻す信号だけを送る
  --install-startup / --uninstall-startup   スタートアップの登録・解除
"""
import os, subprocess, sys, threading, time
from sp404_config import APP_NAME, ensure_config_file, load_config, log_path

NO_WINDOW = 0x08000000 if os.name == "nt" else 0
FROZEN = getattr(sys, "frozen", False)
_mutex = None

def setup_log():
    """コンソールが無い場合、または親プロセスからの起動時は出力をログファイルへ向ける。"""
    force = os.environ.get("SP404_FORCE_LOG") == "1"
    if not force and sys.stdout is not None:
        return
    path = log_path()
    mode = "a"
    try:
        if os.path.getsize(path) > 1_000_000: mode = "w"
    except OSError:
        pass
    sys.stdout = sys.stderr = open(path, mode, encoding="utf-8", buffering=1)

def exe_path():
    return sys.executable if FROZEN else os.path.abspath(__file__)

def bridge_cmd():
    return [sys.executable, "--bridge"] if FROZEN else [sys.executable, "-X", "utf8", exe_path(), "--bridge"]

def popen_quiet():
    env = os.environ.copy()
    env["SP404_FORCE_LOG"] = "1"
    return dict(creationflags=NO_WINDOW, stdin=subprocess.DEVNULL,
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)

def single_instance():
    """二重起動を防ぐ。"""
    global _mutex
    if os.name != "nt":
        return True
    import ctypes
    k = ctypes.windll.kernel32
    _mutex = k.CreateMutexW(None, False, "SP404_Bridge_App_Mutex")
    return k.GetLastError() != 183  # ERROR_ALREADY_EXISTS

def djay_running():
    proc_name = load_config()["djay_process_name"]
    try:
        r = subprocess.run(["tasklist", "/FI", f"IMAGENAME eq {proc_name}", "/FO", "CSV", "/NH"],
                           capture_output=True, timeout=10, stdin=subprocess.DEVNULL, creationflags=NO_WINDOW)
        return proc_name.lower().encode() in r.stdout.lower()
    except Exception:
        return False

def send_exit_screen():
    import mido
    keyword = load_config()["sp_port_keyword"].lower()
    outs = [p for p in mido.get_output_names() if keyword in p.lower()]
    if not outs:
        print("SP-404MKIIが見つかりません。"); return
    with mido.open_output(outs[0]) as port:
        for cc in (0x0C, 0x0D, 0x15, 0x16, 0x17, 0x18):
            port.send(mido.Message('control_change', channel=15, control=cc, value=0))
        port.send(mido.Message('sysex', data=[0x00, 0x20, 0x7F, 0x02]))
        port.send(mido.Message('sysex', data=[0x00, 0x20, 0x7F, 0x12]))
        time.sleep(0.1)
    print("通常画面へ戻す信号を送信しました。")

def startup_lnk_path():
    return os.path.join(os.environ.get("APPDATA", ""), "Microsoft", "Windows", "Start Menu",
                        "Programs", "Startup", APP_NAME + ".lnk")

def startup_enabled():
    return os.path.exists(startup_lnk_path())

def set_startup(install):
    lnk = startup_lnk_path().replace("'", "''")
    if install:
        ps = ("$s=(New-Object -ComObject WScript.Shell).CreateShortcut('" + lnk + "');"
              f"$s.TargetPath='{exe_path()}';$s.WorkingDirectory='{os.path.dirname(exe_path())}';$s.Save()")
    else:
        ps = "if(Test-Path '" + lnk + "'){Remove-Item '" + lnk + "'}"
    subprocess.run(["powershell", "-NoProfile", "-Command", ps], stdin=subprocess.DEVNULL, creationflags=NO_WINDOW)

def run_launcher():
    """トレイなしの簡易ランチャー（デバッグ用）。"""
    setup_log()
    ensure_config_file()
    while True:
        code = subprocess.call(bridge_cmd(), **popen_quiet())
        if code == 0: break
        print(f"[ランチャー] ブリッジが終了しました（コード{code}）。3秒後に再接続します。", flush=True)
        time.sleep(3)

def stop_all():
    me = os.getpid()
    subprocess.run(["taskkill", "/f", "/fi", f"PID ne {me}", "/im", f"{APP_NAME}.exe"],
                   capture_output=True, stdin=subprocess.DEVNULL, creationflags=NO_WINDOW)
    time.sleep(0.5)
    send_exit_screen()

def make_icon_image():
    from PIL import Image, ImageDraw
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((2, 2, 61, 61), radius=12, fill=(32, 32, 38, 255))
    d.ellipse((8, 18, 29, 39), outline=(255, 140, 0, 255), width=4)
    d.ellipse((35, 18, 56, 39), outline=(255, 140, 0, 255), width=4)
    d.rectangle((14, 46, 50, 52), fill=(255, 140, 0, 255))
    return img

def run_tray():
    setup_log()
    ensure_config_file()
    if not single_instance():
        return
    import pystray
    stop = threading.Event()
    restart_now = threading.Event()
    state = {"proc": None}

    def worker():
        while not stop.is_set():
            restart_now.clear()
            try:
                p = subprocess.Popen(bridge_cmd(), **popen_quiet())
            except Exception as e:
                print(f"[トレイ] 起動エラー: {e}", flush=True); time.sleep(3); continue
            state["proc"] = p
            while p.poll() is None and not stop.is_set():
                time.sleep(0.5)
            if stop.is_set(): break
            if restart_now.is_set():
                print("[トレイ] 設定再読み込みのためブリッジを再起動します。", flush=True)
                time.sleep(0.3)
                continue
            print(f"[トレイ] ブリッジが終了しました（コード{p.returncode}）。3秒後に再接続します。", flush=True)
            for _ in range(6):
                if stop.is_set() or restart_now.is_set(): break
                time.sleep(0.5)

    def on_toggle_startup(icon, item):
        set_startup(not startup_enabled())

    def on_open_config(icon, item):
        try: os.startfile(ensure_config_file())
        except Exception as e: print(f"[設定表示エラー] {e}", flush=True)

    def on_restart_bridge(icon, item):
        restart_now.set()
        p = state["proc"]
        if p is not None and p.poll() is None:
            p.terminate()

    def on_open_log(icon, item):
        try: os.startfile(log_path())
        except Exception: pass

    def on_quit(icon, item):
        stop.set()
        p = state["proc"]
        if p is not None and p.poll() is None:
            p.terminate()
            try: p.wait(3)
            except Exception: p.kill()
            time.sleep(0.3)
        if djay_running():
            try: send_exit_screen()
            except Exception as e: print(f"[終了処理エラー] {e}", flush=True)
        icon.stop()

    menu = pystray.Menu(
        pystray.MenuItem("Start with Windows (ログイン時に起動)", on_toggle_startup, checked=lambda item: startup_enabled()),
        pystray.MenuItem("Open config (設定を開く)", on_open_config),
        pystray.MenuItem("Restart bridge (ブリッジ再起動)", on_restart_bridge),
        pystray.MenuItem("Open log (ログを開く)", on_open_log),
        pystray.Menu.SEPARATOR,
        pystray.MenuItem("Quit (終了)", on_quit),
    )
    icon = pystray.Icon(APP_NAME, make_icon_image(), "SP-404MKII to djay Bridge", menu)
    threading.Thread(target=worker, daemon=True).start()
    icon.run()

if __name__ == "__main__":
    arg = sys.argv[1] if len(sys.argv) > 1 else ""
    if arg == "--bridge":
        setup_log()
        import sp404_djay_bridge  # 読み込み時にブリッジが動き始める
    elif arg == "--launcher":
        run_launcher()
    elif arg == "--stop":
        stop_all()
    elif arg == "--exit-screen":
        send_exit_screen()
    elif arg == "--install-startup":
        set_startup(True)
    elif arg == "--uninstall-startup":
        set_startup(False)
    else:
        run_tray()
