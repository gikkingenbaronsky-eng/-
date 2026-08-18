import os
import re
import json
import tkinter as tk
from tkinter import messagebox
import customtkinter as ctk
from tkinterdnd2 import TkinterDnD, DND_FILES

# アプリの見た目を設定（ダークモード）
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

# 保存先をパソコンのホームディレクトリに変更
USER_HOME = os.path.expanduser("~")
CONFIG_FILE = os.path.join(USER_HOME, ".rinemura_config.json")

class TkDnD(ctk.CTk, TkinterDnD.DnDWrapper):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.TkdndVersion = TkinterDnD._require(self)

class RenameApp(TkDnD):
    def __init__(self):
        super().__init__()

        self.title("リネムラ")
        self.geometry("820x880")

        self.file_paths = []
        self.dropped_folders = []
        self.last_rename_history = []

        # --------------------------------------------------
        # 1. 基本情報入力エリア
        # --------------------------------------------------
        self.frame_master = ctk.CTkFrame(self)
        self.frame_master.pack(pady=(12, 5), padx=20, fill="x")

        ctk.CTkLabel(self.frame_master, text="【1. 基本情報入力】", font=("Arial", 14, "bold")).grid(row=0, column=0, columnspan=4, padx=10, pady=5, sticky="w")

        ctk.CTkLabel(self.frame_master, text="アーティスト名:").grid(row=1, column=0, padx=10, pady=5, sticky="e")
        self.entry_artist = ctk.CTkEntry(self.frame_master, width=220)
        self.entry_artist.grid(row=1, column=1, padx=5, pady=5, sticky="w")

        ctk.CTkLabel(self.frame_master, text="アルバム名:").grid(row=1, column=2, padx=10, pady=5, sticky="e")
        self.entry_album = ctk.CTkEntry(self.frame_master, width=220)
        self.entry_album.grid(row=1, column=3, padx=5, pady=5, sticky="w")

        ctk.CTkLabel(self.frame_master, text="CD番号:").grid(row=2, column=0, padx=10, pady=5, sticky="e")
        self.entry_cd = ctk.CTkEntry(self.frame_master, width=120)
        self.entry_cd.grid(row=2, column=1, padx=5, pady=5, sticky="w")

        ctk.CTkLabel(self.frame_master, text="Disc番号:").grid(row=2, column=2, padx=10, pady=5, sticky="e")
        self.entry_disc = ctk.CTkEntry(self.frame_master, width=120)
        self.entry_disc.grid(row=2, column=3, padx=5, pady=5, sticky="w")

        ctk.CTkLabel(self.frame_master, text="開始Track番号:").grid(row=3, column=0, padx=10, pady=5, sticky="e")
        self.entry_track = ctk.CTkEntry(self.frame_master, width=60)
        self.entry_track.insert(0, "1")
        self.entry_track.grid(row=3, column=1, padx=5, pady=5, sticky="w")

        ctk.CTkLabel(self.frame_master, text="管理番号:").grid(row=3, column=2, padx=10, pady=5, sticky="e")
        self.entry_kanri = ctk.CTkEntry(self.frame_master, width=120)
        self.entry_kanri.grid(row=3, column=3, padx=5, pady=5, sticky="w")

        # --------------------------------------------------
        # 2. 📁 フォルダ名 並び順設定（6枠）
        # --------------------------------------------------
        self.frame_folder = ctk.CTkFrame(self)
        self.frame_folder.pack(pady=5, padx=20, fill="x")

        self.switch_folder_enable = ctk.CTkSwitch(self.frame_folder, text="📁 フォルダ名も変更する", font=("Arial", 13, "bold"))
        self.switch_folder_enable.pack(anchor="w", padx=10, pady=8)

        ctk.CTkLabel(self.frame_folder, text="フォルダ名の順番:", font=("Arial", 12)).pack(anchor="w", padx=10, pady=2)

        folder_slots_frame = ctk.CTkFrame(self.frame_folder, fg_color="transparent")
        folder_slots_frame.pack(padx=10, pady=8, fill="x")

        folder_options = ["(なし)", "管理番号", "元のフォルダ名", "アーティスト名", "アルバム名", "CD番号", "Disc番号"]
        default_folder_order = ["管理番号", "元のフォルダ名", "アーティスト名", "アルバム名", "CD番号", "(なし)"]

        self.folder_combos = []
        for i in range(6):
            combo = ctk.CTkOptionMenu(folder_slots_frame, values=folder_options, width=105)
            combo.set(default_folder_order[i])
            combo.pack(side="left", padx=2)
            self.folder_combos.append(combo)

            if i < 5:
                ctk.CTkLabel(folder_slots_frame, text="_", font=("Arial", 16, "bold")).pack(side="left", padx=2)

        # --------------------------------------------------
        # 3. 🎵 ファイル名 並び順設定
        # --------------------------------------------------
        self.frame_file = ctk.CTkFrame(self)
        self.frame_file.pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(self.frame_file, text="【🎵 ファイル名 リネーム設定】", font=("Arial", 13, "bold")).pack(anchor="w", padx=10, pady=8)
        
        file_slots_frame = ctk.CTkFrame(self.frame_file, fg_color="transparent")
        file_slots_frame.pack(padx=10, pady=8, fill="x")

        file_options = ["(なし)", "管理番号", "アーティスト名", "アルバム名", "CD番号", "Disc番号", "Track番号", "曲名"]
        default_file_order = ["CD番号", "Disc番号", "Track番号", "曲名", "(なし)", "(なし)"]

        self.file_combos = []
        for i in range(6):
            combo = ctk.CTkOptionMenu(file_slots_frame, values=file_options, width=105)
            combo.set(default_file_order[i])
            combo.pack(side="left", padx=1)
            self.file_combos.append(combo)

            if i < 5:
                ctk.CTkLabel(file_slots_frame, text="_", font=("Arial", 14, "bold")).pack(side="left", padx=1)

        # --------------------------------------------------
        # 4. プレビュー＆操作エリア
        # --------------------------------------------------
        self.frame_preview_btns = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_preview_btns.pack(pady=(14, 5))

        self.btn_preview = ctk.CTkButton(self.frame_preview_btns, text="プレビュー更新", command=self.update_preview)
        self.btn_preview.pack(side="left", padx=5)

        self.btn_clear = ctk.CTkButton(self.frame_preview_btns, text="クリア", fg_color="gray", hover_color="#555555", command=self.clear_all)
        self.btn_clear.pack(side="left", padx=5)

        self.textbox_preview = ctk.CTkTextbox(self, width=780, height=290)
        self.textbox_preview.pack(pady=5)
        self.textbox_preview.insert("0.0", "👇 ここにファイルやフォルダをドラッグ＆ドロップ！\n")
        self.textbox_preview.drop_target_register(DND_FILES)
        self.textbox_preview.dnd_bind('<<Drop>>', self.drop_files)

        # --------------------------------------------------
        # 5. 最下部アクションエリア
        # --------------------------------------------------
        self.frame_bottom = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_bottom.pack(pady=(8, 10), padx=20, fill="x")

        self.btn_undo = ctk.CTkButton(self.frame_bottom, text="↩️ 元に戻す", fg_color="#d35400", height=40, command=self.undo_rename)
        self.btn_undo.pack(side="left", padx=(0, 10))

        self.btn_execute = ctk.CTkButton(self.frame_bottom, text="リネームを実行", fg_color="green", height=40, font=("Arial", 16, "bold"), command=self.execute_rename)
        self.btn_execute.pack(side="left", fill="x", expand=True)

        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.load_order_config()

        # Commandキー入力と右クリックメニュー
        self.bind("<Command-c>", self.mac_copy)
        self.bind("<Command-v>", self.mac_paste)
        self.bind("<Command-x>", self.mac_cut)
        self.bind("<Command-a>", self.mac_select_all)
        self.create_context_menu()

    # --- 右クリック・コピペ処理（2重貼り付け防止版） ---
    def mac_copy(self, event=None):
        try: 
            self.focus_get().event_generate("<<Copy>>")
            return "break"
        except: pass

    def mac_paste(self, event=None):
        try: 
            self.focus_get().event_generate("<<Paste>>")
            return "break"
        except: pass

    def mac_cut(self, event=None):
        try: 
            self.focus_get().event_generate("<<Cut>>")
            return "break"
        except: pass

    def mac_select_all(self, event=None):
        widget = self.focus_get()
        try:
            widget.select_range(0, 'end')
            widget.icursor('end')
            return "break"
        except: pass

    def create_context_menu(self):
        self.context_menu = tk.Menu(self, tearoff=0, font=("Arial", 11))
        self.context_menu.add_command(label="カット", command=self.menu_cut)
        self.context_menu.add_command(label="コピー", command=self.menu_copy)
        self.context_menu.add_command(label="ペースト", command=self.menu_paste)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="すべて選択", command=self.menu_select_all)

        entries = [self.entry_artist, self.entry_album, self.entry_cd, self.entry_disc, self.entry_track, self.entry_kanri]
        for entry in entries:
            entry.bind("<Button-3>", self.show_context_menu)
            entry.bind("<Button-2>", self.show_context_menu)

    def show_context_menu(self, event):
        event.widget.focus()
        try: self.context_menu.tk_popup(event.x_root, event.y_root)
        finally: self.context_menu.grab_release()

    def menu_cut(self):
        try: self.focus_get().event_generate("<<Cut>>")
        except: pass

    def menu_copy(self):
        try: self.focus_get().event_generate("<<Copy>>")
        except: pass

    def menu_paste(self):
        try: self.focus_get().event_generate("<<Paste>>")
        except: pass

    def menu_select_all(self):
        widget = self.focus_get()
        try:
            widget.select_range(0, 'end')
            widget.icursor('end')
        except: pass

    def on_closing(self):
        self.save_order_config()
        self.destroy()

    def save_order_config(self):
        config_data = {"folder_order": [c.get() for c in self.folder_combos], "file_order": [c.get() for c in self.file_combos]}
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f: json.dump(config_data, f, ensure_ascii=False, indent=4)
        except: pass

    def load_order_config(self):
        if not os.path.exists(CONFIG_FILE): return
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                for combo, val in zip(self.folder_combos, data.get("folder_order", [])): combo.set(val)
                for combo, val in zip(self.file_combos, data.get("file_order", [])): combo.set(val)
        except: pass

    def format_disc_number(self):
        val = self.entry_disc.get().strip()
        return val if not val or "Disc" in val.lower() else f"Disc{val}"

    # --- ロジック ---
    def generate_new_folder_name(self, folder_path):
        mapping = {
            "管理番号": self.entry_kanri.get().strip(),
            "元のフォルダ名": os.path.basename(folder_path),
            "アーティスト名": self.entry_artist.get().strip(),
            "アルバム名": self.entry_album.get().strip(),
            "CD番号": self.entry_cd.get().strip(),
            "Disc番号": self.format_disc_number()
        }
        parts = [mapping[c.get()] for c in self.folder_combos if c.get() in mapping and mapping[c.get()]]
        return "_".join(parts) if parts else os.path.basename(folder_path)

    def generate_new_file_name(self, path, index):
        original_name = os.path.basename(path)
        name_only, ext = os.path.splitext(original_name)

        # iTunes系番号(1-01等)を削除
        clean_title = re.sub(r'^(\d+[-_]\d+|[tT]r?\d+)[\s_\-\.]*', '', name_only)
        if not clean_title: clean_title = name_only

        try: start_track = int(self.entry_track.get())
        except: start_track = 1
        track_str = f"Track{start_track + index}"

        mapping = {
            "管理番号": self.entry_kanri.get().strip(),
            "アーティスト名": self.entry_artist.get().strip(),
            "アルバム名": self.entry_album.get().strip(),
            "CD番号": self.entry_cd.get().strip(),
            "Disc番号": self.format_disc_number(),
            "Track番号": track_str,
            "曲名": clean_title
        }
        parts = [mapping[c.get()] for c in self.file_combos if c.get() in mapping and mapping[c.get()]]
        return "_".join(parts) + ext if parts else original_name

    def drop_files(self, event):
        items = self.tk.splitlist(event.data)
        self.file_paths = []
        for item in items:
            if os.path.isdir(item):
                self.dropped_folders.append(item)
                for root, _, files in os.walk(item):
                    for f in sorted(files):
                        if not f.startswith('.'): self.file_paths.append(os.path.join(root, f))
            elif os.path.isfile(item):
                if not os.path.basename(item).startswith('.'): self.file_paths.append(item)
        self.file_paths.sort()
        self.update_preview()

    def update_preview(self):
        self.textbox_preview.delete("0.0", "end")
        if not self.file_paths and not self.dropped_folders:
            self.textbox_preview.insert("0.0", "ファイルやフォルダがありません。\n")
            return
        
        preview = ""
        if self.dropped_folders and self.switch_folder_enable.get() == 1:
            preview += f"【 📁 フォルダのリネーム ({len(self.dropped_folders)}件) 】\n"
            for f in self.dropped_folders:
                old_name = os.path.basename(f)
                new_name = self.generate_new_folder_name(f)
                preview += f"📁 {old_name}\n   ↓\n✨ {new_name}\n\n"
            preview += "--------------------------------------------------\n\n"
        
        if self.file_paths:
            preview += f"【 🎵 ファイルのリネーム ({len(self.file_paths)}件) 】\n\n"
            for i, p in enumerate(self.file_paths):
                old_name = os.path.basename(p)
                new_name = self.generate_new_file_name(p, i)
                preview += f"🎵 {old_name}\n   ↓\n✨ {new_name}\n\n"
                
        self.textbox_preview.insert("0.0", preview)

    def clear_all(self):
        self.file_paths = []
        self.dropped_folders = []
        self.textbox_preview.delete("0.0", "end")
        self.textbox_preview.insert("0.0", "👇 ここにファイルやフォルダをドラッグ＆ドロップ！\n")

    def execute_rename(self):
        if not self.file_paths and not self.dropped_folders: return
        if not messagebox.askyesno("確認", "リネームを実行しますか？"): return
        
        self.last_rename_history = []
        # ファイルリネーム
        for i, path in enumerate(self.file_paths):
            new_path = os.path.join(os.path.dirname(path), self.generate_new_file_name(path, i))
            os.rename(path, new_path)
            self.last_rename_history.append((path, new_path))
        
        # フォルダリネーム
        if self.switch_folder_enable.get() == 1:
            for f in self.dropped_folders:
                new_f = os.path.join(os.path.dirname(f), self.generate_new_folder_name(f))
                os.rename(f, new_f)
                self.last_rename_history.append((f, new_f))
        
        messagebox.showinfo("完了", "処理が完了しました！")
        self.clear_all()

    def undo_rename(self):
        if not self.last_rename_history: return
        for old, new in reversed(self.last_rename_history): os.rename(new, old)
        messagebox.showinfo("完了", "元に戻しました！")
        self.last_rename_history = []

if __name__ == "__main__":
    app = RenameApp()
    app.mainloop()