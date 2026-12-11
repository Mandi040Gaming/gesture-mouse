"""
╔═══════════════════════════════════════════════════════════╗
║   GESTURE MOUSE CONTROLLER  v3.0                         ║
╠═══════════════════════════════════════════════════════════╣
║  GESTEN                                                  ║
║   ☝  Zeigefinger         → Maus bewegen                 ║
║   ✌  Zeige + Mittel      → Linksklick                   ║
║   👌  OK-Geste            → Doppelklick                  ║
║   🤙  Daumen + Pinky      → Rechtsklick                  ║
║   ✊  Faust               → Drag & Drop                  ║
║   🖐  Offene Hand         → Scrollen                     ║
║   🤘  3 Finger (3s)       → Screenshot                   ║
║   🤟  Daumen+Zeige+Pinky  → Maus-Suche (Wiggle)          ║
║   ✋  4 Finger             → Zoom In/Out                  ║
║   🖕  Mittelfinger         → Fenster wechseln (Alt+Tab)  ║
╠═══════════════════════════════════════════════════════════╣
║  HOTKEYS                                                 ║
║   F8  → Overlay ein/aus                                 ║
║   F9  → Pause / Fortsetzen                              ║
║   F10 → Beenden                                         ║
╚═══════════════════════════════════════════════════════════╝
"""

# Mediapipe Warnungen unterdrücken
import os
os.environ["GLOG_minloglevel"] = "3"
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"

import sys, urllib.request, threading, time, math, collections, datetime, uuid
from pathlib import Path
from app_options import parse_options, DEFAULT_SCREENSHOTS
from settings import load_store, save_store, GESTURES
from gesture_core import suggest_calibration, hand_matches
from i18n import tr, gesture_label, gesture_name
from version import __version__
UI_LANGUAGE = "de"
from model_manager import ensure_model as download_model
from gesture_core import AdaptiveMouse, should_release_drag, allowed_gesture, GestureLatch, scroll_steps

import cv2
import numpy as np
import tkinter as tk
from tkinter import ttk, messagebox


# ── pyautogui ───────────────────────────────────────────────────
try:
    import pyautogui
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE    = 0
    SCR_W, SCR_H = pyautogui.size()
    HAS_GUI = True
except Exception as exc:
    print(f"Maussteuerung nicht verfügbar: {exc}", file=sys.stderr)
    HAS_GUI = False
    SCR_W, SCR_H = 1920, 1080

# ── keyboard ────────────────────────────────────────────────────
try:
    import keyboard
    HAS_KB = True
except Exception as exc:
    print(f"Globale Hotkeys nicht verfügbar: {exc}", file=sys.stderr)
    HAS_KB = False

# ── MediaPipe Tasks API ─────────────────────────────────────────
from mediapipe.tasks.python.vision import HandLandmarker, HandLandmarkerOptions, RunningMode
from mediapipe.tasks.python.core.base_options import BaseOptions
import mediapipe as mp

# ═══════════════════════════════════════════════════════════════
#  KONFIGURATION
# ═══════════════════════════════════════════════════════════════
MODEL_PATH  = (os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "GestureMouse", "hand_landmarker.task")
               if getattr(sys, "frozen", False) else
               os.path.join(os.path.dirname(os.path.abspath(__file__)), "hand_landmarker.task"))
MODEL_URL   = ("https://storage.googleapis.com/mediapipe-models/"
               "hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task")

# Kamera – ERWEITERTER Erkennungsbereich
FRAME_W     = 1280   # Höhere Auflösung → mehr Bereich
FRAME_H     = 720
CAM_MARGIN  = 0.04   # 4% – fast kein Rand, maximaler Erkennungsbereich

# Bewegungsfilter
DEAD_ZONE       = 0.015  # größere Totzone = weniger Zittern
SENSITIVITY     = 0.39   # Haupthebel Mausgeschwindigkeit

# Gesten-Timing
SCROLL_SPEED    = 35
GESTURE_FRAMES  = 5
SCREENSHOT_HOLD = 3.0
ZOOM_SPEED      = 0.08

FONT = cv2.FONT_HERSHEY_SIMPLEX

TIP   = [4, 8, 12, 16, 20]
JOINT = [3, 6, 10, 14, 18]

HAND_CONNECTIONS = [
    (0,1),(1,2),(2,3),(3,4),
    (0,5),(5,6),(6,7),(7,8),
    (5,9),(9,10),(10,11),(11,12),
    (9,13),(13,14),(14,15),(15,16),
    (13,17),(17,18),(18,19),(19,20),
    (0,17),
]

# ═══════════════════════════════════════════════════════════════
#  MODELL
# ═══════════════════════════════════════════════════════════════
def ensure_model(cb=None, language="de"):
    return download_model(MODEL_PATH, MODEL_URL, cb, language)

# ═══════════════════════════════════════════════════════════════
#  KAMERA-AUSWAHL GUI
# ═══════════════════════════════════════════════════════════════
def find_cameras(max_test=8):
    found = []
    for i in range(max_test):
        be  = cv2.CAP_DSHOW if sys.platform == "win32" else cv2.CAP_ANY
        cap = cv2.VideoCapture(i, be)
        if cap.isOpened():
            ret, _ = cap.read()
            if ret:
                # Auflösung ermitteln
                w = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
                h = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
                found.append((i, w, h))
        cap.release()
    return found

