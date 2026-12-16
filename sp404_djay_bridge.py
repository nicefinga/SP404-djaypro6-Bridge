import os, subprocess, sys, time, threading, unicodedata, mido
from pythonosc.dispatcher import Dispatcher
from pythonosc.osc_server import BlockingOSCUDPServer
from sp404_config import load_config

CFG = load_config()
OSC_HOST = CFG["osc_host"]
OSC_PORT = CFG["osc_port"]
DJAY_PROCESS = CFG["djay_process_name"]   # この名前のプロセスが動いている間だけ、SPをミキサーモードにする
SP_PORT_KEYWORD = CFG["sp_port_keyword"]
VIRTUAL_MIDI_PORT = CFG["virtual_midi_port"]
FEEDBACK_MIDI_PORT = CFG.get("feedback_midi_port", "djay_to_SP404")  # Magic Cue 色受信用ポート
active = False                            # True の間だけSPへ送信する
manual_exit = False                       # BANK C/H 3秒長押しで手動復帰した場合、djay再起動まで自動再突入を抑止

def find_port(ports, keyword):
    return next((p for p in ports if keyword.lower() in p.lower()), None)

in_names, out_names = mido.get_input_names(), mido.get_output_names()
sp_in_name = find_port(in_names, SP_PORT_KEYWORD)
sp_out_name = find_port(out_names, SP_PORT_KEYWORD)
loop_out_name = find_port(out_names, VIRTUAL_MIDI_PORT)
djay_in_name = find_port(in_names, FEEDBACK_MIDI_PORT)
if not all([sp_in_name, sp_out_name, loop_out_name]):
    print(f"必要なMIDIポートが見つかりません（SP='{SP_PORT_KEYWORD}', 仮想='{VIRTUAL_MIDI_PORT}'）。")
    sys.exit(2)

sp_out = mido.open_output(sp_out_name)
djay_out = mido.open_output(loop_out_name)
djay_in = mido.open_input(djay_in_name) if djay_in_name else None
sp_out_lock = threading.Lock()
led_cache = {}

def to_6nibbles(val):
    val = int(val) & 0xFFFFFF
    return [(val >> (4 * i)) & 0x0F for i in range(5, -1, -1)]

def send_sysex(data):
    if not active: return
    with sp_out_lock:
        try: sp_out.send(mido.Message('sysex', data=[0x00, 0x20, 0x7F] + data))
        except Exception as e: print(f"[SysEx送信エラー] {e}")

def send_exit_sequence():
    """終了時の通信手順。SPをミキサー画面から通常画面へ戻す。"""
    with sp_out_lock:
        try:
            for cc in (0x0C, 0x0D, 0x15, 0x16, 0x17, 0x18):
                sp_out.send(mido.Message('control_change', channel=15, control=cc, value=0))
            sp_out.send(mido.Message('sysex', data=[0x00, 0x20, 0x7F, 0x02]))
            sp_out.send(mido.Message('sysex', data=[0x00, 0x20, 0x7F, 0x12]))
            time.sleep(0.1)
        except Exception as e:
            print(f"[終了シーケンス送信エラー] {e}")

def send_led(ch, cc, val, force=False):
    if not active: return
    key = (ch, cc)
    with sp_out_lock:
        if not force and led_cache.get(key) == val:
            return
        led_cache[key] = val
        try: sp_out.send(mido.Message('control_change', channel=ch, control=cc, value=val))
        except Exception as e: print(f"[LED送信エラー] {e}")

def format_oled_text(text, fallback):
    norm = unicodedata.normalize('NFKC', str(text or ''))
    cleaned = ''.join(c for c in norm if 32 <= ord(c) <= 126).strip()
    return (cleaned or fallback).ljust(12)[:12]

def set_text(deck, text):
    send_sysex([0x03, deck, 0x02, 0x0C] + list(text.ljust(12)[:12].encode('ascii', errors='replace')))

def set_bpm(deck, bpm):
    send_sysex([0x03, deck, 0x01] + to_6nibbles(max(0, int(round(max(0.0, bpm) * 100)))))

def set_play_state(deck, playing):
    send_sysex([0x03, deck, 0x03, 0x02 if playing else 0x01])

def set_remain_ms(deck, ms):
    send_sysex([0x03, deck, 0x04] + to_6nibbles(max(0, int(ms))))

