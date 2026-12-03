"""Tkinter Desktop GUI for PPSSPP UHD Auto-Tuner & ISO Launcher."""

from __future__ import annotations

import subprocess
import tkinter as tk
import webbrowser
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from src.ini_tuner import apply_preset_to_ini, find_ppsspp_executable
from src.iso_scanner import PspGame, extract_zip_isos, launch_game, scan_isos
from src.presets import BACKENDS, PRESETS

GAME_SOURCES = [
    ("PPSSPP Homebrew Store", "https://romsfun.com/roms/playstation-portable/"),
    ("RomsGames (God of War)", "https://www.romsgames.net/playstation-portable-rom-god-of-war-ghost-of-sparta/"),
    ("Internet Archive (PSP)", "https://archive.org/details/softwarelibrary_psp"),
]


class LauncherApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("PPSSPP UHD Launcher (60 / 120 FPS)")
        self.geometry("760x500")
        self.configure(bg="#0b1120")

        self.exe_path = find_ppsspp_executable()
        self.games: list[PspGame] = []
        self.iso_dir_var = tk.StringVar(value=str(Path.home() / "Downloads"))
        self.preset_var = tk.StringVar(value="uhd-60")
        self.backend_var = tk.StringVar(value="vulkan")

        self._build_ui()
        self._refresh_games()

    def _build_ui(self) -> None:
        style = ttk.Style(self)
        style.theme_use("clam")

        top = tk.Frame(self, bg="#0b1120", padx=16, pady=12)
        top.pack(fill="x")

        tk.Label(top, text="PPSSPP UHD 4K & 60/120 FPS Launcher", fg="#38bdf8", bg="#0b1120", font=("Segoe UI", 15, "bold")).pack(anchor="w")
        status_txt = f"PPSSPP: {self.exe_path}" if self.exe_path else "PPSSPP not detected — click 'Install PPSSPP (winget)'"
        self.status_lbl = tk.Label(top, text=status_txt, fg="#94a3b8", bg="#0b1120", font=("Segoe UI", 9))
        self.status_lbl.pack(anchor="w", pady=(2, 8))

        row1 = tk.Frame(top, bg="#0b1120")
        row1.pack(fill="x", pady=4)
        tk.Label(row1, text="ISO Folder:", fg="#e2e8f0", bg="#0b1120").pack(side="left")
        tk.Entry(row1, textvariable=self.iso_dir_var, width=52).pack(side="left", padx=6)
        tk.Button(row1, text="Browse", command=self._browse_folder).pack(side="left", padx=2)
        tk.Button(row1, text="Scan", command=self._refresh_games).pack(side="left", padx=2)

        row2 = tk.Frame(top, bg="#0b1120")
        row2.pack(fill="x", pady=6)
        tk.Label(row2, text="Preset:", fg="#e2e8f0", bg="#0b1120").pack(side="left")
        ttk.Combobox(row2, textvariable=self.preset_var, values=list(PRESETS.keys()), state="readonly", width=14).pack(side="left", padx=6)
        tk.Label(row2, text="Backend:", fg="#e2e8f0", bg="#0b1120").pack(side="left", padx=(8, 0))
        ttk.Combobox(row2, textvariable=self.backend_var, values=list(BACKENDS.keys()), state="readonly", width=14).pack(side="left", padx=6)
        tk.Button(row2, text="Apply UHD Preset", bg="#0284c7", fg="#ffffff", command=self._apply_preset).pack(side="left", padx=6)
        tk.Button(row2, text="Install PPSSPP (winget)", command=self._install_ppsspp).pack(side="right")

        mid = tk.Frame(self, bg="#0b1120", padx=16)
        mid.pack(fill="both", expand=True)
        self.listbox = tk.Listbox(mid, bg="#0f172a", fg="#f1f5f9", font=("Consolas", 10), selectbackground="#0284c7")
        self.listbox.pack(fill="both", expand=True)
        self.listbox.bind("<Double-Button-1>", lambda _e: self._launch_selected())

        bot = tk.Frame(self, bg="#0b1120", padx=16, pady=12)
        bot.pack(fill="x")
        tk.Label(bot, text="Download Games:", fg="#94a3b8", bg="#0b1120", font=("Segoe UI", 9, "bold")).pack(side="left")
        for label, url in GAME_SOURCES:
            tk.Button(bot, text=label, bg="#1e293b", fg="#38bdf8", command=lambda u=url: webbrowser.open(u)).pack(side="left", padx=4)
        tk.Button(bot, text="Extract .zip", bg="#334155", fg="#f1f5f9", command=self._extract_zip).pack(side="left", padx=6)
        tk.Button(bot, text="Launch Selected Game (UHD)", bg="#22c55e", fg="#050811", font=("Segoe UI", 10, "bold"), command=self._launch_selected).pack(side="right")

    def _browse_folder(self) -> None:
        chosen = filedialog.askdirectory()
        if chosen:
            self.iso_dir_var.set(chosen)
            self._refresh_games()

    def _refresh_games(self) -> None:
        self.listbox.delete(0, tk.END)
        self.games = scan_isos(Path(self.iso_dir_var.get()))
        for g in self.games:
            self.listbox.insert(tk.END, f"{g.title}  ({g.size_mb} MB)")

    def _apply_preset(self) -> None:
        ini_path, backup = apply_preset_to_ini(self.preset_var.get(), self.backend_var.get(), exe_path=self.exe_path)
        msg = f"Applied '{self.preset_var.get()}' ({self.backend_var.get()}) to:\n{ini_path}"
        if backup:
            msg += f"\n\nBackup created: {backup.name}"
        messagebox.showinfo("Preset Applied", msg)

    def _install_ppsspp(self) -> None:
        subprocess.Popen(["cmd", "/c", "start", "winget", "install", "--id", "PPSSPPTeam.PPSSPP"])

    def _extract_zip(self) -> None:
        zip_file = filedialog.askopenfilename(title="Select Downloaded PSP .zip", filetypes=[("ZIP archives", "*.zip")])
        if not zip_file:
            return
        extracted = extract_zip_isos(Path(zip_file), Path(self.iso_dir_var.get()))
        self._refresh_games()
        if extracted:
            messagebox.showinfo("Extracted", f"Extracted {len(extracted)} game(s) to {self.iso_dir_var.get()}")
        else:
            messagebox.showwarning("No ISO/CSO Found", "No .iso or .cso files were found inside that .zip archive.")

    def _launch_selected(self) -> None:
        if not self.exe_path:
            self.exe_path = find_ppsspp_executable()
        if not self.exe_path:
            messagebox.showwarning("PPSSPP Missing", "Please install PPSSPP first using 'Install PPSSPP (winget)'.")
            return
        sel = self.listbox.curselection()
        if not sel:
            messagebox.showinfo("Select Game", "Please select an .iso or .cso game from the list.")
            return
        game = self.games[sel[0]]
        self._apply_preset()
        launch_game(self.exe_path, game.path)


if __name__ == "__main__":
    LauncherApp().mainloop()