def camera_selector_gui(language="de"):
    translate = lambda key, **kw: tr(language, key, **kw)
    selected = [None]
    root = tk.Tk()
    root.title(f"Gesture Mouse v{__version__}")
    root.resizable(False, False)
    root.configure(bg="#07070f")
    w, h = 520, 450
    root.update_idletasks()
    root.geometry(f"{w}x{h}+{(root.winfo_screenwidth()-w)//2}+{(root.winfo_screenheight()-h)//2}")

    st = ttk.Style(root)
    st.theme_use("clam")
    for n in ["TFrame","TLabel","TRadiobutton"]:
        st.configure(n, background="#07070f")
    st.configure("TLabel",       foreground="#b0b0d0", font=("Segoe UI",11))
    st.configure("H.TLabel",     background="#07070f", foreground="#4477ff",
                                 font=("Segoe UI",17,"bold"))
    st.configure("S.TLabel",     background="#07070f", foreground="#6666aa",
                                 font=("Segoe UI",10,"italic"))
    st.configure("TRadiobutton", foreground="#b0b0d0", font=("Segoe UI",11))
    st.map("TRadiobutton",
           background=[("active","#07070f")], foreground=[("active","#4477ff")])
    st.configure("Go.TButton", background="#112255", foreground="#ffffff",
                 font=("Segoe UI",11,"bold"), padding=(16,8))
    st.map("Go.TButton", background=[("active","#1a3580")])
    st.configure("No.TButton", background="#221015", foreground="#cc8888",
                 font=("Segoe UI",11), padding=(16,8))
    st.map("No.TButton", background=[("active","#3a1525")])

    # Gradient-Banner
    cnv = tk.Canvas(root, width=w, height=64, bg="#07070f", highlightthickness=0)
    cnv.pack()
    for i in range(w):
        t  = i/w
        r,g,b = int(10+25*t), int(5+15*t), int(40+80*t)
        cnv.create_line(i,0,i,64, fill=f"#{r:02x}{g:02x}{b:02x}")
    cnv.create_text(w//2,32, text=f"🖱  GESTURE MOUSE  v{__version__}",
                    fill="#88bbff", font=("Segoe UI",15,"bold"))

    ttk.Label(root, text=translate("camera_intro"),
              style="S.TLabel").pack(pady=(3,2))
    tk.Frame(root, height=1, bg="#1a1a33").pack(fill="x", padx=20, pady=6)

    # Hotkey-Leiste
    hkf = tk.Frame(root, bg="#0c0c20")
    hkf.pack(fill="x", padx=20)
    for key, desc, col in [("F8","Overlay","#4466cc"),("F9","Pause","#44aa66"),("F10",translate("exit"),"#cc4444")]:
        f = tk.Frame(hkf, bg="#0c0c20")
        f.pack(side="left", expand=True, padx=4, pady=5)
        tk.Label(f, text=f" {key} ", bg=col, fg="#ffffff",
                 font=("Segoe UI",10,"bold"), padx=4, pady=1).pack(side="left")
        tk.Label(f, text=f"  {desc}", bg="#0c0c20", fg="#7788aa",
                 font=("Segoe UI",10)).pack(side="left")

    tk.Frame(root, height=1, bg="#1a1a33").pack(fill="x", padx=20, pady=6)

    status_var = tk.StringVar(value=translate("initializing"))
    status_lbl = ttk.Label(root, textvariable=status_var, style="S.TLabel")
    status_lbl.pack()

    cam_var    = tk.IntVar(value=-1)
    radio_frame = ttk.Frame(root)
    radio_frame.pack(pady=4, fill="x", padx=30)

    def do_init():
        def upd(t): root.after(0, lambda: status_var.set(t))
        if not ensure_model(upd, language):
            root.after(0, lambda: messagebox.showerror(translate("error"),
                translate("model_failed")+MODEL_URL))
            return
        upd(translate("search_cameras"))
        cams = find_cameras()
        def fill():
            if cams:
                status_var.set(translate("camera_ready", count=len(cams)))
                for (idx, cw, ch) in cams:
                    ttk.Radiobutton(radio_frame,
                        text=f"  {translate('camera')} {idx}   ({cw}×{ch})",
                        variable=cam_var, value=idx).pack(anchor="w", pady=2)
                cam_var.set(cams[0][0])
            else:
                status_var.set("❌  " + translate("no_camera"))
        root.after(0, fill)
    threading.Thread(target=do_init, daemon=True).start()

    btn = ttk.Frame(root)
    btn.pack(pady=16)
    def on_start():
        if cam_var.get()==-1:
            messagebox.showinfo(translate("wait"),translate("please_wait")); return
        if not os.path.exists(MODEL_PATH):
            messagebox.showerror(translate("error"),translate("model_missing")); return
        selected[0]=cam_var.get(); root.destroy()
    def on_cancel(): root.destroy()
    ttk.Button(btn, text="▶  " + translate("start"),   command=on_start,  style="Go.TButton").grid(row=0,column=0,padx=8)
    ttk.Button(btn, text="✖  " + translate("cancel"), command=on_cancel, style="No.TButton").grid(row=0,column=1,padx=8)
    root.protocol("WM_DELETE_WINDOW", on_cancel)
    root.mainloop()
    return selected[0]

# ═══════════════════════════════════════════════════════════════
#  ADAPTIVE MAUSBEWEGUNG mit Bewegungsvorhersage
# ═══════════════════════════════════════════════════════════════
# ═══════════════════════════════════════════════════════════════
#  GESTEN-ERKENNUNG
# ═══════════════════════════════════════════════════════════════
def get_lm(result, idx):
    return result.hand_landmarks[0][idx].x, result.hand_landmarks[0][idx].y

def dist2d(a, b):
    return math.hypot(a[0]-b[0], a[1]-b[1])

def fingers_up(result):
    """
    Zuverlässige Fingerkennung.
    Jeder Finger: Tip-y muss deutlich über DIP-Gelenk-y sein.
    Daumen: Tip-x vs IP-Gelenk-x (seitwärts).
    Gibt [daumen, zeige, mittel, ring, pinky] zurück (0/1).
    """
    lms = result.hand_landmarks[0]

    # Handseite bestimmen: Handgelenk links/rechts
    # Nach cv2.flip(frame,1): linke Seite = rechte Hand
    # The input image is mirrored, as expected by MediaPipe handedness.
    # Fall back to palm geometry, which does not depend on screen position.
    handedness = getattr(result, "handedness", None)
    if handedness and handedness[0]:
        is_right_hand = handedness[0][0].category_name == "Right"
    else:
        is_right_hand = lms[5].x < lms[17].x

    up = []

    # ── Daumen ──────────────────────────────────────────────────
    # Tip (4) vs IP-Gelenk (3): x-Achse
    # Rechte Hand gespiegelt: Tip muss links von IP sein
    if is_right_hand:
        up.append(1 if lms[4].x < lms[3].x - 0.02 else 0)
    else:
        up.append(1 if lms[4].x > lms[3].x + 0.02 else 0)

    # ── Zeigefinger: Tip(8) vs PIP(6) ───────────────────────────
    up.append(1 if lms[8].y < lms[6].y - 0.02 else 0)

    # ── Mittelfinger: Tip(12) vs PIP(10) ────────────────────────
    up.append(1 if lms[12].y < lms[10].y - 0.02 else 0)

    # ── Ringfinger: Tip(16) vs PIP(14) ──────────────────────────
    up.append(1 if lms[16].y < lms[14].y - 0.02 else 0)

    # ── Kleiner Finger: Tip(20) vs PIP(18) ──────────────────────
    up.append(1 if lms[20].y < lms[18].y - 0.02 else 0)

    return up  # [daumen, zeige, mittel, ring, pinky]


def classify_gesture(result):
    """
    Saubere Gestenerkennung — prüft exakte Finger-Kombination.
    Reihenfolge: spezifischste zuerst.
    """
    if not result.hand_landmarks:
        return "KEINE"

    lms = result.hand_landmarks[0]
    D, Z, M, R, P = fingers_up(result)  # daumen, zeige, mittel, ring, pinky

    # Normierungsfaktor: Abstand Zeige-MCP (5) → Pinky-MCP (17)
    hand_w = max(0.05, abs(lms[5].x - lms[17].x))

    # Abstände (normiert) für Pinch-Gesten
    ti = math.hypot(lms[4].x-lms[8].x, lms[4].y-lms[8].y) / hand_w

    # ── 0 Finger: Faust ─────────────────────────────────────────
    if (D,Z,M,R,P) == (0,0,0,0,0):
        return "FAUST"

    # ── 5 Finger: Offene Hand (Scrollen) ────────────────────────
    if (D,Z,M,R,P) == (1,1,1,1,1):
        return "OFFEN"

    # ── OK: Pinch Daumen+Zeige, Mittel+Ring+Pinky oben ──────────
    if ti < 0.55 and M==1 and R==1 and P==1:
        return "OK"

    # ── Zeigefinger: nur Zeige oben ─────────────────────────────
    if (D,Z,M,R,P) == (0,1,0,0,0):
        return "ZEIGE"

    # ── Zwei Finger: Zeige+Mittel, Rest unten ───────────────────
    if (D,Z,M,R,P) == (0,1,1,0,0):
        return "ZWEI"

    # ── Shaka: Daumen+Pinky, Rest unten ─────────────────────────
    if (D,Z,M,R,P) == (1,0,0,0,1):
        return "SHAKA"

    # ── Maus-Suche: Daumen+Zeige+Pinky (Spider-Man) ─────────────
    if (D,Z,M,R,P) == (1,1,0,0,1):
        return "SUCHE"

    # ── Screenshot: Zeige+Mittel+Ring, Daumen+Pinky unten ───────
    if (D,Z,M,R,P) == (0,1,1,1,0):
        return "DREI"

    # ── Zoom: 4 Finger, Daumen unten ────────────────────────────
    if (D,Z,M,R,P) == (0,1,1,1,1):
        return "VIER"

    # ── Alt+Tab: nur Mittelfinger ────────────────────────────────
    if (D,Z,M,R,P) == (0,0,1,0,0):
        return "MITTEL"

    # ── Kopieren: Daumen+Zeige+Mittel ───────────────────────────
    if (D,Z,M,R,P) == (1,1,1,0,0):
        return "KOPIEREN"

    # ── Einfügen: Daumen+Ring+Pinky ─────────────────────────────
    if (D,Z,M,R,P) == (1,0,0,1,1):
        return "EINFUEGEN"

    # ── Rückgängig: Daumen+Zeige (L-Form, kein Pinch) ───────────
    if (D,Z,M,R,P) == (1,1,0,0,0) and ti > 0.8:
        return "UNDO"

    # ── Alles speichern: Daumen+Mittel+Ring+Pinky ───────────────
    if (D,Z,M,R,P) == (1,0,1,1,1):
        return "SPEICHERN"

    return "UNBEKANNT"