def set_pitch_offset(deck, offset_pct):
    raw = max(-0x7FFFFF, min(0x7FFFFF, int(round(float(offset_pct) * 1600.0))))
    send_sysex([0x03, deck, 0x05] + to_6nibbles(raw))

# --- iPad最終版準拠の静的 LED 定義 ---
STATIC_LEDS = {}
for ch in (0, 1):
    for cc, col in (
        (24, 7), (25, 7), (26, 6), (27, 6), (29, 31),
        (30, 17), (40, 19), (41, 19), (42, 24), (43, 21), (44, 24),
    ):
        STATIC_LEDS[(ch, cc)] = col
for ch in (4, 5):
    for cc in (57, 58): STATIC_LEDS[(ch, cc)] = 17
    for cc in (59, 60): STATIC_LEDS[(ch, cc)] = 9
    for cc in (61, 62, 63, 64): STATIC_LEDS[(ch, cc)] = 12
    for cc in (65, 66): STATIC_LEDS[(ch, cc)] = 17
    for cc in (67, 68): STATIC_LEDS[(ch, cc)] = 9
    for cc in (96, 97, 98): STATIC_LEDS[(ch, cc)] = 0

SLICER_CCS = (21, 22, 23, 24, 25, 26, 27, 28, 36, 37, 38, 39, 29, 30, 31, 32)
SLICER_CCS_SET = set(SLICER_CCS)
slicer_states = {cc: False for cc in SLICER_CCS}  # True=明紫(8), False=暗紫(24)

# Hot Cue 1〜8 (通常CC, Shift消去CC, フォールバック用デフォルト色)
HOTCUE_SLOTS = [
    (20, 24, 1),   # HC1: 赤
    (21, 25, 10),  # HC2: オレンジ
    (22, 26, 3),   # HC3: 青
    (23, 27, 2),   # HC4: 黄
    (28, 32, 5),   # HC5: 緑
    (29, 33, 6),   # HC6: 紫
    (30, 34, 13),  # HC7: 水色
    (31, 35, 11),  # HC8: ピンク
]
HOTCUE_SET_MAP = {set_cc: i for i, (set_cc, _, _) in enumerate(HOTCUE_SLOTS)}
HOTCUE_CLR_MAP = {clr_cc: i for i, (_, clr_cc, _) in enumerate(HOTCUE_SLOTS)}

STEM_CC = {"vocals": (87, 88), "harmonic": (89, 90), "bass": (91, 92), "drums": (93, 94)}
LOOP_CCS = list(range(49, 57))
LOOP_BEATS = [0.25, 0.5, 1.0, 2.0, 4.0, 8.0, 16.0, 32.0]

