#!/usr/bin/env python3
"""CODYGUYIND YT DOWNLOADER 8K - Windows, yt-dlp powered.
Only download videos you own or have rights to.
"""
import os, sys, threading, subprocess, time, math, urllib.request, io
import json, re, shutil, importlib
import tkinter as tk
from tkinter import filedialog, messagebox

APP = "CODYGUYIND YT DOWNLOADER 8K"
BG, PANEL, PANEL2 = "#050b14", "#081626", "#0a1e33"
CYAN, CYAN2, RED, RED2 = "#35d6f5", "#8beaff", "#ff2e4d", "#ff7a8a"
TEXT, MUTED, GREEN = "#e6f7ff", "#7fb6c9", "#39e07a"
VIDEO_Q = [("8K UHD (4320p) [MAX]", 4320), ("4K UHD (2160p) @ 60 FPS [HDR]", 2160),
           ("1440p QHD @ 60 FPS", 1440), ("1080p FHD @ 60 FPS", 1080), ("720p HD @ 60 FPS", 720)]
AUDIO_Q = [("320 KBPS [HI-FI STUDIO]", "320"), ("256 KBPS [OPTIMAL]", "256"), ("128 KBPS [COMPACT]", "128")]

APP_DIR = os.path.dirname(os.path.abspath(__file__))
LOG_FILE = os.path.join(APP_DIR, "yt-dlp-install.log")
YTDLP_EXE_NAME = "yt-dlp.exe" if sys.platform.startswith("win") else "yt-dlp"
YTDLP_EXE = os.path.join(APP_DIR, YTDLP_EXE_NAME)
# Official standalone builds (no Python/pip needed at all):
YTDLP_EXE_URLS = {
    "win32": "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe",
    "darwin": "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp_macos",
    "linux": "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp_linux",
}
YTDLP_MODE = None          # "module" | "exe" | None
YTDLP_EXE_PATH = None
YTDLP_LAST_ERROR = ""      # real error text, shown in the popup (not a generic line)
_ensure_lock = threading.Lock()

def _log(msg):
    try:
        with open(LOG_FILE, "a", encoding="utf-8", errors="replace") as f:
            f.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {msg}\n")
    except Exception:
        pass

def _no_window():
    return getattr(subprocess, "CREATE_NO_WINDOW", 0) if sys.platform.startswith("win") else 0

def _run_capture(cmd, timeout=600):
    """Run cmd, capture combined output, log it, return (returncode, output)."""
    _log("$ " + " ".join(str(c) for c in cmd))
    try:
        p = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                           text=True, errors="replace", timeout=timeout,
                           creationflags=_no_window())
        out = (p.stdout or "").strip()
        _log(f"exit={p.returncode}\n{out[-4000:]}")
        return p.returncode, out
    except Exception as e:
        _log(f"FAILED to run: {e!r}")
        return -1, str(e)

def _import_ytdlp():
    try:
        importlib.invalidate_caches()
        import yt_dlp  # noqa
        return yt_dlp
    except Exception as e:
        _log(f"import yt_dlp failed: {e!r}")
        return None

def _exe_works(path):
    if not path or not os.path.isfile(path):
        return False
    rc, out = _run_capture([path, "--version"], timeout=60)
    return rc == 0 and bool(out)

def _python_candidates():
    """pythonw.exe cannot always drive pip well; prefer its python.exe sibling."""
    cands = []
    exe = sys.executable or ""
    if exe:
        base = os.path.basename(exe).lower()
        if base.startswith("pythonw"):
            sib = os.path.join(os.path.dirname(exe), "python.exe")
            if os.path.isfile(sib):
                cands.append(sib)
        cands.append(exe)
    for name in ("py", "python", "python3"):
        p = shutil.which(name)
        if p and p not in cands:
            cands.append(p)
    return cands

def _download_ytdlp_exe():
    """Last resort that needs no pip: official yt-dlp standalone into app folder."""
    url = YTDLP_EXE_URLS.get("win32" if sys.platform.startswith("win")
                             else "darwin" if sys.platform == "darwin" else "linux")
    tmp = YTDLP_EXE + ".part"
    _log(f"Downloading standalone yt-dlp from {url} -> {YTDLP_EXE}")
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "CODYGUYIND-YT-DOWNLOADER-8K"})
        with urllib.request.urlopen(req, timeout=120) as r, open(tmp, "wb") as f:
            shutil.copyfileobj(r, f, length=1024 * 256)
        if os.path.getsize(tmp) < 1_000_000:
            raise RuntimeError(f"downloaded file too small ({os.path.getsize(tmp)} bytes)")
        os.replace(tmp, YTDLP_EXE)
        if not sys.platform.startswith("win"):
            os.chmod(YTDLP_EXE, 0o755)
        if _exe_works(YTDLP_EXE):
            _log("Standalone yt-dlp OK")
            return True
        raise RuntimeError("downloaded yt-dlp did not run (--version failed)")
    except Exception as e:
        _log(f"Standalone yt-dlp download failed: {e!r}")
        try:
            os.remove(tmp)
        except Exception:
            pass
        return False