# ═══════════════════════════════════════════════════════════════
#  MAUS-SUCHE (Wiggle-Effekt)
# ═══════════════════════════════════════════════════════════════
def perform_mouse_wiggle(cancel=None):
    """Maus macht Kreis-Muster UND zeigt Overlay direkt am Mauszeiger."""
    if not HAS_GUI: return

    # Overlay-Fenster am Mauszeiger (via tkinter, immer vorne)
    overlay_done = [False]
    def show_overlay():
        try:
            import tkinter as _tk
            cx0, cy0 = pyautogui.position()
            ow = _tk.Tk()
            ow.overrideredirect(True)
            ow.attributes("-topmost", True)
            ow.attributes("-alpha", 0.88)
            ow.configure(bg="#1a0a00")
            sz = 160
            ow.geometry(f"{sz}x44+{max(0,cx0-sz//2)}+{max(0,cy0-60)}")
            lbl = _tk.Label(ow, text="🔍  " + tr(UI_LANGUAGE, "find_mouse"),
                            bg="#1a0a00", fg="#ffc832",
                            font=("Segoe UI", 11, "bold"))
            lbl.pack(expand=True, fill="both")
            # Auto-close nach 1.5s
            ow.after(1500, ow.destroy)
            ow.mainloop()
        except Exception:
            pass
        overlay_done[0] = True

    import threading as _thr
    _thr.Thread(target=show_overlay, daemon=True).start()

    # Maus-Kreis
    cx, cy = pyautogui.position()
    r, steps = 50, 20
    for i in range(steps+1):
        if cancel is not None and cancel.is_set():
            return
        angle = (i / steps) * 2 * math.pi
        nx = cx + int(r * math.cos(angle))
        ny = cy + int(r * math.sin(angle))
        pyautogui.moveTo(nx, ny, duration=0.015)
    if cancel is None or not cancel.is_set():
        pyautogui.moveTo(cx, cy, duration=0.05)

# ═══════════════════════════════════════════════════════════════
#  VISUALISIERUNG
# ═══════════════════════════════════════════════════════════════
COLORS = {
    "ZEIGE":    (0, 255, 120),
    "ZWEI":     (0, 200, 255),
    "OK":       (255, 100, 200),
    "SHAKA":    (255, 160, 40),
    "FAUST":    (80,  80,  255),
    "OFFEN":    (255, 220, 0),
    "DREI":     (0,  230, 230),
    "VIER":     (200, 80, 255),
    "MITTEL":   (255, 100, 100),
    "SUCHE":    (255, 200, 50),
    "UNBEKANNT":(100, 100, 100),
    "KEINE":    (50,  50,  50),
}
LABELS = {
    "ZEIGE":    "Bewegen",
    "ZWEI":     "Linksklick",
    "OK":       "Doppelklick",
    "SHAKA":    "Rechtsklick",
    "FAUST":    "Drag & Drop",
    "OFFEN":    "Scrollen",
    "DREI":     "Screenshot (3s halten)",
    "VIER":     "Zoom",
    "MITTEL":   "Alt+Tab",
    "SUCHE":    "Maus suchen (Wiggle)",
    "UNBEKANNT":"Warte...",
    "KEINE":    "Keine Hand",
}
CONTROLS_LIST = [
    ("Zeigefinger",         "Maus bewegen",              (0,255,120)),
    ("Zeige + Mittel",      "Linksklick",                (0,200,255)),
    ("OK-Geste",            "Doppelklick",               (255,100,200)),
    ("Daumen + Pinky",      "Rechtsklick",               (255,160,40)),
    ("Faust",               "Drag & Drop",               (80,80,255)),
    ("Offene Hand",         "Scrollen",                  (255,220,0)),
    ("3 Finger (3s)",       "Screenshot",                (0,230,230)),
    ("4 Finger",            "Zoom In/Out",               (200,80,255)),
    ("Mittelfinger",        "Alt+Tab",                   (255,100,100)),
    ("Daumen+Zeige+Pinky",  "Maus suchen (Wiggle)",      (255,200,50)),
    ("","",""),
    ("F8",                  "Overlay ein/aus",           (80,80,200)),
    ("F9",                  "Pause",                     (80,180,80)),
    ("F10",                 "Beenden",                   (200,60,60)),
]

def ar(frame, x1, y1, x2, y2, color=(0,0,0), a=0.78):
    ov = frame.copy()
    cv2.rectangle(ov,(x1,y1),(x2,y2),color,-1)
    cv2.addWeighted(ov,a,frame,1-a,0,frame)

def draw_badge(frame, gesture, drag, paused, ss_pct):
    c = COLORS.get(gesture,(100,100,100))
    l = gesture_label(UI_LANGUAGE, gesture)
    if paused: l, c = tr(UI_LANGUAGE, "paused"), (180,180,50)
    ar(frame, 6,6, 270,58,(5,5,15))
    cv2.rectangle(frame,(6,6),(270,58),c,2)
    cv2.putText(frame,l,(14,39),FONT,0.80,c,2,cv2.LINE_AA)
    if drag:
        cv2.circle(frame,(253,28),8,(80,80,255),-1)
        cv2.putText(frame,"DRAG",(237,49),FONT,0.37,(150,150,255),1,cv2.LINE_AA)
    if ss_pct > 0:
        bw = int(264*ss_pct)
        cv2.rectangle(frame,(6,58),(6+bw,63),(0,220,220),-1)

# ═══════════════════════════════════════════════════════════════
#  STEUERUNGS-FENSTER (separates PyQt5-Fenster, immer oben)
# ═══════════════════════════════════════════════════════════════
from PyQt5.QtWidgets import QApplication, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame
from PyQt5.QtCore import Qt, QTimer, pyqtSignal, QObject
from PyQt5.QtGui import QFont
HAS_QT = True


def draw_skeleton(frame, result, gesture, fw, fh):
    if not result.hand_landmarks: return
    lms = result.hand_landmarks[0]
    pts = [(int(l.x*fw), int(l.y*fh)) for l in lms]
    gc  = COLORS.get(gesture,(80,200,120))
    HAND_CONNECTIONS_LOCAL = [
        (0,1),(1,2),(2,3),(3,4),
        (0,5),(5,6),(6,7),(7,8),
        (5,9),(9,10),(10,11),(11,12),
        (9,13),(13,14),(14,15),(15,16),
        (13,17),(17,18),(18,19),(19,20),
        (0,17),
    ]
    for a,b in HAND_CONNECTIONS_LOCAL:
        pa, pb = pts[a], pts[b]
        mix = tuple(int((gc[j]*0.6 + [30,120,60][j]*0.4)) for j in range(3))
        cv2.line(frame,pa,pb,mix,2,cv2.LINE_AA)
    for i,p in enumerate(pts):
        if i in TIP:
            cv2.circle(frame,p,7,gc,-1)
            cv2.circle(frame,p,7,(255,255,255),1)
        else:
            cv2.circle(frame,p,4,(160,160,180),-1)