class DeckState:
    def __init__(self, deck_num):
        self.deck_num = deck_num
        self.lock = threading.Lock()
        self.loaded = False
        self.title = ""
        self.orig_bpm = self.curr_bpm = self.duration = self.play_time = 0.0
        self.last_text = self.last_bpm_x100 = self.last_offset_raw = self.last_playing = self.last_remain_ds = None
        self.last_remain_sent = self.flash_until = self.loop_pad_ts = 0.0
        self.loop_in, self.loop_out = 0.0, -1.0
        self.active_loop_cc = None
        self.stem_mute = {k: False for k in STEM_CC}
        self.stem_solo = {k: False for k in STEM_CC}
        self.cue_set = False           # CC 21: 消灯(0) / 固定点灯(17)
        self.sync_on = False           # CC 22: 暗水色(28) / 明水色(12)
        self.reverse_on = False        # CC 28: 暗白(31) / 明白(15)
        self.hotcue_colors = [0] * 8   # Hot Cue 1〜8 の現在の SP LED 色番号 (0=消灯)

    def _current_display_text(self):
        return format_oled_text(self.title, f"DECK{self.deck_num} TRACK ") if self.loaded else f"DJAY DECK {self.deck_num} "

    def refresh_text(self, force=False):
        with self.lock:
            if time.time() < self.flash_until: return
            txt = self._current_display_text()
            if not force and txt == self.last_text: return
            self.last_text = txt
        set_text(self.deck_num, txt)

    def flash_text(self, label, duration_sec=1.5):
        with self.lock:
            self.flash_until = time.time() + duration_sec
            self.last_text = None
        set_text(self.deck_num, label)

    def _send_pitch_offset_if_needed(self):
        with self.lock:
            offset_pct = ((self.curr_bpm - self.orig_bpm) / self.orig_bpm) * 100.0 if (self.orig_bpm > 0 and self.curr_bpm > 0) else 0.0
            raw = int(round(offset_pct * 1600.0))
            if raw == self.last_offset_raw: return
            self.last_offset_raw = raw
        set_pitch_offset(self.deck_num, offset_pct)

    def sync_dynamic_leds(self, force=False):
        dk_ch, pad_ch = self.deck_num - 1, 3 + self.deck_num
        bank_cc = 12 if self.deck_num == 1 else 13
        with self.lock:
            loaded = self.loaded
            playing = bool(self.last_playing)
            cue_set = self.cue_set
            sync_on = self.sync_on
            rev_on = self.reverse_on
            hc_colors = list(self.hotcue_colors)
            mutes = dict(self.stem_mute)
            solos = dict(self.stem_solo)
            active_loop = self.active_loop_cc
        send_led(15, bank_cc, 127 if loaded else 0, force=force)
        send_led(dk_ch, 20, 5 if playing else 21, force=force)
        send_led(dk_ch, 21, 17 if cue_set else 0, force=force)
        send_led(dk_ch, 22, 12 if sync_on else 28, force=force)
        send_led(dk_ch, 28, 15 if rev_on else 31, force=force)
        for i, (set_cc, clr_cc, _) in enumerate(HOTCUE_SLOTS):
            c = hc_colors[i]
            send_led(pad_ch, set_cc, c, force=force)
            send_led(pad_ch, clr_cc, c, force=force)
        for cc in LOOP_CCS:
            send_led(pad_ch, cc, 7 if cc == active_loop else 23, force=force)
        for name, (m_cc, s_cc) in STEM_CC.items():
            send_led(pad_ch, m_cc, 23 if mutes[name] else 7, force=force)
            send_led(pad_ch, s_cc, 2 if solos[name] else 18, force=force)

    def update_hotcue_color(self, cc, val):
        """djay_to_SP404 から受信した Magic Cue / Hot Cue の色を SP へ反映する。"""
        if cc not in HOTCUE_SET_MAP:
            return
        idx = HOTCUE_SET_MAP[cc]
        set_cc, clr_cc, _ = HOTCUE_SLOTS[idx]
        pad_ch = 3 + self.deck_num
        col = int(val)
        with self.lock:
            self.hotcue_colors[idx] = col
        send_led(pad_ch, set_cc, col, force=True)
        send_led(pad_ch, clr_cc, col, force=True)

    def update_sync_state(self, is_on):
        """djay_to_SP404 から受信した実際の Sync 状態を SP へ反映する。"""
        state = bool(is_on)
        with self.lock:
            self.sync_on = state
        send_led(self.deck_num - 1, 22, 12 if state else 28, force=True)

    def reset_track_led_states(self, loaded_state):
        with self.lock:
            self.loaded = bool(loaded_state)
            self.cue_set = False
            self.reverse_on = False
            self.active_loop_cc = None
            if djay_in is None:
                self.sync_on = False
                self.hotcue_colors = [0] * 8
        self.sync_dynamic_leds(force=True)

    def handle_deck_button(self, cc, val):
        dk_ch = self.deck_num - 1
        if cc == 21:
            if val > 0:
                with self.lock: self.cue_set = True
                send_led(dk_ch, 21, 17, force=True)
            else:
                with self.lock: col = 17 if self.cue_set else 0
                send_led(dk_ch, 21, col, force=True)
        elif cc == 30:
            if val > 0:
                with self.lock: self.cue_set = False
                send_led(dk_ch, 21, 0, force=True)
            else:
                send_led(dk_ch, 30, 17, force=True)
        elif cc == 22:
            if djay_in is None:
                if val > 0:
                    with self.lock:
                        self.sync_on = not self.sync_on
                        col = 12 if self.sync_on else 28
                    send_led(dk_ch, 22, col, force=True)
                else:
                    with self.lock: col = 12 if self.sync_on else 28
                    send_led(dk_ch, 22, col, force=True)
            elif val == 0:
                # 2ポート同期時: 離した直後に SP の自動消灯を防ぐため現在の djay 側状態を再送
                with self.lock: col = 12 if self.sync_on else 28
                send_led(dk_ch, 22, col, force=True)
        elif cc == 28:
            if val > 0:
                with self.lock:
                    self.reverse_on = not self.reverse_on
                    col = 15 if self.reverse_on else 31
                send_led(dk_ch, 28, col, force=True)
            else:
                with self.lock: col = 15 if self.reverse_on else 31
                send_led(dk_ch, 28, col, force=True)
        elif cc == 29:
            send_led(dk_ch, 29, 15 if val > 0 else 31, force=True)

    def handle_hotcue_pad(self, cc, val):
        pad_ch = 3 + self.deck_num
        if cc in HOTCUE_SET_MAP:
            idx = HOTCUE_SET_MAP[cc]
            set_cc, clr_cc, fallback_col = HOTCUE_SLOTS[idx]
            if djay_in is None and val > 0:
                with self.lock: self.hotcue_colors[idx] = fallback_col
            with self.lock: c = self.hotcue_colors[idx]
            send_led(pad_ch, set_cc, c, force=True)
            send_led(pad_ch, clr_cc, c, force=True)
        elif cc in HOTCUE_CLR_MAP:
            idx = HOTCUE_CLR_MAP[cc]
            set_cc, clr_cc, _ = HOTCUE_SLOTS[idx]
            if djay_in is None and val > 0:
                with self.lock: self.hotcue_colors[idx] = 0
            with self.lock: c = self.hotcue_colors[idx]
            send_led(pad_ch, set_cc, c, force=True)
            send_led(pad_ch, clr_cc, c, force=True)

    def handle_loop_pad(self, cc):
        with self.lock:
            self.loop_pad_ts = time.time()
            if 49 <= cc <= 56:
                self.active_loop_cc = None if self.active_loop_cc == cc else cc
            elif cc == 59 and self.active_loop_cc is not None and self.active_loop_cc > 49:
                self.active_loop_cc -= 1
            elif cc == 60 and self.active_loop_cc is not None and self.active_loop_cc < 56:
                self.active_loop_cc += 1
        self.sync_dynamic_leds()

    def update_loop_time(self, kind, val):
        changed = False
        with self.lock:
            if kind == "in": self.loop_in = float(val)
            else: self.loop_out = float(val)
            if time.time() - self.loop_pad_ts < 0.4:
                return
            if self.loop_out < 0.0 or self.loop_out <= self.loop_in:
                if self.active_loop_cc is not None:
                    self.active_loop_cc = None; changed = True
            elif self.active_loop_cc is None:
                bpm = self.orig_bpm if self.orig_bpm > 0 else self.curr_bpm
                if bpm > 0:
                    beats = (self.loop_out - self.loop_in) * (bpm / 60.0)
                    idx = min(range(len(LOOP_BEATS)), key=lambda i: abs(LOOP_BEATS[i] - beats))
                    self.active_loop_cc = 49 + idx; changed = True
        if changed: self.sync_dynamic_leds()

    def update_stem(self, name, kind, active_flag):
        state = bool(active_flag)
        pad_ch = 3 + self.deck_num
        m_cc, s_cc = STEM_CC[name]
        with self.lock:
            if kind == "mute":
                if self.stem_mute[name] == state: return
                self.stem_mute[name] = state; cc, col = m_cc, (23 if state else 7)
            else:
                if self.stem_solo[name] == state: return
                self.stem_solo[name] = state; cc, col = s_cc, (2 if state else 18)
        send_led(pad_ch, cc, col)

    def update_loaded(self, is_loaded):
        new_loaded = bool(is_loaded)
        changed = False
        with self.lock:
            if self.loaded != new_loaded:
                self.loaded = new_loaded
                changed = True
                self.cue_set = False
                self.sync_on = False
                self.reverse_on = False
                self.active_loop_cc = None
                if djay_in is None or not new_loaded:
                    self.hotcue_colors = [0] * 8
            if not self.loaded:
                self.title = ""
                self.orig_bpm = self.curr_bpm = self.duration = self.play_time = 0.0
                self.last_bpm_x100 = self.last_offset_raw = self.last_remain_ds = 0
        if changed or not new_loaded:
            self.refresh_text(force=True)
            self.sync_dynamic_leds(force=True)
        if not new_loaded:
            set_bpm(self.deck_num, 0.0); set_pitch_offset(self.deck_num, 0.0); set_remain_ms(self.deck_num, 0)

    def update_title(self, title):
        new_title = str(title or "")
        track_changed = False
        with self.lock:
            if new_title and self.title and new_title != self.title:
                self.cue_set = False
                self.reverse_on = False
                self.active_loop_cc = None
                if djay_in is None:
                    self.hotcue_colors = [0] * 8
                track_changed = True
            self.title = new_title
            if self.title: self.loaded = True
        self.refresh_text()
        if track_changed:
            self.sync_dynamic_leds(force=True)
        else:
            send_led(15, 12 if self.deck_num == 1 else 13, 127 if self.loaded else 0)

    def update_song_bpm(self, bpm):
        bpm_val = max(0.0, float(bpm))
        send_init = False
        with self.lock:
            self.orig_bpm = bpm_val
            if self.curr_bpm <= 0.0 and bpm_val > 0.0:
                self.curr_bpm = bpm_val; self.last_bpm_x100 = int(round(bpm_val * 100)); send_init = True
        if send_init: set_bpm(self.deck_num, bpm_val)
        self._send_pitch_offset_if_needed()

    def update_playback_bpm(self, bpm):
        bpm_val = max(0.0, float(bpm))
        bpm_x100 = int(round(bpm_val * 100))
        need_send = False
        with self.lock:
            self.curr_bpm = bpm_val
            if bpm_x100 != self.last_bpm_x100: self.last_bpm_x100 = bpm_x100; need_send = True
        if need_send: set_bpm(self.deck_num, bpm_val)
        self._send_pitch_offset_if_needed()

    def update_playing(self, playing):
        state = bool(playing)
        with self.lock:
            if state == self.last_playing: return
            self.last_playing = state
        set_play_state(self.deck_num, state)
        send_led(self.deck_num - 1, 20, 5 if state else 21)
        print(f"[OSC -> OLED] Deck {self.deck_num} -> {'PLAY' if state else 'PAUSE'}")

    def update_duration(self, duration):
        with self.lock: self.duration = max(0.0, float(duration))
        self._send_remain_if_needed(force=True)

    def update_time(self, play_time):
        with self.lock: self.play_time = max(0.0, float(play_time))
        self._send_remain_if_needed(force=False)

    def _send_remain_if_needed(self, force=False):
        now = time.time()
        with self.lock:
            remain_ms = max(0, int((self.duration - self.play_time) * 1000)) if self.duration > 0 else 0
            remain_ds = remain_ms // 100
            if not force and (remain_ds == self.last_remain_ds or (now - self.last_remain_sent) < 0.1): return
            self.last_remain_ds = remain_ds; self.last_remain_sent = now
        set_remain_ms(self.deck_num, remain_ms)

