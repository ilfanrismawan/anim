import base64
import io
import json
import threading
import time
import tkinter as tk
from tkinter import ttk, scrolledtext
import pyautogui
import pygetwindow as gw
from PIL import Image, ImageTk
from openai import OpenAI

pyautogui.FAILSAFE = True
pyautogui.PAUSE = 0.3

PRIMARY_URL = "http://localhost:11434/v1"
FALLBACK_URL = "https://geo-spaces-wonderful-united.trycloudflare.com/v1"
VISION_MODEL = "qwen2.5vl:7b"

PRESET_TASKS = {
    "1. Import Media (S01-S20, VO, SRT)": (
        "Buka dialog Import di CapCut, lalu impor klip MP4 dari D:\\Anim\\video\\ketindihan\\renders\\final, "
        "audio 'voice over ketindihan.mp3', dan subtitle D:\\Anim\\video\\ketindihan\\postproduction\\capcut_handoff\\word_captions.srt."
    ),
    "2. Susun Klip & Audio ke Timeline": (
        "Masukkan klip S01.mp4 sampai S20.mp4 berurutan ke track video utama dan taruh 'voice over ketindihan.mp3' di track audio dari 00:00."
    ),
    "3. Style Caption Kata-per-Kata": (
        "Pilih track subtitle, atur ke area aman vertikal 9:16, dan beri gaya teks kontras agar mudah dibaca di layar HP."
    ),
    "4. Buka Menu Export 1080p 60fps": (
        "Klik tombol Export di kanan atas CapCut, pastikan 1080p, MP4, dan 60fps, lalu berhenti sebelum klik Export akhir."
    ),
}


class CapCutAgentGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("CapCut AI Director — Ketindihan")
        self.root.geometry("430x650+20+20")
        self.root.attributes("-topmost", True)
        self.root.configure(bg="#18181b")

        self.running = False
        self.stop_event = threading.Event()
        self._build_ui()

    def _build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        pad = {"padx": 10, "pady": 4}

        tk.Label(
            self.root, text="CapCut Computer-Use Agent",
            font=("Segoe UI", 12, "bold"), fg="#f4f4f5", bg="#18181b"
        ).pack(anchor="w", padx=10, pady=(10, 2))

        frm_cfg = tk.Frame(self.root, bg="#18181b")
        frm_cfg.pack(fill="x", **pad)
        tk.Label(frm_cfg, text="Endpoint Utama:", fg="#a1a1aa", bg="#18181b").grid(row=0, column=0, sticky="w")
        self.ent_url = tk.Entry(frm_cfg, bg="#27272a", fg="#f4f4f5", insertbackground="white", relief="flat")
        self.ent_url.insert(0, PRIMARY_URL)
        self.ent_url.grid(row=0, column=1, sticky="ew", padx=(6, 0))

        tk.Label(frm_cfg, text="Endpoint Cadangan:", fg="#a1a1aa", bg="#18181b").grid(row=1, column=0, sticky="w", pady=(4, 0))
        self.ent_fallback = tk.Entry(frm_cfg, bg="#27272a", fg="#f4f4f5", insertbackground="white", relief="flat")
        self.ent_fallback.insert(0, FALLBACK_URL)
        self.ent_fallback.grid(row=1, column=1, sticky="ew", padx=(6, 0), pady=(4, 0))
        frm_cfg.columnconfigure(1, weight=1)

        self.var_self_heal = tk.BooleanVar(value=True)
        tk.Checkbutton(
            self.root, text="Auto-Recovery & Fallback Endpoint saat error",
            variable=self.var_self_heal, bg="#18181b", fg="#e4e4e7",
            selectcolor="#27272a", activebackground="#18181b", activeforeground="#ffffff"
        ).pack(anchor="w", padx=10)

        tk.Label(self.root, text="Preset Tugas Editing:", fg="#a1a1aa", bg="#18181b").pack(anchor="w", padx=10)
        self.cmb_preset = ttk.Combobox(self.root, values=list(PRESET_TASKS.keys()), state="readonly")
        self.cmb_preset.current(0)
        self.cmb_preset.pack(fill="x", padx=10, pady=(2, 5))
        self.cmb_preset.bind("<<ComboboxSelected>>", self._on_preset_change)

        tk.Label(self.root, text="Instruksi ke Agent:", fg="#a1a1aa", bg="#18181b").pack(anchor="w", padx=10)
        self.txt_goal = tk.Text(
            self.root, height=3, bg="#27272a", fg="#f4f4f5", insertbackground="white",
            font=("Segoe UI", 9), relief="flat", wrap="word"
        )
        self.txt_goal.insert("1.0", PRESET_TASKS[self.cmb_preset.get()])
        self.txt_goal.pack(fill="x", padx=10, pady=(2, 6))

        frm_btn = tk.Frame(self.root, bg="#18181b")
        frm_btn.pack(fill="x", padx=10, pady=4)

        self.btn_start = tk.Button(
            frm_btn, text="▶ Mulai Agent", command=self.start_agent,
            bg="#16a34a", fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=6
        )
        self.btn_start.pack(side="left", fill="x", expand=True, padx=(0, 4))

        self.btn_stop = tk.Button(
            frm_btn, text="■ STOP", command=self.stop_agent,
            bg="#dc2626", fg="white", font=("Segoe UI", 9, "bold"), relief="flat", padx=12, pady=6, state="disabled"
        )
        self.btn_stop.pack(side="right", fill="x", expand=True, padx=(4, 0))

        tk.Label(self.root, text="Vision Preview (Jendela Utama CapCut):", fg="#a1a1aa", bg="#18181b").pack(anchor="w", padx=10, pady=(4, 2))
        self.lbl_preview = tk.Label(self.root, bg="#09090b", height=10)
        self.lbl_preview.pack(fill="x", padx=10)

        tk.Label(self.root, text="Log Aktivitas:", fg="#a1a1aa", bg="#18181b").pack(anchor="w", padx=10, pady=(4, 2))
        self.txt_log = scrolledtext.ScrolledText(
            self.root, height=9, bg="#09090b", fg="#4ade80", font=("Consolas", 8), relief="flat"
        )
        self.txt_log.pack(fill="both", expand=True, padx=10, pady=(0, 10))

    def _on_preset_change(self, _event=None):
        self.txt_goal.delete("1.0", "end")
        self.txt_goal.insert("1.0", PRESET_TASKS[self.cmb_preset.get()])

    def log(self, msg: str):
        self.root.after(0, self._append_log, msg)

    def _append_log(self, msg: str):
        self.txt_log.insert("end", f"[{time.strftime('%H:%M:%S')}] {msg}\n")
        self.txt_log.see("end")

    def update_preview(self, img: Image.Image):
        thumb = img.copy()
        thumb.thumbnail((400, 170))
        tk_img = ImageTk.PhotoImage(thumb)
        self.root.after(0, self._set_preview_img, tk_img)

    def _set_preview_img(self, tk_img):
        self.lbl_preview.configure(image=tk_img, height=170)
        self.lbl_preview.image = tk_img

    def start_agent(self):
        if self.running:
            return
        self.stop_event.clear()
        self.running = True
        self.btn_start.configure(state="disabled")
        self.btn_stop.configure(state="normal")
        goal = self.txt_goal.get("1.0", "end").strip()
        threading.Thread(target=self._agent_loop, args=(goal,), daemon=True).start()

    def stop_agent(self):
        self.stop_event.set()
        self.running = False
        self.root.after(0, lambda: self.btn_start.configure(state="normal"))
        self.root.after(0, lambda: self.btn_stop.configure(state="disabled"))

    def _find_and_focus_capcut(self):
        self_title = self.root.title()
        candidates = []
        for w in gw.getAllWindows():
            title = (w.title or "").strip()
            if not title or title == self_title:
                continue
            if "capcut" in title.lower() and w.visible and w.width >= 600 and w.height >= 400:
                candidates.append(w)

        if not candidates:
            raise RuntimeError("Jendela utama CapCut (>=600x400) tidak ditemukan. Pastikan proyek CapCut sudah terbuka.")

        # Pilih jendela CapCut terbesar (menghindari popup kecil 436x659)
        win = max(candidates, key=lambda item: item.width * item.height)
        if win.isMinimized:
            win.restore()
            time.sleep(0.3)

        try:
            win.activate()
        except Exception:
            # Fallback klik area kosong judul/header jendela CapCut untuk memindahkan fokus
            pyautogui.click(win.left + win.width // 2, win.top + 25)
        time.sleep(0.5)
        return win

    def _candidate_endpoints(self):
        urls = [self.ent_url.get().strip()]
        fb = self.ent_fallback.get().strip()
        if fb and fb not in urls:
            urls.append(fb)
        return [u for u in urls if u]

    def _ask_vlm_with_recovery(self, img: Image.Image, goal: str, w: int, h: int) -> dict:
        buf = io.BytesIO()
        img.save(buf, format="PNG")
        b64 = base64.b64encode(buf.getvalue()).decode("utf-8")

        prompt = (
            f"Kamu adalah AI controller untuk GUI CapCut Desktop (ukuran jendela {w}x{h} piksel).\n"
            f"Tujuan saat ini: {goal}\n"
            "Balas HANYA dengan satu objek JSON valid tanpa markdown:\n"
            '- Klik: {"action":"click","x":120,"y":85,"reason":"..."}\n'
            '- Double klik: {"action":"double_click","x":120,"y":85,"reason":"..."}\n'
            '- Hotkey: {"action":"hotkey","keys":["ctrl","i"],"reason":"..."}\n'
            '- Ketik teks: {"action":"write","text":"...","reason":"..."}\n'
            '- Selesai: {"action":"done","reason":"..."}\n'
            "Koordinat x, y adalah koordinat relatif terhadap pojok kiri atas jendela CapCut."
        )

        endpoints = self._candidate_endpoints()
        max_attempts = 3 if self.var_self_heal.get() else 1
        last_err = None

        for attempt in range(1, max_attempts + 1):
            if self.stop_event.is_set():
                raise RuntimeError("Dihentikan.")
            url = endpoints[(attempt - 1) % len(endpoints)]
            try:
                client = OpenAI(base_url=url, api_key="ollama", timeout=25.0)
                resp = client.chat.completions.create(
                    model=VISION_MODEL,
                    temperature=0.1,
                    messages=[
                        {
                            "role": "user",
                            "content": [
                                {"type": "text", "text": prompt},
                                {"type": "image_url", "image_url": {"url": f"data:image/png;base64,{b64}"}},
                            ],
                        }
                    ],
                )
                raw = (resp.choices[0].message.content or "").strip()
                raw = raw.removeprefix("```json").removeprefix("```").removesuffix("```").strip()
                return json.loads(raw)
            except Exception as exc:
                last_err = exc
                self.log(f"[Recovery {attempt}/{max_attempts}] Gagal ke {url}: {exc}")
                if attempt < max_attempts:
                    time.sleep(1.5 * attempt)

        # Fallback lokal tanpa VLM jika semua endpoint gagal
        if self.var_self_heal.get():
            self.log("[Fallback Lokal] Endpoint VLM tidak terjangkau; menjalankan aksi keyboard standar (Ctrl+I).")
            return {"action": "hotkey", "keys": ["ctrl", "i"], "reason": "Fallback buka Import tanpa VLM"}

        raise RuntimeError(f"Connection error: {last_err}")

    def _agent_loop(self, goal: str):
        try:
            for step in range(1, 21):
                if self.stop_event.is_set():
                    break

                win = self._find_and_focus_capcut()
                self.log(f"Fokus ke jendela utama CapCut ({win.width}x{win.height})")
                shot = pyautogui.screenshot(region=(win.left, win.top, win.width, win.height))
                self.update_preview(shot)

                self.log(f"Step {step}: menganalisis layar...")
                decision = self._ask_vlm_with_recovery(shot, goal, win.width, win.height)
                act = decision.get("action")
                reason = decision.get("reason", "")
                self.log(f"Aksi: {act} — {reason}")

                if act == "done":
                    break
                elif act == "click":
                    pyautogui.click(win.left + int(decision["x"]), win.top + int(decision["y"]))
                elif act == "double_click":
                    pyautogui.doubleClick(win.left + int(decision["x"]), win.top + int(decision["y"]))
                elif act == "hotkey":
                    pyautogui.hotkey(*decision.get("keys", []))
                elif act == "write":
                    pyautogui.write(str(decision.get("text", "")), interval=0.03)

                time.sleep(0.8)
        except Exception as exc:
            self.log(f"ERROR: {exc}")
        finally:
            self.stop_agent()


if __name__ == "__main__":
    app_root = tk.Tk()
    CapCutAgentGUI(app_root)
    app_root.mainloop()