def ensure_ytdlp():
    """Make yt-dlp usable: module -> local exe -> pip (several ways) -> exe download.
    Every attempt's real output goes to yt-dlp-install.log next to the app."""
    global YTDLP_MODE, YTDLP_EXE_PATH, YTDLP_LAST_ERROR
    if YTDLP_MODE:
        return True
    with _ensure_lock:
        if YTDLP_MODE:
            return True
        errors = []
        # 1) Already installed as a Python module?
        if _import_ytdlp():
            YTDLP_MODE = "module"; _log("yt-dlp: using Python module"); return True
        # 2) Standalone exe already in the app folder / on PATH?
        for cand in (YTDLP_EXE, shutil.which(YTDLP_EXE_NAME), shutil.which("yt-dlp")):
            if cand and _exe_works(cand):
                YTDLP_MODE, YTDLP_EXE_PATH = "exe", cand
                _log(f"yt-dlp: using standalone {cand}"); return True
        # 3) pip, several ways (pythonw sibling, --user, plain, ensurepip, pip on PATH)
        pip_cmds = []
        for py in _python_candidates():
            pip_cmds.append([py, "-m", "pip", "install", "--user", "-U", "yt-dlp"])
            pip_cmds.append([py, "-m", "pip", "install", "-U", "yt-dlp"])
        for pip in ("pip", "pip3"):
            p = shutil.which(pip)
            if p:
                pip_cmds.append([p, "install", "--user", "-U", "yt-dlp"])
        seen = set()
        for cmd in pip_cmds:
            key = tuple(cmd)
            if key in seen:
                continue
            seen.add(key)
            rc, out = _run_capture(cmd)
            if _import_ytdlp():
                YTDLP_MODE = "module"; _log("yt-dlp: pip install OK"); return True
            errors.append(f"{' '.join(cmd)}\n{out[-600:]}")
            # pip itself missing? bootstrap it once, then retry --user install
            if "No module named pip" in out:
                py = cmd[0]
                _run_capture([py, "-m", "ensurepip", "--upgrade"])
                _run_capture([py, "-m", "pip", "install", "--user", "-U", "pip"])
                rc, out = _run_capture([py, "-m", "pip", "install", "--user", "-U", "yt-dlp"])
                if _import_ytdlp():
                    YTDLP_MODE = "module"; _log("yt-dlp: OK after ensurepip"); return True
                errors.append(f"after ensurepip:\n{out[-600:]}")
        # 4) No pip route worked: official standalone exe into the app folder
        if _download_ytdlp_exe():
            YTDLP_MODE, YTDLP_EXE_PATH = "exe", YTDLP_EXE
            return True
        errors.append("Standalone yt-dlp.exe download also failed (see log).")
        YTDLP_LAST_ERROR = "\n\n".join(errors)[-1800:]
        _log("yt-dlp: ALL routes failed")
        return False

def ytdlp_error_text():
    return ("yt-dlp could not be installed automatically.\n\n"
            f"Real error (full log: {LOG_FILE}):\n{YTDLP_LAST_ERROR or 'see log file'}\n\n"
            "Manual fix: open Command Prompt and run:\n"
            "    python -m pip install --user -U yt-dlp\n"
            "or download yt-dlp.exe from github.com/yt-dlp/yt-dlp/releases "
            "and put it in this app's folder, then restart the app.")

def ytdlp_info(url):
    """Video info dict via module or standalone exe (-J JSON)."""
    if not ensure_ytdlp():
        raise RuntimeError(ytdlp_error_text())
    if YTDLP_MODE == "module":
        import yt_dlp
        with yt_dlp.YoutubeDL({"quiet": True, "no_warnings": True}) as y:
            return y.extract_info(url, download=False)
    rc, out = _run_capture([YTDLP_EXE_PATH, "-J", "--no-playlist", "--no-warnings", url],
                           timeout=180)
    if rc != 0:
        raise RuntimeError(out[-1200:] or "yt-dlp info failed")
    return json.loads(out[out.index("{"):])