def sync_all_leds(force=True):
    for (ch, cc), col in STATIC_LEDS.items():
        send_led(ch, cc, col, force=force)
    for cc in SLICER_CCS:
        send_led(15, cc, 8 if slicer_states.get(cc, False) else 24, force=force)
    for dk in decks.values():
        dk.sync_dynamic_leds(force=force)

decks = {1: DeckState(1), 2: DeckState(2)}

def activate():
    """djay起動時: SPをミキサーモードにして、表示とLEDを初期化する。"""
    global active
    active = True
    for cmd in ([0x00], [0x01], [0x19]):
        send_sysex(cmd); time.sleep(0.05)
    time.sleep(0.2)
    led_cache.clear()
    for cc in SLICER_CCS:
        slicer_states[cc] = False
    decks[1] = DeckState(1); decks[2] = DeckState(2)
    for d in (1, 2):
        set_text(d, f"DJAY DECK {d} "); set_bpm(d, 0.0); set_pitch_offset(d, 0.0); set_remain_ms(d, 0); set_play_state(d, False)
    sync_all_leds(force=True)

def deactivate():
    """djay終了時または手動復帰時: SPを通常画面へ戻す。"""
    global active
    send_exit_sequence()
    active = False

# --- BANK C/H (ch16 CC 18) 3秒長押しによる手動サンプラー復帰 ---
bank_ch_timer = None
def _on_bank_ch_hold():
    global manual_exit
    if not active: return
    print("[BANK C/H 3秒長押し] 手動でサンプラーモードへ戻します。")
    manual_exit = True
    deactivate()

