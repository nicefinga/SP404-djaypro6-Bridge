"""SP404ブリッジ共通設定モジュール（config.json の読み書き）。"""
import json, os

APP_NAME = "SP404_Bridge"

DEFAULT_CONFIG = {
    "sp_port_keyword": "SP-404",
    "virtual_midi_port": "SP404_to_djay",
    "feedback_midi_port": "djay_to_SP404",
    "djay_process_name": "djayApp.exe",
    "osc_host": "127.0.0.1",
    "osc_port": 9000,
}

def app_data_dir():
    d = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), APP_NAME)
    os.makedirs(d, exist_ok=True)
    return d

def config_path():
    return os.path.join(app_data_dir(), "config.json")

def log_path():
    return os.path.join(app_data_dir(), "bridge.log")

def ensure_config_file():
    """config.json が存在しなければデフォルト内容で作成する。"""
    path = config_path()
    if not os.path.exists(path):
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(DEFAULT_CONFIG, f, indent=2, ensure_ascii=False)
                f.write("\n")
        except OSError as e:
            print(f"[設定作成エラー] {e}")
    return path

def load_config():
    """config.json を読み込み、不足項目や不正値はデフォルトで補完して返す。"""
    path = ensure_config_file()
    cfg = dict(DEFAULT_CONFIG)
    try:
        with open(path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            for k in ("sp_port_keyword", "virtual_midi_port", "feedback_midi_port", "djay_process_name", "osc_host"):
                val = data.get(k)
                if isinstance(val, str) and val.strip():
                    cfg[k] = val.strip()
            if "osc_port" in data:
                try:
                    port = int(data["osc_port"])
                    if 1 <= port <= 65535:
                        cfg["osc_port"] = port
                except (TypeError, ValueError):
                    print(f"[設定警告] osc_port の値が不正です ({data['osc_port']})。デフォルト(9000)を使用します。")
    except Exception as e:
        print(f"[設定読み込みエラー] {path}: {e}（デフォルト設定で起動します）")
    return cfg