def draw_trail(frame, trail, fw, fh):
    if len(trail)<2: return
    pts = list(trail)
    for i in range(1,len(pts)):
        a = i/len(pts)
        col = (int(20*a), int(160+95*a), 255)
        x1,y1 = int(pts[i-1][0]*fw), int(pts[i-1][1]*fh)
        x2,y2 = int(pts[i][0]*fw),   int(pts[i][1]*fh)
        cv2.line(frame,(x1,y1),(x2,y2),col,max(1,int(a*3)),cv2.LINE_AA)

def draw_click_flash(frame, n):
    if n<=0: return
    ov = frame.copy()
    cv2.rectangle(ov,(0,0),(frame.shape[1],frame.shape[0]),(200,225,255),-1)
    cv2.addWeighted(ov,0.18*(n/6),frame,1-0.18*(n/6),0,frame)

def draw_zoom_indicator(frame, zoom_level, fw, fh):
    if zoom_level == 0: return
    bx, by, bw, bh2 = fw//2-60, fh-45, 120, 12
    ar(frame,bx-2,by-2,bx+bw+2,by+bh2+2,(5,5,15))
    cv2.rectangle(frame,(bx,by),(bx+bw,by+bh2),(40,40,80),-1)
    fill = int(bw * min(1.0, max(0.0, (zoom_level+3)/6)))
    col  = (80,200,255) if zoom_level>=0 else (255,150,80)
    cv2.rectangle(frame,(bx,by),(bx+fill,by+bh2),col,-1)
    cv2.putText(frame,f"ZOOM {zoom_level:+.1f}x",(bx+bw//2-25,by-4),
                FONT,0.38,(150,200,255),1,cv2.LINE_AA)

def draw_no_hand(frame, n, fw, fh):
    if n<12: return
    a = min(0.35,(n-12)*0.018)
    ov = frame.copy()
    cv2.rectangle(ov,(0,0),(fw,fh),(15,8,35),-1)
    cv2.addWeighted(ov,a,frame,1-a,0,frame)
    if n>25:
        cv2.putText(frame,tr(UI_LANGUAGE, "no_hand"),
                    (fw//2-130,fh//2),FONT,0.95,(70,70,150),2,cv2.LINE_AA)

def draw_screenshot_overlay(frame, pct, fw, fh):
    if pct<=0: return
    ov = frame.copy()
    cv2.rectangle(ov,(0,0),(fw,fh),(0,210,210),-1)
    cv2.addWeighted(ov,0.10*pct,frame,1-0.10*pct,0,frame)
    cv2.putText(frame,f"Screenshot {int(pct*100)}%",
                (fw//2-130,fh//2),FONT,1.1,(0,230,230),2,cv2.LINE_AA)

def draw_wiggle_indicator(frame, active, fw, fh):
    if not active: return
    import math as _math
    cx, cy = fw//2, fh//2
    t = time.time()*8
    r = 30 + int(10*_math.sin(t))
    cv2.circle(frame,(cx,cy),r,(255,200,50),2,cv2.LINE_AA)
    cv2.putText(frame,"WIGGLE – Maus suchen",
                (cx-130,cy-r-10),FONT,0.75,(255,200,50),2,cv2.LINE_AA)

def draw_hand_zone(frame, fw, fh):
    """Zeigt den Erkennungsbereich (gestrichelter Rahmen)."""
    m  = CAM_MARGIN
    x1 = int(m*fw); y1 = int(m*fh)
    x2 = fw-x1;     y2 = fh-y1
    dash, gap = 14, 6
    col = (40,40,80)
    for x in range(x1, x2, dash+gap):
        cv2.line(frame,(x,y1),(min(x+dash,x2),y1),col,1)
        cv2.line(frame,(x,y2),(min(x+dash,x2),y2),col,1)
    for y in range(y1, y2, dash+gap):
        cv2.line(frame,(x1,y),(x1,min(y+dash,y2)),col,1)
        cv2.line(frame,(x2,y),(x2,min(y+dash,y2)),col,1)

def draw_status_bar(frame, mx, my, drag, fps, paused, cam, fw, fh):
    ar(frame,0,fh-22,fw,fh,(4,4,12))
    col_fps = (0,210,70) if fps>=24 else (0,170,255) if fps>=15 else (60,60,240)
    base = (f"CAM:{cam}  POS:({mx},{my})  "
            f"DRAG:{'ON' if drag else 'OFF'}  "
            f"{'PAUSE  ' if paused else ''}")
    cv2.putText(frame,base,(6,fh-6),FONT,0.40,(105,105,135),1,cv2.LINE_AA)
    offset = int(len(base)*5.1)
    cv2.putText(frame,f"FPS:{fps:.0f}",(6+offset,fh-6),FONT,0.40,col_fps,1,cv2.LINE_AA)
    rest = "   |  F8=Overlay  F9=Pause  F10=" + tr(UI_LANGUAGE, "exit")
    cv2.putText(frame,rest,(6+offset+60,fh-6),FONT,0.40,(80,80,110),1,cv2.LINE_AA)


class ControlsSignal(QObject):
    update_sig = pyqtSignal(str, bool, bool, int, int, bool)  # gesture,drag,pause,mx,my,hand

class ControlsWindow(QWidget):
    """Separates, angepinntes Steuerungs-Fenster."""
    def __init__(self, language='de', mapping=None):
        super().__init__()
        self.language = language
        self.mapping = mapping or {}
        self.setWindowTitle("Gesture Mouse – " + tr(language, 'control'))
        self.setWindowFlags(
            Qt.FramelessWindowHint |
            Qt.WindowStaysOnTopHint |
            Qt.Tool
        )
        self.setAttribute(Qt.WA_TranslucentBackground)
        self._drag_pos = None
        self._init_ui()
        # Rechts oben positionieren
        from PyQt5.QtWidgets import QApplication as _QApp
        sg = _QApp.primaryScreen().availableGeometry()
        self.move(sg.width() - self.width() - 12, 30)

    def _init_ui(self):
        self.setFixedWidth(380)
        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)

        card = QWidget()
        card.setObjectName("card")
        card.setStyleSheet("""
            QWidget#card {
                background: rgba(10,10,22,230);
                border-radius: 10px;
                border: 1px solid #333355;
            }
            QLabel { color: #ccccee; font-family: Consolas, 'Segoe UI'; font-size: 9pt; }
        """)
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(2)
        outer.addWidget(card)

        # Titel
        title = QLabel(f"🖱  GESTURE MOUSE  v{__version__}")
        title.setFont(QFont("Segoe UI", 10, QFont.Bold))
        title.setStyleSheet("color: #5599ff; padding-bottom: 4px;")
        layout.addWidget(title)

        self._add_sep(layout)

        # Status-Zeile
        self.lbl_gesture = QLabel(tr(self.language, "gesture") + ": –")
        self.lbl_gesture.setFont(QFont("Consolas", 10, QFont.Bold))
        self.lbl_pos     = QLabel(tr(self.language, "mouse") + ": (–, –)")
        self.lbl_status  = QLabel(tr(self.language, "no_hand"))
        self.lbl_wiggle  = QLabel("")
        self.lbl_wiggle.setStyleSheet(
            "color:#ffc832; font-weight:bold; font-size:10pt; "
            "background:rgba(80,60,0,120); border-radius:5px; padding:3px 6px;")
        self.lbl_wiggle.setAlignment(Qt.AlignCenter)
        self.lbl_wiggle.hide()
        layout.addWidget(self.lbl_gesture)
        layout.addWidget(self.lbl_pos)
        layout.addWidget(self.lbl_status)
        layout.addWidget(self.lbl_wiggle)

        self._add_sep(layout)

        # Gesten-Tabelle
        hdr = QLabel(tr(self.language, "control").upper())
        hdr.setStyleSheet("color:#444488; font-size:8pt; font-weight:bold; padding-top:2px;")
        layout.addWidget(hdr)

        self._rows = []
        palette = ["#00ff78", "#00c8ff", "#ff64c8", "#ffa028", "#5050ff", "#ffdc00", "#00e6e6", "#c850ff", "#ff6464", "#ffc832", "#00b4ff", "#50ffb4", "#ff7838", "#64ff64"]
        for key, col in zip(GESTURES, palette):
            row = QHBoxLayout()
            row.setSpacing(4)
            g_lbl = QLabel(gesture_name(self.language, key))
            g_lbl.setFixedWidth(165)
            g_lbl.setStyleSheet(f"color:{col}; font-size:8pt;")
            a_lbl = QLabel("▸  " + gesture_label(self.language, self.mapping.get(key, key)))
            a_lbl.setStyleSheet("color:#aaaacc; font-size:8pt;")
            row.addWidget(g_lbl)
            row.addWidget(a_lbl)
            layout.addLayout(row)
            self._rows.append((g_lbl, a_lbl, self.mapping.get(key, key), col))

        self._add_sep(layout)

        # Hotkeys
        hk_row = QHBoxLayout()
        for key, col, tip in [("F8","#5566cc","Overlay"), ("F9","#44aa55","Pause"), ("F10","#cc4444",tr(self.language, "exit"))]:
            lbl = QLabel(f" {key} ")
            lbl.setStyleSheet(f"background:{col}; color:#fff; font-weight:bold; "
                               "border-radius:3px; padding:1px 4px; font-size:8pt;")
            tip_lbl = QLabel(tip)
            tip_lbl.setStyleSheet("color:#666688; font-size:8pt; margin-right:6px;")
            hk_row.addWidget(lbl)
            hk_row.addWidget(tip_lbl)
        hk_row.addStretch()
        layout.addLayout(hk_row)

        self.adjustSize()

    def _add_sep(self, layout):
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("color:#222244; margin:3px 0;")
        layout.addWidget(sep)

    def update_state(self, gesture, drag, paused, mx, my, hand_visible, wiggle=False):
        """Wird aus dem Kamera-Thread via Signal aufgerufen."""
        GESTURE_LABELS = {
            "ZEIGE":"Bewegen","ZWEI":"Linksklick","OK":"Doppelklick",
            "SHAKA":"Rechtsklick","FAUST":"Drag & Drop","OFFEN":"Scrollen",
            "DREI":"Screenshot","VIER":"Zoom","MITTEL":"Alt+Tab",
            "SUCHE":"Maus-Wiggle","UNBEKANNT":"Warte...","KEINE":"Keine Hand",
        }
        GESTURE_COLORS = {
            "ZEIGE":"#00ff78","ZWEI":"#00c8ff","OK":"#ff64c8",
            "SHAKA":"#ffa028","FAUST":"#5050ff","OFFEN":"#ffdc00",
            "DREI":"#00e6e6","VIER":"#c850ff","MITTEL":"#ff6464",
            "SUCHE":"#ffc832","KEINE":"#444466","UNBEKANNT":"#666688",
        }
        col   = GESTURE_COLORS.get(gesture, "#888888")
        label = gesture_label(self.language, gesture)
        drag_str = "  🔵 DRAG" if drag else ""
        pause_str = "  ⏸ " + tr(self.language, "paused") if paused else ""
        self.lbl_gesture.setText(f"<b>{tr(self.language, 'gesture')}:</b> <span style='color:{col}'>{label}</span>{drag_str}{pause_str}")
        self.lbl_pos.setText(f"<b>{tr(self.language, 'mouse')}:</b> ({mx}, {my})")
        if hand_visible:
            self.lbl_status.setText("<span style='color:#44cc44'>● " + tr(self.language, "hand_detected") + "</span>")
        else:
            self.lbl_status.setText("<span style='color:#884444'>● " + tr(self.language, "no_hand") + "</span>")
        # Wiggle-Indikator im Qt-Fenster anzeigen
        if wiggle:
            self.lbl_wiggle.setText("🔍  " + tr(self.language, "find_mouse"))
            self.lbl_wiggle.show()
        else:
            self.lbl_wiggle.hide()

        # Aktive Geste in der Tabelle hervorheben
        for g_lbl, a_lbl, geste_name, base_col in self._rows:
            key = geste_name
            if key == gesture:
                g_lbl.setStyleSheet(f"color:{base_col}; font-size:8pt; font-weight:bold; "
                                     "background:rgba(255,255,255,15); border-radius:3px;")
                a_lbl.setStyleSheet("color:#ffffff; font-size:8pt; font-weight:bold;")
            else:
                g_lbl.setStyleSheet(f"color:{base_col}; font-size:8pt;")
                a_lbl.setStyleSheet("color:#aaaacc; font-size:8pt;")

    # Drag-to-move
    def mousePressEvent(self, e):
        if e.button() == Qt.LeftButton:
            self._drag_pos = e.globalPos() - self.frameGeometry().topLeft()
    def mouseMoveEvent(self, e):
        if self._drag_pos and e.buttons() == Qt.LeftButton:
            self.move(e.globalPos() - self._drag_pos)
    def mouseReleaseEvent(self, e):
        self._drag_pos = None


def make_controls_window(language="de", mapping=None):
    """Erstellt Qt-App + Steuerungs-Fenster (muss im Haupt-Thread laufen)."""
    if not HAS_QT:
        return None, None
    import sys as _sys
    app = QApplication.instance() or QApplication(_sys.argv)
    win = ControlsWindow(language, mapping)
    win.show()
    return app, win


# ═══════════════════════════════════════════════════════════════
#  SCREENSHOT
# ═══════════════════════════════════════════════════════════════
#  SCREENSHOT
# ═══════════════════════════════════════════════════════════════
def take_screenshot(directory=DEFAULT_SCREENSHOTS):
    if not HAS_GUI:
        return None
    try:
        folder = Path(directory).expanduser()
        folder.mkdir(parents=True, exist_ok=True)
        fname = f"screenshot_{datetime.datetime.now():%Y%m%d_%H%M%S}_{uuid.uuid4().hex}.png"
        path = folder / fname
        pyautogui.screenshot().save(str(path))
        print(f"  Screenshot: {path}")
        return path
    except (OSError, ValueError) as exc:
        print(tr(UI_LANGUAGE, "download_error", error=exc), file=sys.stderr)
        return None

# ═══════════════════════════════════════════════════════════════
#  HAUPTSCHLEIFE
# ═══════════════════════════════════════════════════════════════
def release_mouse():
    """Release a drag even if the pointer has reached the failsafe corner."""
    if HAS_GUI:
        failsafe = pyautogui.FAILSAFE
        try:
            pyautogui.FAILSAFE = False
            pyautogui.mouseUp()
        finally:
            pyautogui.FAILSAFE = failsafe


def play_feedback(enabled):
    if enabled:
        try:
            import winsound
            winsound.MessageBeep(winsound.MB_OK)
        except (ImportError, RuntimeError):
            pass


def run(camera_index, *, start_paused=False, pointer_only=False,
        sensitivity=SENSITIVITY, screenshot_hold=SCREENSHOT_HOLD,
        screenshot_dir=DEFAULT_SCREENSHOTS, dead_zone=DEAD_ZONE, bounds=None,
        mapping=None, training=False, sound=False, visual_feedback=True,
        language='de', on_calibrated=None, voice_model=None, personal_model=None,
        preferred_hand='any', reverse_scroll=False):
    global UI_LANGUAGE
    UI_LANGUAGE = language
    be  = cv2.CAP_DSHOW if sys.platform=="win32" else cv2.CAP_ANY
    cap = cv2.VideoCapture(camera_index, be)
    if not cap.isOpened():
        cap.release()
        raise RuntimeError(tr(language, "camera_not_found", index=camera_index))

    voice = None
    qt_app = ctrl_win = None
    hotkey_handles = []
    wiggle_thread = None
    wiggle_cancel = threading.Event()
    drag_active = False
    original_stderr = sys.stderr
    try:
        # Versuche HD, fallback auf 640×480
        cap.set(cv2.CAP_PROP_FRAME_WIDTH,  FRAME_W)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_H)
        cap.set(cv2.CAP_PROP_FPS,          30)
        cap.set(cv2.CAP_PROP_BUFFERSIZE,   1)
        fw = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        fh = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        print(tr(language, "camera_started", index=camera_index, width=fw, height=fh))
        print("  F8=Overlay  F9=Pause  F10=Beenden")

        # MediaPipe initialisieren
        opts = HandLandmarkerOptions(
            base_options=BaseOptions(model_asset_path=MODEL_PATH),
            running_mode=RunningMode.IMAGE,
            num_hands=1,
            min_hand_detection_confidence=0.40,   # niedrig = sehr großer Bereich
            min_hand_presence_confidence =0.35,
            min_tracking_confidence      =0.40,
        )

        # ── Steuerungs-Fenster (PyQt5, always-on-top) ──────────────
        qt_app, ctrl_win = make_controls_window(language, mapping)

        mouse           = AdaptiveMouse(SCR_W, SCR_H, CAM_MARGIN, dead_zone, sensitivity, bounds=bounds)
        drag_active     = False
        paused          = [start_paused]
        previous_pause  = start_paused
        show_ctrl       = [True]
        running         = [True]
        zoom_level      = [0.0]   # virtuelles Zoom-Level

        output_enabled  = HAS_GUI and not training
        mapping         = mapping or {}
        calibration_samples = None
        calibration_proposal = None
        raw_gesture = "KEINE"
        personal_samples = []
        personal_suggestion = None
        if personal_model is not None:
            from personal_model import load_samples
            personal_samples = load_samples(personal_model)
        stability_count = 0
        action_latch    = GestureLatch()
        history         = collections.deque(maxlen=GESTURE_FRAMES)
        trail           = collections.deque(maxlen=28)
        fps_buf         = collections.deque(maxlen=60)

        flash_frames    = 0
        no_hand_frames  = 0
        ss_start        = 0.0
        ss_pct          = 0.0
        last_gesture    = "KEINE"
        prev_y          = None
        prev_iy_zoom    = None
        wiggle_active   = False
        wiggle_thread   = None
        screenshot_taken = False

        if voice_model is not None:
            from voice_control import VoiceControl
            print("Mikrofon aktiviert; Erkennung erfolgt lokal / microphone enabled, local recognition only.")
            voice = VoiceControl(voice_model)
            voice.start()

        # ── Hotkeys ─────────────────────────────────────────────────
        if HAS_KB:
            try:
                hotkey_handles.append(keyboard.add_hotkey("f8", lambda: show_ctrl.__setitem__(0, not show_ctrl[0])))
                hotkey_handles.append(keyboard.add_hotkey("f9", lambda: paused.__setitem__(0, not paused[0])))
                hotkey_handles.append(keyboard.add_hotkey("f10", lambda: running.__setitem__(0, False)))
            except Exception as exc:
                for handle in hotkey_handles:
                    keyboard.remove_hotkey(handle)
                hotkey_handles.clear()
                print(tr(language, "hotkey_failed", error=exc), file=sys.stderr)

        # Fenster erstellen & immer im Vordergrund (Windows always-on-top)
        WIN_NAME = f"Gesture Mouse v{__version__}"
        cv2.namedWindow(WIN_NAME, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(WIN_NAME, fw, fh)

        # Always-on-top: OpenCV WND_PROP_TOPMOST (wie Qt.WindowStaysOnTopHint)
        # + ctypes als Backup – beide Methoden zusammen wie im PyQt-Monitor-Code
        _topmost_ticker = [0]

        def _set_topmost():
            _topmost_ticker[0] += 1
            # Alle 90 Frames wiederholen (hält Topmost nach Alt+Tab / Klicks)
            if _topmost_ticker[0] % 90 != 1:
                return
            # Methode 1: OpenCV nativer Weg (funktioniert auf allen Plattformen)
            try:
                cv2.setWindowProperty(WIN_NAME, cv2.WND_PROP_TOPMOST, 1.0)
            except Exception:
                pass
            # Methode 2: Windows API Backup (wie Qt.WindowStaysOnTopHint intern)
            try:
                import ctypes
                hwnd = ctypes.windll.user32.FindWindowW(None, WIN_NAME)
                if hwnd:
                    # HWND_TOPMOST=-1, SWP_NOSIZE=0x1, SWP_NOMOVE=0x2, SWP_NOACTIVATE=0x10
                    ctypes.windll.user32.SetWindowPos(
                        hwnd, -1, 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0010)
            except Exception:
                pass

        result = type("R", (), {"hand_landmarks": []})()   # leeres Ergebnis

        with HandLandmarker.create_from_options(opts) as det:
            while running[0]:
                if voice is not None:
                    import queue
                    try:
                        while True:
                            command = voice.commands.get_nowait()
                            if command == 'pause': paused[0] = True
                            elif command == 'resume': paused[0] = False
                            elif command == 'stop': running[0] = False
                            elif command == 'screenshot' and not training and not paused[0] and output_enabled:
                                take_screenshot(screenshot_dir)
                    except queue.Empty:
                        pass
                if not running[0]:
                    break
                if paused[0] != previous_pause:
                    play_feedback(sound)
                    previous_pause = paused[0]
                ret, frame = cap.read()
                if not ret: break
                frame = cv2.flip(frame, 1)
                now   = time.monotonic()
                fps_buf.append(now)
                fps = len([t for t in fps_buf if now-t<1.0])

                if paused[0]:
                    wiggle_cancel.set()
                    if wiggle_thread is not None and wiggle_thread.is_alive():
                        wiggle_thread.join(timeout=1.0)
                    if should_release_drag(drag_active, "KEINE", paused=True):
                        release_mouse()
                        drag_active = False
                    history.clear()
                    last_gesture = "KEINE"
                    prev_y = prev_iy_zoom = None
                    ss_pct = 0.0
                if not paused[0]:
                    rgb    = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    mp_img = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                    result = det.detect(mp_img)

                    handedness = getattr(result, 'handedness', None)
                    detected_hand = handedness[0][0].category_name if handedness and handedness[0] else None
                    if result.hand_landmarks and hand_matches(detected_hand, preferred_hand):
                        no_hand_frames = 0
                        raw_gesture = classify_gesture(result)
                        personal_suggestion = None
                        if training and personal_model is not None:
                            from personal_model import features, suggest
                            try:
                                personal_suggestion = suggest(personal_samples, features(result.hand_landmarks[0]))
                            except ValueError:
                                pass
                        if calibration_samples is not None:
                            if len(calibration_samples) < 4000:
                                calibration_samples.append(get_lm(result, 8))
                        mapped_gesture = mapping.get(raw_gesture, raw_gesture)
                        gesture = allowed_gesture(mapped_gesture, pointer_only)
                        history.append(gesture)
                        # Require a full, unanimous window before changing state.
                        stable = history[0] if len(history) == GESTURE_FRAMES and len(set(history)) == 1 else "KEINE"
                        stability_count = history.count(gesture)
                        entered = action_latch.enter(stable)
                        if entered:
                            play_feedback(sound)
                        if stable not in ("KEINE", "DREI"):
                            screenshot_taken = False
                        if stable != "SUCHE":
                            wiggle_cancel.set()
                            if wiggle_thread is not None and wiggle_thread.is_alive():
                                wiggle_thread.join(timeout=1.0)
                        if should_release_drag(drag_active, stable):
                            release_mouse()
                            drag_active = False

                        ix, iy = get_lm(result, 8)
                        trail.append((ix, iy))
                        mx, my = mouse.update(ix, iy)

                        # ── ZEIGE: Bewegen ───────────────────────────
                        if stable == "ZEIGE":
                            if drag_active:
                                release_mouse(); drag_active=False
                            if output_enabled: pyautogui.moveTo(mx, my)

                        # ── ZWEI: Linksklick ─────────────────────────
                        elif stable == "ZWEI":
                            if output_enabled: pyautogui.moveTo(mx, my)
                            if entered:
                                if output_enabled: pyautogui.click()
                                flash_frames=5

                        # ── OK: Doppelklick ──────────────────────────
                        elif stable == "OK":
                            if output_enabled: pyautogui.moveTo(mx, my)
                            if entered:
                                if output_enabled: pyautogui.doubleClick()
                                flash_frames=6

                        # ── SHAKA: Rechtsklick ───────────────────────
                        elif stable == "SHAKA":
                            if output_enabled: pyautogui.moveTo(mx, my)
                            if entered:
                                if output_enabled: pyautogui.rightClick()
                                flash_frames=3

                        # ── FAUST: Drag ──────────────────────────────
                        elif stable == "FAUST":
                            if not drag_active and output_enabled:
                                pyautogui.mouseDown()
                                drag_active=True
                            if output_enabled: pyautogui.moveTo(mx, my)

                        # ── OFFEN: Scrollen (velocity-basiert) ───────
                        elif stable == "OFFEN":
                            if drag_active:
                                release_mouse(); drag_active=False
                            if prev_y is not None:
                                d = iy - prev_y
                                if abs(d) > 0.002 and output_enabled:
                                    # Cap sudden landmark jumps to avoid runaway scrolling.
                                    pyautogui.scroll(scroll_steps(d, SCROLL_SPEED, reverse=reverse_scroll))
                            prev_y = iy

                        # ── DREI: Screenshot (3s halten) ─────────────
                        elif stable == "DREI":
                            if last_gesture != "DREI": ss_start=now
                            elapsed = now - ss_start
                            ss_pct  = min(1.0, elapsed/screenshot_hold)
                            if ss_pct>=1.0 and not screenshot_taken:
                                if output_enabled and take_screenshot(screenshot_dir) is not None:
                                    flash_frames=8
                                    play_feedback(sound)
                                screenshot_taken=True
                        else:
                            ss_pct = 0.0

                        # ── VIER: Zoom ───────────────────────────────
                        if stable == "VIER":
                            if drag_active:
                                release_mouse(); drag_active=False
                            if prev_iy_zoom is not None:
                                d = iy - prev_iy_zoom
                                if abs(d)>0.004 and output_enabled:
                                    if d < 0:
                                        pyautogui.hotkey("ctrl","equal")   # Zoom In
                                        zoom_level[0] = min(3.0, zoom_level[0]+ZOOM_SPEED)
                                    else:
                                        pyautogui.hotkey("ctrl","minus")   # Zoom Out
                                        zoom_level[0] = max(-3.0,zoom_level[0]-ZOOM_SPEED)
                            prev_iy_zoom = iy
                        else:
                            prev_iy_zoom = None

                        # ── MITTEL: Alt+Tab ──────────────────────────
                        if stable == "MITTEL" and entered and output_enabled:
                            pyautogui.hotkey("alt","tab")
                            flash_frames=4

                        # ── KOPIEREN: Ctrl+C ──────────────────────────
                        if stable == "KOPIEREN" and entered and output_enabled:
                            pyautogui.hotkey("ctrl","c")
                            flash_frames=4

                        # ── EINFUEGEN: Ctrl+V ─────────────────────────
                        if stable == "EINFUEGEN" and entered and output_enabled:
                            pyautogui.hotkey("ctrl","v")
                            flash_frames=4

                        # ── UNDO: Ctrl+Z ───────────────────────────────
                        if stable == "UNDO" and entered and output_enabled:
                            pyautogui.hotkey("ctrl","z")
                            flash_frames=3

                        # ── SPEICHERN: Ctrl+S ──────────────────────────
                        if stable == "SPEICHERN" and entered and output_enabled:
                            pyautogui.hotkey("ctrl","s")
                            flash_frames=4

                        # ── SUCHE: Wiggle ────────────────────────────
                        if stable == "SUCHE":
                            wiggle_active = True
                            if entered and output_enabled and (wiggle_thread is None or not wiggle_thread.is_alive()):
                                wiggle_cancel = threading.Event()
                                wiggle_thread = threading.Thread(
                                    target=perform_mouse_wiggle, args=(wiggle_cancel,), daemon=True)
                                wiggle_thread.start()
                        else:
                            if last_gesture == "SUCHE": wiggle_active=False

                        # Aufräumen wenn Geste wechselt
                        if stable not in ("OFFEN",):    prev_y = None
                        if stable not in ("DREI",):     ss_pct = 0.0
                        if stable not in ("SUCHE",):    wiggle_active=False

                        last_gesture = stable
                        draw_skeleton(frame, result, stable, fw, fh)

                    else:
                        wiggle_cancel.set()
                        raw_gesture = "KEINE"
                        stability_count = 0
                        no_hand_frames += 1
                        if drag_active:
                            release_mouse(); drag_active=False
                        history.clear(); trail.clear()
                        prev_y=None; prev_iy_zoom=None
                        last_gesture="KEINE"; ss_pct=0.0; wiggle_active=False

                # ── Render ───────────────────────────────────────────
                draw_hand_zone(frame, fw, fh)
                draw_no_hand(frame, no_hand_frames, fw, fh)
                draw_trail(frame, trail, fw, fh)
                draw_click_flash(frame, flash_frames)
                draw_screenshot_overlay(frame, ss_pct, fw, fh)
                draw_zoom_indicator(frame, zoom_level[0], fw, fh)
                draw_badge(frame, last_gesture, drag_active, paused[0], ss_pct)
                mode_label = ("TRAINING [T]" if training else
                              (tr(language, "pointer_only") if pointer_only else tr(language, "all_gestures")))
                if visual_feedback:
                    diagnostic = f"{gesture_name(language, raw_gesture)} -> {gesture_label(language, last_gesture)}  {stability_count}/{GESTURE_FRAMES}"
                    cv2.putText(frame, diagnostic, (8, max(100, fh-60)), FONT, 0.5,
                                (255, 255, 255), 1, cv2.LINE_AA)
                if training and personal_model is not None:
                    hint = f"{tr(language, 'sample_help')} N={len(personal_samples)} AI={gesture_label(language, personal_suggestion) if personal_suggestion else '-'}"
                    cv2.putText(frame, hint, (8, max(140, fh-108)), FONT, 0.5, (255,255,255), 1, cv2.LINE_AA)
                if calibration_samples is not None:
                    cv2.putText(frame, f"{tr(language, 'calibrating')} {len(calibration_samples)} [K]", (8, max(120, fh-84)), FONT, 0.55, (0,220,255), 2, cv2.LINE_AA)
                elif calibration_proposal is not None:
                    cv2.putText(frame, tr(language, "apply_cancel"), (8, max(120, fh-84)), FONT, 0.55, (0,220,255), 2, cv2.LINE_AA)
                cv2.putText(frame, mode_label, (8, max(80, fh-36)), FONT, 0.55,
                            (0, 220, 255) if pointer_only else (130, 220, 130), 2, cv2.LINE_AA)
                draw_status_bar(frame, mouse.sx, mouse.sy,
                                drag_active, fps, paused[0], camera_index, fw, fh)
                if flash_frames>0: flash_frames-=1

                cv2.imshow(WIN_NAME, frame)
                _set_topmost()   # Kamera-Fenster angepinnt halten

                # Qt-Steuerungs-Fenster aktualisieren
                if ctrl_win is not None:
                    hand_vis = bool(result.hand_landmarks) and hand_matches(
                        getattr(result.handedness[0][0], 'category_name', None)
                        if getattr(result, 'handedness', None) and result.handedness[0] else None,
                        preferred_hand)
                    ctrl_win.update_state(
                        last_gesture, drag_active, paused[0],
                        mouse.sx, mouse.sy, hand_vis, wiggle_active)
                    if qt_app:
                        qt_app.processEvents()
                    # F8: Steuerungs-Fenster ein/ausblenden
                    if show_ctrl[0] != ctrl_win.isVisible():
                        if show_ctrl[0]: ctrl_win.show()
                        else:            ctrl_win.hide()

                key = cv2.waitKey(1) & 0xFF
                # Local emergency controls remain available even with global hotkeys.
                if key in (ord('q'),27):       running[0]=False
                elif key == ord('p'):          paused[0] = not paused[0]
                elif key == ord('c'):          show_ctrl[0] = not show_ctrl[0]
                elif key == ord('t'):
                    # Changing modes always releases input and requires fresh gesture confirmation.
                    training = not training
                    output_enabled = HAS_GUI and not training
                    wiggle_cancel.set()
                    if wiggle_thread is not None and wiggle_thread.is_alive():
                        wiggle_thread.join(timeout=1.0)
                    if drag_active:
                        release_mouse()
                        drag_active = False
                    history.clear()
                    last_gesture = "KEINE"
                    prev_y = prev_iy_zoom = None
                    ss_pct = 0.0
                    calibration_samples = calibration_proposal = None
                elif key == ord('l') and training and personal_model is not None:
                    from personal_model import features, MAX_SAMPLES
                    if result.hand_landmarks and raw_gesture in GESTURES and stability_count == GESTURE_FRAMES and len(personal_samples) < MAX_SAMPLES:
                        try:
                            personal_samples.append({'label': raw_gesture, 'features': features(result.hand_landmarks[0])})
                            print(tr(language, "example_added", gesture=gesture_name(language, raw_gesture), count=len(personal_samples)))
                        except ValueError as exc:
                            print(tr(language, "example_invalid", error=exc), file=sys.stderr)
                    else:
                        print("Geste stabil zeigen / show a stable gesture first.")
                elif key == ord('j') and training and personal_model is not None:
                    from personal_model import save_samples
                    try:
                        save_samples(personal_model, personal_samples)
                        print(tr(language, "example_saved", path=personal_model))
                    except (OSError, ValueError) as exc:
                        print(tr(language, "save_failed", error=exc), file=sys.stderr)
                elif key == ord('k') and training:
                    if calibration_samples is None:
                        calibration_samples = []
                        calibration_proposal = None
                        print(tr(language, "calibration_start"))
                    else:
                        try:
                            calibration_proposal = suggest_calibration(calibration_samples)
                            print(tr(language, "calibration_proposal", bounds=calibration_proposal))
                        except ValueError as exc:
                            print(tr(language, "calibration_failed", error=exc), file=sys.stderr)
                        calibration_samples = None
                elif key == ord('y') and training and calibration_proposal is not None:
                    mouse.bounds = calibration_proposal
                    mouse.target = mouse.filtered = None
                    if on_calibrated:
                        try:
                            on_calibrated(calibration_proposal)
                        except (OSError, ValueError) as exc:
                            print(tr(language, "calibration_save_failed", error=exc), file=sys.stderr)
                    calibration_proposal = None
                    print(tr(language, "calibration_applied"))
                elif key == ord('n') and training:
                    calibration_samples = calibration_proposal = None
                elif key == ord('m'):
                    pointer_only = not pointer_only
                    # Do not carry an active drag or a partially recognized gesture
                    # across a safety-mode change.
                    wiggle_cancel.set()
                    if wiggle_thread is not None and wiggle_thread.is_alive():
                        wiggle_thread.join(timeout=1.0)
                    if drag_active:
                        release_mouse()
                        drag_active = False
                    history.clear()
                    last_gesture = "KEINE"
                    prev_y = prev_iy_zoom = None
                    ss_pct = 0.0
                    print(tr(language, "pointer_only") if pointer_only else tr(language, "all_gestures"))

    finally:
        sys.stderr = original_stderr
        if voice is not None:
            voice.stop()
        wiggle_cancel.set()
        if wiggle_thread is not None:
            wiggle_thread.join(timeout=1.0)
        if drag_active:
            release_mouse()
        for handle in hotkey_handles:
            keyboard.remove_hotkey(handle)
        cap.release()
        cv2.destroyAllWindows()
        if ctrl_win is not None:
            ctrl_win.close()
        if qt_app is not None:
            qt_app.processEvents()
    print(tr(language, "program_ended"))

# ═══════════════════════════════════════════════════════════════
#  START
# ═══════════════════════════════════════════════════════════════
if __name__ == "__main__":
    options = parse_options()
    if options.list_cameras:
        cameras = find_cameras()
        if not cameras:
            print("Keine Kamera gefunden.")
        for index, width, height in cameras:
            print(f"Kamera {index}: {width}x{height}")
        sys.exit(0)
    try:
        store = load_store()
        if options.profile is not None:
            if options.profile not in store['profiles']:
                raise ValueError(f"Unbekanntes Profil / unknown profile: {options.profile}")
            store['active'] = options.profile
        if options.settings:
            from settings_ui import show_settings
            show_settings(store)
            sys.exit(0)
        profile = store['profiles'][store['active']]
    except (OSError, ValueError) as exc:
        print(f"Einstellungen konnten nicht geladen werden: {exc}", file=sys.stderr)
        sys.exit(1)
    cam = options.camera if options.camera is not None else profile['camera']
    if cam is not None:
        if not ensure_model(print, profile['language']):
            print("FEHLER – Modell fehlt.\n" + MODEL_URL); sys.exit(1)
    else:
        cam = camera_selector_gui(profile['language'])
    if cam is None:
        print(tr(profile['language'], "cancelled")); sys.exit(0)
    def save_calibration(bounds):
        store['profiles'][store['active']]['bounds'] = bounds
        save_store(store)
    run(cam,
        start_paused=profile['start_paused'] if options.start_paused is None else options.start_paused,
        pointer_only=profile['pointer_only'] if options.pointer_only is None else options.pointer_only,
        training=profile['training'] if options.training is None else options.training,
        sensitivity=profile['sensitivity'] if options.sensitivity is None else options.sensitivity,
        screenshot_hold=profile['screenshot_hold'] if options.screenshot_hold is None else options.screenshot_hold,
        screenshot_dir=options.screenshot_dir or profile['screenshot_dir'] or DEFAULT_SCREENSHOTS,
        dead_zone=profile['dead_zone'], bounds=profile['bounds'], mapping=profile['mapping'],
        sound=profile['sound'], visual_feedback=profile['visual_feedback'], language=profile['language'],
        on_calibrated=save_calibration, voice_model=options.voice_model, personal_model=options.personal_model,
        preferred_hand=profile['hand'], reverse_scroll=profile['reverse_scroll'])