def djay_running():
    try:
        r = subprocess.run(["tasklist", "/FI", f"IMAGENAME eq {DJAY_PROCESS}", "/FO", "CSV", "/NH"],
                           capture_output=True, timeout=10, stdin=subprocess.DEVNULL,
                           creationflags=0x08000000 if os.name == "nt" else 0)
        return DJAY_PROCESS.lower().encode() in r.stdout.lower()
    except Exception:
        return False

MODE_LABELS = {0: "MODE:HOT CUE", 1: "MODE:LOOP   ", 2: "MODE:STEMS  ", 3: "MODE:ROLL   ", 5: "MODE:SLICER "}
mode_timer = None
def flash_mode(label):
    global mode_timer
    if mode_timer: mode_timer.cancel()
    decks[1].flash_text(label, 1.5); print(f"[モード切替] {label.strip()}")
    mode_timer = threading.Timer(1.55, lambda: decks[1].refresh_text(force=True))
    mode_timer.daemon = True; mode_timer.start()

class ReusableOSCServer(BlockingOSCUDPServer):
    allow_reuse_address = True

dispatcher = Dispatcher()
for d in (1, 2):
    p = f"/djay/turntable{d}"
    dispatcher.map(f"{p}/song/loaded", lambda a, v, dk=d: decks[dk].update_loaded(float(v) > 0.5))
    dispatcher.map(f"{p}/song/title", lambda a, v, dk=d: decks[dk].update_title(v))
    dispatcher.map(f"{p}/song/duration", lambda a, v, dk=d: decks[dk].update_duration(v))
    dispatcher.map(f"{p}/song/bpm", lambda a, v, dk=d: decks[dk].update_song_bpm(v))
    dispatcher.map(f"{p}/playback/bpm", lambda a, v, dk=d: decks[dk].update_playback_bpm(v))
    dispatcher.map(f"{p}/playback/time", lambda a, v, dk=d: decks[dk].update_time(v))
    dispatcher.map(f"{p}/playback/playing", lambda a, v, dk=d: decks[dk].update_playing(float(v) > 0.5))
    dispatcher.map(f"{p}/loop/inTime", lambda a, v, dk=d: decks[dk].update_loop_time("in", v))
    dispatcher.map(f"{p}/loop/outTime", lambda a, v, dk=d: decks[dk].update_loop_time("out", v))
    for st in STEM_CC:
        dispatcher.map(f"{p}/neuralmix/{st}/mute", lambda a, v, dk=d, s=st: decks[dk].update_stem(s, "mute", float(v) > 0.5))
        dispatcher.map(f"{p}/neuralmix/{st}/solo", lambda a, v, dk=d, s=st: decks[dk].update_stem(s, "solo", float(v) > 0.5))

