#!/usr/bin/env python3
import tkinter as tk
from tkinter import ttk
import sqlite3
from datetime import date
from pathlib import Path

DATA_DIR = Path.home() / ".local/share/daily-diary"
DATA_DIR.mkdir(parents=True, exist_ok=True)
DB_FILE = str(DATA_DIR / "daily_diary.db")

BG_MAIN = "#141820"
BG_CARD = "#1d2330"
BG_INPUT = "#10141b"
FG_TEXT = "#eef2f7"
FG_MUTED = "#9aa6b8"
ACCENT = "#3b82f6"
ACCENT_HOVER = "#2563eb"
SUCCESS = "#16a34a"
BORDER = "#2b3446"

def init_db():
    with sqlite3.connect(DB_FILE) as conn:
        conn.execute(
            """CREATE TABLE IF NOT EXISTS entries (                entry_date TEXT PRIMARY KEY,                doing TEXT,                missing TEXT,                plans TEXT,                feeling TEXT            )"""
        )

class DiaryApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Daily Diary")
        self.root.geometry("760x720")
        self.root.minsize(640, 600)
        self.root.configure(bg=BG_MAIN)
        self.setup_styles()

        header = tk.Frame(root, bg=BG_MAIN)
        header.pack(fill="x", padx=20, pady=(16, 8))
        tk.Label(header, text="Daily Diary", bg=BG_MAIN, fg=FG_TEXT, font=("sans-serif", 20, "bold")).pack(side="left")
        tk.Label(header, text=date.today().strftime("%A, %B %d, %Y"), bg=BG_MAIN, fg=FG_MUTED, font=("sans-serif", 11)).pack(side="right", anchor="s", pady=(0, 3))

        self.notebook = ttk.Notebook(root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=(4, 16))
        self.write_tab = tk.Frame(self.notebook, bg=BG_MAIN)
        self.review_tab = tk.Frame(self.notebook, bg=BG_MAIN)
        self.notebook.add(self.write_tab, text="  Today's Entry  ")
        self.notebook.add(self.review_tab, text="  Past Entries  ")

        self.build_write_tab()
        self.build_review_tab()
        self.load_today_if_exists()

    def setup_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TNotebook", background=BG_MAIN, borderwidth=0, tabmargins=[0, 4, 0, 0])
        style.configure("TNotebook.Tab", background=BG_CARD, foreground=FG_MUTED, padding=[16, 9], font=("sans-serif", 10, "bold"), borderwidth=0)
        style.map("TNotebook.Tab", background=[("selected", ACCENT)], foreground=[("selected", "#ffffff")])

    def build_write_tab(self):
        container = tk.Frame(self.write_tab, bg=BG_MAIN)
        container.pack(fill="both", expand=True, padx=6, pady=10)
        self.fields = {}
        prompts = [
            ("feeling", "How am I doing today?", "Mood, energy, mindset..."),
            ("doing", "What did I do today?", "Tasks, projects, moments..."),
            ("missing", "What do I miss?", "People, places, routines, things..."),
            ("plans", "What are my plans?", "Goals or next steps..."),
        ]
        for idx, (key, title, hint) in enumerate(prompts):
            card = tk.Frame(container, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1)
            pad_top = 0 if idx == 0 else 8
            card.pack(fill="both", expand=True, pady=(pad_top, 0))
            top_row = tk.Frame(card, bg=BG_CARD)
            top_row.pack(fill="x", padx=12, pady=(8, 4))
            tk.Label(top_row, text=title, bg=BG_CARD, fg=FG_TEXT, font=("sans-serif", 11, "bold")).pack(side="left")
            tk.Label(top_row, text=hint, bg=BG_CARD, fg=FG_MUTED, font=("sans-serif", 9)).pack(side="right")
            txt = tk.Text(card, height=3, wrap="word", bg=BG_INPUT, fg=FG_TEXT, insertbackground=FG_TEXT, relief="flat", padx=10, pady=8, font=("sans-serif", 10), highlightthickness=1, highlightbackground=BORDER, highlightcolor=ACCENT)
            txt.pack(fill="both", expand=True, padx=12, pady=(0, 10))
            self.fields[key] = txt

        bottom_bar = tk.Frame(container, bg=BG_MAIN)
        bottom_bar.pack(fill="x", pady=(14, 2))
        self.status_label = tk.Label(bottom_bar, text="Saved to " + DB_FILE, bg=BG_MAIN, fg=FG_MUTED, font=("sans-serif", 9))
        self.status_label.pack(side="left", anchor="center")
        self.save_btn = tk.Button(bottom_bar, text="SAVE TODAY'S ENTRY", command=self.save_entry, bg=ACCENT, fg="#ffffff", activebackground=ACCENT_HOVER, activeforeground="#ffffff", font=("sans-serif", 12, "bold"), padx=28, pady=14, relief="flat", cursor="hand2", bd=0)
        self.save_btn.pack(side="right")
        self.save_btn.bind("<Enter>", lambda e: self.save_btn.configure(bg=ACCENT_HOVER))
        self.save_btn.bind("<Leave>", lambda e: self.save_btn.configure(bg=ACCENT))

    def load_today_if_exists(self):
        today_str = date.today().isoformat()
        with sqlite3.connect(DB_FILE) as conn:
            row = conn.execute("SELECT doing, missing, plans, feeling FROM entries WHERE entry_date = ?", (today_str,)).fetchone()
        if row:
            keys = ["doing", "missing", "plans", "feeling"]
            data = dict(zip(keys, row))
            for key, val in data.items():
                self.fields[key].delete("1.0", tk.END)
                self.fields[key].insert("1.0", val or "")
            self.status_label.configure(text="Loaded existing entry for " + today_str, fg=FG_MUTED)

    def save_entry(self):
        today_str = date.today().isoformat()
        values = {k: v.get("1.0", tk.END).strip() for k, v in self.fields.items()}
        with sqlite3.connect(DB_FILE) as conn:
            conn.execute(
                """INSERT INTO entries (entry_date, doing, missing, plans, feeling) VALUES (?, ?, ?, ?, ?) ON CONFLICT(entry_date) DO UPDATE SET doing=excluded.doing, missing=excluded.missing, plans=excluded.plans, feeling=excluded.feeling""",
                (today_str, values["doing"], values["missing"], values["plans"], values["feeling"]),
            )
        self.refresh_dates()
        self.status_label.configure(text="Saved entry for " + today_str, fg="#4ade80")
        self.save_btn.configure(text="SAVED!", bg=SUCCESS)
        self.root.after(1400, lambda: self.save_btn.configure(text="SAVE TODAY'S ENTRY", bg=ACCENT))

    def build_review_tab(self):
        container = tk.Frame(self.review_tab, bg=BG_MAIN)
        container.pack(fill="both", expand=True, padx=6, pady=10)
        left_card = tk.Frame(container, bg=BG_CARD, width=190, highlightbackground=BORDER, highlightthickness=1)
        left_card.pack(side="left", fill="y", padx=(0, 12))
        left_card.pack_propagate(False)
        tk.Label(left_card, text="Entries", bg=BG_CARD, fg=FG_TEXT, font=("sans-serif", 11, "bold")).pack(anchor="w", padx=12, pady=(10, 6))
        self.date_listbox = tk.Listbox(left_card, bg=BG_INPUT, fg=FG_TEXT, selectbackground=ACCENT, selectforeground="#ffffff", relief="flat", highlightthickness=0, font=("sans-serif", 10), activestyle="none")
        self.date_listbox.pack(fill="both", expand=True, padx=10, pady=(0, 10))
        self.date_listbox.bind("<<ListboxSelect>>", self.display_selected_entry)
        right_card = tk.Frame(container, bg=BG_CARD, highlightbackground=BORDER, highlightthickness=1)
        right_card.pack(side="right", fill="both", expand=True)
        self.review_display = tk.Text(right_card, wrap="word", state="disabled", bg=BG_INPUT, fg=FG_TEXT, relief="flat", padx=14, pady=14, font=("sans-serif", 10), highlightthickness=0)
        self.review_display.pack(fill="both", expand=True, padx=12, pady=12)
        self.refresh_dates()

    def refresh_dates(self):
        self.date_listbox.delete(0, tk.END)
        with sqlite3.connect(DB_FILE) as conn:
            rows = conn.execute("SELECT entry_date FROM entries ORDER BY entry_date DESC").fetchall()
        for (d,) in rows:
            self.date_listbox.insert(tk.END, d)

    def display_selected_entry(self, event):
        selection = self.date_listbox.curselection()
        if not selection:
            return
        selected_date = self.date_listbox.get(selection[0])
        with sqlite3.connect(DB_FILE) as conn:
            row = conn.execute("SELECT feeling, doing, missing, plans FROM entries WHERE entry_date = ?", (selected_date,)).fetchone()
        if row:
            nl = chr(10)
            dash = "-" * 40
            parts = [
                selected_date, dash, nl,
                "How I was doing:", row[0] or "-", nl,
                "What I did:", row[1] or "-", nl,
                "What I missed:", row[2] or "-", nl,
                "My plans:", row[3] or "-",
            ]
            content = nl.join(parts) + nl
            self.review_display.config(state="normal")
            self.review_display.delete("1.0", tk.END)
            self.review_display.insert("1.0", content)
            self.review_display.config(state="disabled")

if __name__ == "__main__":
    init_db()
    root = tk.Tk()
    app = DiaryApp(root)
    root.mainloop()