def speak(text):
    def run():
        try:
            if sys.platform.startswith("win"):
                subprocess.run(["powershell", "-NoProfile", "-Command",
                    "Add-Type -AssemblyName System.Speech; "
                    f"(New-Object System.Speech.Synthesis.SpeechSynthesizer).Speak('{text}')"],
                    creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0), timeout=20)
        except Exception:
            pass
    threading.Thread(target=run, daemon=True).start()

def fmt_bytes(n):
    if not n: return "0 B"
    for u in ["B", "KB", "MB", "GB"]:
        if n < 1024: return f"{n:.2f} {u}"
        n /= 1024
    return f"{n:.2f} TB"

def fmt_eta(s):
    if s is None: return "--:--:--"
    s = int(s); return f"{s//3600:02d}:{(s%3600)//60:02d}:{s%60:02d}"

class App(tk.Tk):
    W, H = 1280, 800
    def __init__(self):
        super().__init__()
        self.title(APP); self.configure(bg=BG)
        # Fit window to the actual screen (laptop 1366x768 + taskbar + DPI scaling
        # previously pushed the bottom buttons off-screen: design is 1280x800).
        sw, sh = self.winfo_screenwidth(), self.winfo_screenheight()
        fit = min(1.0, (sw - 24) / self.W, (sh - 90) / self.H)
        self.s = max(0.55, fit)
        self.geometry(f"{int(self.W*self.s)}x{int(self.H*self.s)}+10+10")
        self.minsize(900, 560)
        # Frameless: no Windows title bar/buttons - only the custom UI
        # minimise/maximise/close buttons in the NEXUS header work.
        self.overrideredirect(True)
        self._maximised = False
        self._restore_geom = None
        self._drag = None
        self._minimising = False
        self._placed = []          # (widget, x, y, w, h, base_font_size)
        self._layout_size = (0, 0)
        self.paused = self.cancelled = self.downloading = False
        self._proc = None
        self.pct = 0.0; self.speed = 0; self.eta = None; self.done_b = self.total_b = 0
        self.thread_pct = [0.0]*8; self.thumb_img = None; self.info = {}
        self.video_h = tk.IntVar(value=2160); self.audio_k = tk.StringVar(value="320")
        self.build_ui(); self.layout(); self.draw_hud(); self.tick()
        self.bind("<Configure>", self._on_configure)
        self.bind("<Map>", self._on_map)

    # ---------- frameless window controls (custom UI buttons only) ----------
    def _work_area(self):
        """Usable screen area (excludes Windows taskbar) for maximise."""
        if sys.platform.startswith("win"):
            try:
                import ctypes
                class RECT(ctypes.Structure):
                    _fields_ = [("left", ctypes.c_long), ("top", ctypes.c_long),
                                ("right", ctypes.c_long), ("bottom", ctypes.c_long)]
                r = RECT()
                if ctypes.windll.user32.SystemParametersInfoW(0x0030, 0, ctypes.byref(r), 0):
                    return r.left, r.top, r.right - r.left, r.bottom - r.top
            except Exception:
                pass
        return 0, 0, self.winfo_screenwidth(), self.winfo_screenheight()

    def win_close(self):
        self.destroy()

    def win_maximise(self):
        if self._maximised:
            if self._restore_geom:
                self.geometry(self._restore_geom)
            self._maximised = False
            self.max_btn.configure(text="□")
        else:
            self._restore_geom = self.geometry()
            x, y, w, h = self._work_area()
            self.geometry(f"{w}x{h}+{x}+{y}")
            self._maximised = True
            self.max_btn.configure(text="❐")
        self.after(50, lambda: (self.layout(), self.draw_hud()))

    def win_minimise(self):
        # overrideredirect windows cannot iconify directly on Windows:
        # temporarily restore the frame, iconify, re-apply frameless on Map.
        self._minimising = True
        self.overrideredirect(False)
        self.update_idletasks()
        self.iconify()

    def _on_map(self, event):
        if event.widget is self and self._minimising:
            self._minimising = False
            self.overrideredirect(True)
            self.after(50, lambda: (self.layout(), self.draw_hud()))

    def _drag_start(self, event):
        # Drag by the NEXUS header strip only (design y < 62).
        sy = max(self.winfo_height(), 1) / self.H
        if event.y < 62 * sy and not self._maximised:
            self._drag = (event.x_root - self.winfo_x(), event.y_root - self.winfo_y())
        else:
            self._drag = None

    def _drag_move(self, event):
        if self._drag:
            self.geometry(f"+{event.x_root - self._drag[0]}+{event.y_root - self._drag[1]}")

    def _grip_start(self, event):
        self._grip = (event.x_root, event.y_root, self.winfo_width(), self.winfo_height())

    def _grip_move(self, event):
        if getattr(self, "_grip", None) and not self._maximised:
            x0, y0, w0, h0 = self._grip
            w = max(900, w0 + event.x_root - x0); h = max(560, h0 + event.y_root - y0)
            self.geometry(f"{w}x{h}")

    # ---------- UI ----------
    def btn(self, text, cmd, fg=CYAN, bg=PANEL2, size=11):
        return tk.Button(self, text=text, command=cmd, bg=bg, fg=fg, activebackground="#16405c",
                         activeforeground="#fff", font=("Consolas", size, "bold"), relief="solid",
                         bd=1, highlightthickness=0, cursor="hand2", padx=14, pady=7)

    def _reg(self, widget, x, y, w=None, h=None, font_size=None):
        self._placed.append((widget, x, y, w, h, font_size))
        return widget

    def build_ui(self):
        self.cv = tk.Canvas(self, bg=BG, highlightthickness=0)
        self.cv.place(x=0, y=0, relwidth=1, relheight=1)
        # Custom window buttons (frameless - Windows buttons do not appear)
        self._reg(self.btn("—", self.win_minimise, fg=CYAN2, bg="#0a1e33", size=12), 1092, 10, 46, 38, 12)
        self.max_btn = self._reg(self.btn("□", self.win_maximise, fg=CYAN2, bg="#0a1e33", size=12), 1142, 10, 46, 38, 12)
        self._reg(self.btn("✕", self.win_close, fg="#fff", bg="#8a1024", size=12), 1192, 10, 46, 38, 12)
        # resize grip (frameless windows have no native resize border)
        grip = tk.Label(self, text="⤡", bg=BG, fg=CYAN, font=("Consolas", 14, "bold"), cursor="sizing")
        grip.bind("<ButtonPress-1>", self._grip_start); grip.bind("<B1-Motion>", self._grip_move)
        self._reg(grip, 1240, 760, 28, 28, 14)
        # drag window by header; double-click header toggles maximise
        self.cv.bind("<ButtonPress-1>", self._drag_start)
        self.cv.bind("<B1-Motion>", self._drag_move)
        self.cv.bind("<Double-Button-1>", lambda e: self.win_maximise() if e.y < 62 * max(self.winfo_height(), 1) / self.H else None)
        self.url = tk.Entry(self, bg="#07182b", fg=TEXT, insertbackground=CYAN,
                            font=("Consolas", max(7, int(12*self.s))), relief="solid", bd=1)
        self._reg(self.url, 55, 108, 830, 38, 12)
        self._reg(self.btn("[ PASTE ]", self.paste), 900, 108, 120, 38, 11)
        self._reg(self.btn("[ RESOLVE LINK ]", self.fetch), 1035, 108, 190, 38, 11)
        # format radios (real widgets)
        for i, (label, h) in enumerate(VIDEO_Q):
            r = tk.Radiobutton(self, text=label, variable=self.video_h, value=h, bg="#160a12", fg=TEXT,
                           selectcolor="#3a0d18", activebackground="#160a12", activeforeground=RED2,
                           font=("Consolas", max(7, int(10*self.s)), "bold"), cursor="hand2")
            self._reg(r, 70, 512+i*27, None, None, 10)
        for i, (label, k) in enumerate(AUDIO_Q):
            r = tk.Radiobutton(self, text=label, variable=self.audio_k, value=k, bg="#061826", fg=TEXT,
                           selectcolor="#0d3049", activebackground="#061826", activeforeground=CYAN2,
                           font=("Consolas", max(7, int(10*self.s)), "bold"), cursor="hand2")
            self._reg(r, 360, 512+i*27, None, None, 10)
        # Bottom action buttons: always inside the window (scaled layout below)
        self._reg(self.btn("[ DOWNLOAD MP4 ]", lambda: self.start("mp4"), fg="#fff", bg="#5c0f1e", size=12), 500, 712, 220, 48, 12)
        self._reg(self.btn("[ DOWNLOAD MP3 ]", lambda: self.start("mp3"), fg="#fff", bg="#0d3a52", size=12), 735, 712, 220, 48, 12)
        self._reg(self.btn("[ PAUSE ]", self.pause_toggle), 970, 712, 120, 48, 11)
        self._reg(self.btn("[ OPEN FOLDER ]", self.open_folder), 1105, 712, 150, 48, 11)
        self.bind("<Return>", lambda e: self.fetch())

    def _on_configure(self, event):
        if event.widget is self and (event.width, event.height) != self._layout_size:
            self.layout()
            self.draw_hud()

    def layout(self):
        """Scale the 1280x800 design to the real window size so every button
        (PASTE/RESOLVE + DOWNLOAD MP4/MP3/PAUSE/OPEN FOLDER) stays visible
        on smaller laptop screens and at Windows DPI scaling >100%."""
        w = max(self.winfo_width(), 200); h = max(self.winfo_height(), 200)
        if w <= 210 or h <= 210:  # not mapped yet: use requested geometry
            w, h = int(self.W*self.s), int(self.H*self.s)
        self._layout_size = (w, h)
        sx, sy = w / self.W, h / self.H
        self.s = min(sx, sy)
        for widget, x, y, ww, hh, fs in self._placed:
            kw = {"x": int(x*sx), "y": int(y*sy)}
            if ww: kw["width"] = max(40, int(ww*sx))
            if hh: kw["height"] = max(22, int(hh*sy))
            widget.place(**kw)
            if fs:
                try:
                    widget.configure(font=("Consolas", max(7, int(fs*self.s)), "bold"))
                except Exception:
                    pass
            widget.lift()  # never let the canvas cover a button

    def panel(self, x0, y0, x1, y1, color=CYAN, width=1):
        c = self.cv; cut = 14
        pts = [x0+cut, y0, x1-cut, y0, x1, y0+cut, x1, y1-cut, x1-cut, y1, x0+cut, y1, x0, y1-cut, x0, y0+cut]
        c.create_polygon(pts, outline=color, fill=PANEL, width=width)
        c.create_line(x0+cut, y0, x0+120, y0, fill=color, width=3)

    def draw_hud(self):
        c = self.cv; c.delete("hud")
        win_w = max(self.winfo_width(), 200); win_h = max(self.winfo_height(), 200)
        if win_w <= 210 or win_h <= 210:
            win_w, win_h = int(self.W*self.s), int(self.H*self.s)
        # header
        c.create_text(55, 34, text="◆  " + APP, anchor="w", fill=TEXT, font=("Consolas", max(7, int(17*self.s)), "bold"), tags="hud")
        c.create_line(40, 58, 1240, 58, fill=CYAN, width=1, tags="hud")
        c.create_line(1050, 58, 1240, 58, fill=RED, width=3, tags="hud")
        # url panel
        self.panel(40, 70, 1240, 162)
        c.create_text(55, 88, text="🔗 TARGET URL [STREAM SOURCE]:", anchor="w", fill=MUTED, font=("Consolas", max(7, int(10*self.s)), "bold"), tags="hud")
        # left thumbnail panel
        self.panel(40, 178, 640, 462)
        c.create_rectangle(55, 192, 625, 448, outline=CYAN, fill="#0a2038", tags="hud")
        if self.thumb_img:
            c.create_image(340, 320, image=self.thumb_img, tags="hud")
        else:
            c.create_text(340, 300, text="▶", fill=CYAN, font=("Consolas", max(7, int(54*self.s)), "bold"), tags="hud")
            c.create_text(340, 355, text="RESOLVE LINK TO LOAD PREVIEW", fill=MUTED, font=("Consolas", max(7, int(11*self.s)), "bold"), tags="hud")
        dur = self.info.get("duration") or 0
        c.create_rectangle(540, 202, 615, 230, outline=RED, fill="#2a0a12", tags="hud")
        c.create_text(577, 216, text=f"[ {dur//60:02d}:{dur%60:02d} ]" if dur else "[ --:-- ]", fill=RED2, font=("Consolas", max(7, int(11*self.s)), "bold"), tags="hud")
        c.create_rectangle(62, 412, 235, 440, outline=GREEN, fill="#06240f", tags="hud")
        c.create_text(148, 426, text="● LIVE SIGNAL: VERIFIED" if self.info else "● LIVE SIGNAL: STANDBY",
                      fill=GREEN, font=("Consolas", max(7, int(9*self.s)), "bold"), tags="hud")
        codec = self.info.get("codec", "AV1 / VP9")
        c.create_rectangle(470, 412, 615, 440, outline=MUTED, fill="#07182b", tags="hud")
        c.create_text(542, 426, text=f"CODEC: {codec}", fill=TEXT, font=("Consolas", max(7, int(9*self.s)), "bold"), tags="hud")
        title = (self.info.get("title") or "")[:72]
        if title:
            c.create_text(55, 470, text=title, anchor="w", fill=CYAN2, font=("Consolas", max(7, int(10*self.s)), "bold"), tags="hud")
        # format panels
        self.panel(40, 482, 330, 700, color=RED)
        c.create_text(60, 500, text="🎬 FORMAT: MP4 VIDEO", anchor="w", fill=RED2, font=("Consolas", max(7, int(12*self.s)), "bold"), tags="hud")
        c.create_text(60, 678, text="CONTAINER: MP4 // AUDIO BOUND", anchor="w", fill=MUTED, font=("Consolas", max(7, int(8*self.s))), tags="hud")
        self.panel(345, 482, 640, 700, color=CYAN)
        c.create_text(365, 500, text="🎵 FORMAT: MP3 AUDIO", anchor="w", fill=CYAN2, font=("Consolas", max(7, int(12*self.s)), "bold"), tags="hud")
        c.create_text(365, 678, text="FORMAT: MP3 // STEREO // 44.1 KHZ", anchor="w", fill=MUTED, font=("Consolas", max(7, int(8*self.s))), tags="hud")
        # right ring panel
        self.panel(660, 178, 1240, 700)
        self.draw_ring()
        # segmented vector bar
        c.create_text(690, 512, text="DOWNLOAD VECTOR // THREAD MATRIX", anchor="w", fill=MUTED, font=("Consolas", max(7, int(10*self.s)), "bold"), tags="hud")
        seg, x0, y0, sw = 56, 690, 528, 9
        lit = int(seg * self.pct / 100)
        for i in range(seg):
            col = CYAN if i < lit else "#12314a"
            if i >= seg-6 and i < lit: col = RED
            c.create_rectangle(x0+i*(sw+1), y0, x0+i*(sw+1)+sw, y0+14, outline="", fill=col, tags="hud")
        c.create_text(690, 560, anchor="w", fill=TEXT, font=("Consolas", max(7, int(9*self.s)), "bold"), tags="hud",
                      text=f"DATA TRANSFER: {fmt_bytes(self.done_b)} / {fmt_bytes(self.total_b)} ({self.pct:.1f}%)  //  SPEED: {fmt_bytes(self.speed)}/s  //  ETA: {fmt_eta(self.eta)}")
        c.create_text(690, 588, text="STREAM THREADS [01 - 08] ACTIVE // 100% BANDWIDTH", anchor="w", fill=MUTED, font=("Consolas", max(7, int(10*self.s)), "bold"), tags="hud")
        for i in range(8):
            col, row = i % 4, i // 4
            x, y = 690+col*140, 606+row*34
            c.create_text(x, y+7, text=str(i+1), anchor="w", fill=MUTED, font=("Consolas", max(7, int(9*self.s)), "bold"), tags="hud")
            c.create_rectangle(x+16, y, x+128, y+14, outline="#16405c", fill="#0a2038", tags="hud")
            w = 112 * min(100, self.thread_pct[i]) / 100
            if w > 0: c.create_rectangle(x+16, y, x+16+w, y+14, outline="", fill=CYAN, tags="hud")
        # status bar
        save = getattr(self, "save_path", os.path.join(os.path.expanduser("~"), "Downloads"))
        c.create_text(40, 782, anchor="w", fill=MUTED, font=("Consolas", max(7, int(9*self.s))), tags="hud",
                      text=f"SYSTEM: CONNECTED  //  BANDWIDTH: OPTIMAL  //  SAVE PATH: {save}  //  click status to change folder")

        # scale design coords (1280x800) to the actual window
        c.scale("hud", 0, 0, win_w/self.W, win_h/self.H)
        for widget, *_ in self._placed:
            widget.lift()

    def draw_ring(self):
        c = self.cv; cx, cy, r = 950, 340, 128
        for rr, col, wdt in [(r+26, "#16405c", 1), (r+12, "#12314a", 6), (r-22, "#12314a", 4)]:
            c.create_oval(cx-rr, cy-rr, cx+rr, cy+rr, outline=col, width=wdt, tags="hud")
        for a in range(0, 360, 6):  # ticks
            rad = math.radians(a); r1 = r+34; r2 = r+42 if a % 30 == 0 else r+38
            c.create_line(cx+r1*math.cos(rad), cy+r1*math.sin(rad), cx+r2*math.cos(rad), cy+r2*math.sin(rad),
                          fill="#2a6a8a", tags="hud")
        if self.pct > 0:
            c.create_arc(cx-r, cy-r, cx+r, cy+r, start=90, extent=-3.6*self.pct, style="arc",
                         outline=CYAN, width=14, tags="hud")
            c.create_arc(cx-(r-22), cy-(r-22), cx+(r-22), cy+(r-22), start=90, extent=-3.6*self.pct,
                         style="arc", outline=RED, width=4, tags="hud")
        c.create_text(cx, cy-28, text=f"{self.pct:.1f}%", fill=CYAN2, font=("Consolas", max(7, int(40*self.s)), "bold"), tags="hud")
        c.create_text(cx, cy+14, text="COMPLETED", fill=TEXT, font=("Consolas", max(7, int(13*self.s)), "bold"), tags="hud")
        c.create_text(cx, cy+42, text=f"SPEED: {fmt_bytes(self.speed)}/s", fill=MUTED, font=("Consolas", max(7, int(11*self.s))), tags="hud")
        c.create_text(cx, cy+64, text=f"ETA: {fmt_eta(self.eta)}", fill=MUTED, font=("Consolas", max(7, int(11*self.s))), tags="hud")

    def tick(self):
        if self.downloading and not self.paused:
            for i in range(8):
                self.thread_pct[i] = max(0, min(100, self.pct + ((i*13) % 17) - 8))
            self.draw_hud()
        self.after(400, self.tick)

    # ---------- actions ----------
    def paste(self):
        try:
            self.url.delete(0, "end"); self.url.insert(0, self.clipboard_get().strip())
        except Exception:
            pass

    def open_folder(self):
        d = filedialog.askdirectory(initialdir=getattr(self, "save_path", os.path.expanduser("~")))
        if d:
            self.save_path = d; self.draw_hud()
        else:
            p = getattr(self, "save_path", os.path.join(os.path.expanduser("~"), "Downloads"))
            os.makedirs(p, exist_ok=True)
            if sys.platform.startswith("win"): os.startfile(p)  # noqa

    def fetch(self):
        url = self.url.get().strip()
        if not url: messagebox.showwarning(APP, "Paste a YouTube URL first"); return
        threading.Thread(target=self._fetch, args=(url,), daemon=True).start()

    def _fetch(self, url):
        try:
            info = ytdlp_info(url)
            fmts = info.get("formats", [])
            codec = "AV1 / VP9"
            for f in fmts:
                vc = (f.get("vcodec") or "").lower()
                if vc.startswith("av01"): codec = "AV1"; break
                if vc.startswith("vp9"): codec = "VP9"
            self.info = {"title": info.get("title", "?"), "duration": info.get("duration") or 0, "codec": codec}
            thumb = info.get("thumbnail")
            if thumb:
                try:
                    data = urllib.request.urlopen(thumb, timeout=10).read()
                    from PIL import Image, ImageTk
                    im = Image.open(io.BytesIO(data)).convert("RGB"); im.thumbnail((570, 256))
                    self.after(0, lambda: (setattr(self, "thumb_img", ImageTk.PhotoImage(im)), self.draw_hud()))
                    return
                except Exception:
                    pass
            self.after(0, self.draw_hud)
        except Exception as e:
            self.after(0, lambda: messagebox.showerror(APP, f"Resolve failed: {e}"))

    def hook(self, d):
        if self.cancelled: raise Exception("Cancelled by user")
        while self.paused and not self.cancelled: time.sleep(0.3)
        if d["status"] == "downloading":
            self.total_b = d.get("total_bytes") or d.get("total_bytes_estimate") or 0
            self.done_b = d.get("downloaded_bytes", 0)
            self.pct = (self.done_b/self.total_b*100) if self.total_b else 0
            self.speed = d.get("speed") or 0; self.eta = d.get("eta")
            self.after(0, self.draw_hud)

    def start(self, kind):
        url = self.url.get().strip()
        if not url: messagebox.showwarning(APP, "Paste a YouTube URL first"); return
        if self.downloading: return
        self.downloading = True; self.paused = self.cancelled = False; self.pct = 0
        speak("Downloading started"); messagebox.showinfo(APP, "Downloading started")
        threading.Thread(target=self._download, args=(url, kind), daemon=True).start()

    def _download_exe(self, url, kind, save):
        """Download via standalone yt-dlp.exe, parsing --newline progress."""
        tmpl = os.path.join(save, "%(title)s.%(ext)s")
        args = [YTDLP_EXE_PATH, "--no-playlist", "--continue", "--newline",
                "--progress", "-o", tmpl]
        if kind == "mp3":
            args += ["-x", "--audio-format", "mp3",
                     "--audio-quality", f"{self.audio_k.get()}K"]
        else:
            h = self.video_h.get()
            args += ["-f", f"bestvideo[height<={h}]+bestaudio/best[height<={h}]",
                     "--merge-output-format", "mp4"]
        args.append(url)
        _log("$ " + " ".join(args))
        self._proc = subprocess.Popen(args, stdout=subprocess.PIPE,
                                      stderr=subprocess.STDOUT, text=True,
                                      errors="replace", creationflags=_no_window())
        tail = []
        pat = re.compile(r"\[download\]\s+([\d.]+)% of ~?\s*([\d.]+)(KiB|MiB|GiB|B)"
                         r"(?: at\s+([\d.]+)(KiB|MiB|GiB|B)/s)?(?: ETA ([\d:]+))?")
        mult = {"B": 1, "KiB": 1024, "MiB": 1024**2, "GiB": 1024**3}
        for line in self._proc.stdout:
            tail.append(line.rstrip()); tail = tail[-30:]
            if self.cancelled:
                self._proc.terminate(); break
            m = pat.search(line)
            if m:
                self.pct = float(m.group(1))
                self.total_b = float(m.group(2)) * mult[m.group(3)]
                self.done_b = self.total_b * self.pct / 100
                if m.group(4):
                    self.speed = float(m.group(4)) * mult[m.group(5)]
                if m.group(6):
                    parts = [int(x) for x in m.group(6).split(":")]
                    self.eta = sum(v * 60 ** i for i, v in enumerate(reversed(parts)))
                self.after(0, self.draw_hud)
        rc = self._proc.wait()
        self._proc = None
        if self.cancelled:
            raise Exception("Cancelled")
        if rc != 0:
            raise RuntimeError("\n".join(tail[-8:]) or f"yt-dlp exited {rc}")

    def _download(self, url, kind):
        try:
            if not ensure_ytdlp():
                raise RuntimeError(ytdlp_error_text())
            save = getattr(self, "save_path", os.path.join(os.path.expanduser("~"), "Downloads"))
            os.makedirs(save, exist_ok=True)
            if YTDLP_MODE == "exe":
                self._download_exe(url, kind, save)
            else:
                import yt_dlp
                if kind == "mp3":
                    opts = {"format": "bestaudio/best",
                            "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "mp3",
                                                "preferredquality": self.audio_k.get()}]}
                else:
                    h = self.video_h.get()
                    opts = {"format": f"bestvideo[height<={h}]+bestaudio/best[height<={h}]",
                            "merge_output_format": "mp4"}
                opts.update({"outtmpl": os.path.join(save, "%(title)s.%(ext)s"),
                             "progress_hooks": [self.hook], "noplaylist": True, "continuedl": True})
                with yt_dlp.YoutubeDL(opts) as y: y.download([url])
            if self.cancelled: raise Exception("Cancelled")
            self.pct = 100; self.thread_pct = [100]*8; self.after(0, self.draw_hud)
            speak("Downloading completed")
            self.after(0, lambda: messagebox.showinfo(APP, "Completed"))
        except Exception as e:
            speak("Download failed")
            self.after(0, lambda e=e: messagebox.showerror(APP, f"Download failed: {e}"))
        finally:
            self.downloading = False
            self._proc = None

    def pause_toggle(self):
        self.paused = not self.paused
        proc = getattr(self, "_proc", None)
        if proc and proc.poll() is None and sys.platform.startswith("win"):
            try:  # suspend/resume the standalone yt-dlp.exe process
                import ctypes
                handle = ctypes.windll.kernel32.OpenProcess(0x0800, False, proc.pid)
                if handle:
                    fn = ctypes.windll.ntdll.NtSuspendProcess if self.paused \
                        else ctypes.windll.ntdll.NtResumeProcess
                    fn(handle); ctypes.windll.kernel32.CloseHandle(handle)
            except Exception:
                pass

if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--check-ytdlp":
        ok = ensure_ytdlp()
        print("yt-dlp ok:", ok, "mode:", YTDLP_MODE, "exe:", YTDLP_EXE_PATH)
        if not ok:
            print(ytdlp_error_text())
        sys.exit(0 if ok else 1)
    elif len(sys.argv) > 2 and sys.argv[1] == "--info":
        i = ytdlp_info(sys.argv[2])
        print(i.get("title"), i.get("duration"),
              sorted({f.get("height") for f in i.get("formats", []) if f.get("height")}, reverse=True),
              "thumb:", bool(i.get("thumbnail")))
    else:
        App().mainloop()