osc_server = ReusableOSCServer((OSC_HOST, OSC_PORT), dispatcher)
threading.Thread(target=osc_server.serve_forever, daemon=True).start()
sp_in = mido.open_input(sp_in_name)

# --- ポート監視: 必須MIDIポートが消えたら終了コード3で終了（ランチャーが再起動する） ---
lost = threading.Event()
def port_watchdog():
    while not lost.is_set():
        time.sleep(2.0)
        try:
            ins, outs = mido.get_input_names(), mido.get_output_names()
            if sp_in_name not in ins or sp_out_name not in outs or loop_out_name not in outs:
                print("[警告] MIDIポートが失われました。再接続します。")
                lost.set()
            elif djay_in_name and djay_in_name not in ins:
                print("[警告] フィードバック用MIDIポートが失われました。再接続します。")
                lost.set()
        except Exception as e:
            print(f"[ポート監視エラー] {e}")
threading.Thread(target=port_watchdog, daemon=True).start()

def djay_watcher():
    global manual_exit
    while not lost.is_set():
        running = djay_running()
        if not running:
            manual_exit = False
        if running and not active and not manual_exit:
            print("[djay検出] ミキサーモードへ切り替えます。"); activate()
        elif not running and active:
            print("[djay終了] 通常画面へ戻します。"); deactivate()
        time.sleep(2.0)
threading.Thread(target=djay_watcher, daemon=True).start()

fb_status = djay_in_name if djay_in_name else f"未検出({FEEDBACK_MIDI_PORT}: 固定8色フォールバック)"
print(f"接続ポート: IN={sp_in_name} / OUT={loop_out_name} / LED受信={fb_status}\nOSC受信待機: {OSC_HOST}:{OSC_PORT}\n待機中: {DJAY_PROCESS} の起動を待っています... 終了は Ctrl+C")
try:
    while not lost.is_set():
        # --- djay_to_SP404 から Magic Cue 色・Sync 状態・Slicer 追従を受信 ---
        if djay_in is not None:
            for fmsg in djay_in.iter_pending():
                if not active: continue
                if fmsg.type == 'control_change':
                    if fmsg.channel in (4, 5) and fmsg.control in HOTCUE_SET_MAP:
                        decks[fmsg.channel - 3].update_hotcue_color(fmsg.control, fmsg.value)
                    elif fmsg.channel in (0, 1) and fmsg.control == 22:
                        decks[fmsg.channel + 1].update_sync_state(fmsg.value > 0)
                    elif fmsg.channel == 15 and fmsg.control in SLICER_CCS_SET:
                        is_on = fmsg.value > 0
                        slicer_states[fmsg.control] = is_on
                        send_led(15, fmsg.control, 8 if is_on else 24)

        # --- SP-404MKII からの操作入力を処理 ---
        for msg in sp_in.iter_pending():
            if not active: continue
            if msg.type == 'sysex': continue
            if msg.type == 'control_change' and msg.channel == 15 and msg.control == 18:
                if msg.value > 0:
                    if bank_ch_timer: bank_ch_timer.cancel()
                    bank_ch_timer = threading.Timer(3.0, _on_bank_ch_hold)
                    bank_ch_timer.daemon = True
                    bank_ch_timer.start()
                else:
                    if bank_ch_timer:
                        bank_ch_timer.cancel()
                        bank_ch_timer = None
                continue
            if msg.type == 'control_change' and msg.channel == 15 and msg.control == 14:
                out_cc = 100 if msg.value == 0 else 101
                djay_out.send(mido.Message('control_change', channel=15, control=out_cc, value=127))
                djay_out.send(mido.Message('control_change', channel=15, control=out_cc, value=0))
                continue
            if msg.type == 'control_change' and msg.channel == 15 and msg.control in MODE_LABELS and msg.value > 0:
                flash_mode(MODE_LABELS[msg.control])
                threading.Timer(0.05, lambda: sync_all_leds(force=True)).start()
            print(f"[SP -> djay] {msg}"); djay_out.send(msg)
            if msg.type == 'control_change':
                if msg.channel == 15 and msg.control in (12, 13):
                    dk = decks[1 if msg.control == 12 else 2]
                    if msg.value > 0:
                        dk.reset_track_led_states(True)
                    else:
                        send_led(15, msg.control, 127 if dk.loaded else 0, force=True)
                elif msg.channel in (0, 1) and msg.control in (21, 22, 28, 29, 30):
                    decks[msg.channel + 1].handle_deck_button(msg.control, msg.value)
                elif msg.channel in (4, 5) and (msg.control in HOTCUE_SET_MAP or msg.control in HOTCUE_CLR_MAP):
                    decks[msg.channel - 3].handle_hotcue_pad(msg.control, msg.value)
                elif msg.channel in (4, 5) and (49 <= msg.control <= 56 or msg.control in (59, 60)) and msg.value > 0:
                    decks[msg.channel - 3].handle_loop_pad(msg.control)
                elif msg.channel == 15 and msg.control in SLICER_CCS_SET:
                    if djay_in is None:
                        send_led(15, msg.control, 8 if msg.value > 0 else 24, force=True)
                    elif msg.value == 0:
                        # 2ポート同期時: 離した直後の SP 自動消灯を防ぎ、現在の追従状態を再送
                        send_led(15, msg.control, 8 if slicer_states.get(msg.control, False) else 24, force=True)
                elif msg.value == 0:
                    if (msg.channel, msg.control) in STATIC_LEDS:
                        send_led(msg.channel, msg.control, STATIC_LEDS[(msg.channel, msg.control)], force=True)
                    elif msg.channel in (0, 1) and msg.control == 20:
                        decks[msg.channel + 1].sync_dynamic_leds(force=True)
                    elif msg.channel in (4, 5) and (49 <= msg.control <= 60 or 87 <= msg.control <= 94):
                        decks[msg.channel - 3].sync_dynamic_leds(force=True)
        time.sleep(0.002)
except KeyboardInterrupt:
    print("\n終了処理中...")
finally:
    if mode_timer: mode_timer.cancel()
    if bank_ch_timer: bank_ch_timer.cancel()
    if active and not lost.is_set(): send_exit_sequence()
    try: osc_server.shutdown(); osc_server.server_close()
    except Exception: pass
    for p in (sp_in, sp_out, djay_out, djay_in):
        if p is not None:
            try: p.close()
            except Exception: pass
    print("正常に終了しました。")
if lost.is_set():
    sys.exit(3)
