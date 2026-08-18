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

# 保存先をパソコンのホームディレクトリ（絶対見失わない場所）に変更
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

        # ★ 追加：管理番号
        ctk.CTkLabel(self.frame_master, text="管理番号:").grid(row=3, column=2, padx=10, pady=5, sticky="e")
        self.entry_kanri = ctk.CTkEntry(self.frame_master, width=120)
        self.entry_kanri.grid(row=3, column=3, padx=5, pady=5, sticky="w")

        # --------------------------------------------------
        # 2. 📁 フォルダ名 並び順設定（6枠に拡張！）
        # --------------------------------------------------
        self.frame_folder = ctk.CTkFrame(self)
        self.frame_folder.pack(pady=5, padx=20, fill="x")

        self.switch_folder_enable = ctk.CTkSwitch(self.frame_folder, text="📁 フォルダ名も変更する", font=("Arial", 13, "bold"))
        self.switch_folder_enable.pack(anchor="w", padx=10, pady=8)

        ctk.CTkLabel(self.frame_folder, text="フォルダ名の順番（間に自動で '_' が入ります）:", font=("Arial", 12)).pack(anchor="w", padx=10, pady=2)

        folder_slots_frame = ctk.CTkFrame(self.frame_folder, fg_color="transparent")
        folder_slots_frame.pack(padx=10, pady=8, fill="x")

        # ★ 変更：管理番号を追加
        folder_options = ["(なし)", "管理番号", "元のフォルダ名", "アーティスト名", "アルバム名", "CD番号", "Disc番号"]
        default_folder_order = ["管理番号", "元のフォルダ名", "アーティスト名", "アルバム名", "CD番号", "(なし)"]

        self.folder_combos = []
        for i in range(6): # ★ 5枠から6枠に変更
            combo = ctk.CTkOptionMenu(folder_slots_frame, values=folder_options, width=105)
            combo.set(default_folder_order[i])
            combo.pack(side="left", padx=2)
            self.folder_combos.append(combo)

            if i < 5: # ★ 枠が増えたので調整
                ctk.CTkLabel(folder_slots_frame, text="_", font=("Arial", 16, "bold")).pack(side="left", padx=2)

        # --------------------------------------------------
        # 3. 🎵 ファイル名 並び順設定
        # --------------------------------------------------
        self.frame_file = ctk.CTkFrame(self)
        self.frame_file.pack(pady=5, padx=20, fill="x")

        ctk.CTkLabel(self.frame_file, text="【🎵 ファイル名 リネーム設定】", font=("Arial", 13, "bold")).pack(anchor="w", padx=10, pady=8)
        ctk.CTkLabel(self.frame_file, text="ファイル名の順番（間に自動で '_' が入ります）:", font=("Arial", 12)).pack(anchor="w", padx=10, pady=2)

        file_slots_frame = ctk.CTkFrame(self.frame_file, fg_color="transparent")
        file_slots_frame.pack(padx=10, pady=8, fill="x")

        # ファイル名にも管理番号を使えるように一応追加しておきます！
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
        self.textbox_preview.insert("0.0", "👇 ここにファイルやフォルダをドラッグ＆ドロップしてください！\n")
        self.textbox_preview.drop_target_register(DND_FILES)
        self.textbox_preview.dnd_bind('<<Drop>>', self.drop_files)

        # --------------------------------------------------
        # 5. 最下部アクションエリア
        # --------------------------------------------------
        self.frame_bottom = ctk.CTkFrame(self, fg_color="transparent")
        self.frame_bottom.pack(pady=(8, 10), padx=20, fill="x")

        self.btn_undo = ctk.CTkButton(
            self.frame_bottom, 
            text="↩️ 元に戻す (Undo)", 
            fg_color="#d35400", 
            hover_color="#e67e22", 
            height=40,
            command=self.undo_rename
        )
        self.btn_undo.pack(side="left", padx=(0, 10))

        self.btn_execute = ctk.CTkButton(
            self.frame_bottom, 
            text="リネームを実行", 
            fg_color="green", 
            hover_color="darkgreen", 
            height=40,
            font=("Arial", 16, "bold"),
            command=self.execute_rename
        )
        self.btn_execute.pack(side="left", fill="x", expand=True)

        # ★前回のエラー修正：アプリ終了時の処理
        self.protocol("WM_DELETE_WINDOW", self.on_closing)
        self.load_order_config()

        # ==================================================
        # Mac用コピペショートカット
        # ==================================================
        self.bind("<Command-c>", self.mac_copy)
        self.bind("<Command-v>", self.mac_paste)
        self.bind("<Command-x>", self.mac_cut)
        self.bind("<Command-a>", self.mac_select_all)

        # 右クリックメニューの作成
        self.create_context_menu()

    # --- 右クリック・コピペ処理 ---
    def mac_copy(self, event=None):
        try: self.focus_get().event_generate("<<Copy>>")
        except: pass

    def mac_paste(self, event=None):
        try: self.focus_get().event_generate("<<Paste>>")
        except: pass

    def mac_cut(self, event=None):
        try: self.focus_get().event_generate("<<Cut>>")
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
        self.context_menu.add_command(label="カット (Cut)", command=self.menu_cut)
        self.context_menu.add_command(label="コピー (Copy)", command=self.menu_copy)
        self.context_menu.add_command(label="ペースト (Paste)", command=self.menu_paste)
        self.context_menu.add_separator()
        self.context_menu.add_command(label="すべて選択", command=self.menu_select_all)

        # ★ 追加：管理番号にも右クリックメニューを適用
        entries = [self.entry_artist, self.entry_album, self.entry_cd, self.entry_disc, self.entry_track, self.entry_kanri]
        for entry in entries:
            entry.bind("<Button-3>", self.show_context_menu)
            entry.bind("<Button-2>", self.show_context_menu)
            entry.bind("<Control-Button-1>", self.show_context_menu)

    def show_context_menu(self, event):
        event.widget.focus()
        try:
            self.context_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.context_menu.grab_release()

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

    # ★前回のエラー修正：閉じる時の保存処理
    def on_closing(self):
        self.save_order_config()
        self.destroy()

    # --- 並び順設定のみの保存・読み込み ---
    def save_order_config(self):
        config_data = {
            "folder_order": [combo.get() for combo in self.folder_combos],
            "file_order": [combo.get() for combo in self.file_combos]
        }
        try:
            with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                json.dump(config_data, f, ensure_ascii=False, indent=4)
        except Exception as e:
            print(f"並び順の保存に失敗しました: {e}")

    def load_order_config(self):
        if not os.path.exists(CONFIG_FILE):
            return
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                config_data = json.load(f)

            if "folder_order" in config_data:
                for combo, val in zip(self.folder_combos, config_data["folder_order"]):
                    combo.set(val)

            if "file_order" in config_data:
                for combo, val in zip(self.file_combos, config_data["file_order"]):
                    combo.set(val)
        except Exception as e:
            print(f"並び順の読み込みに失敗しました: {e}")

    def format_disc_number(self):
        raw_val = self.entry_disc.get().strip()
        if not raw_val or "Disc" in raw_val.lower():
            return raw_val
        return f"Disc{raw_val}"

    # --- リネーム文字の生成ロジック ---
    def generate_new_folder_name(self, folder_path):
        mapping = {
            "管理番号": self.entry_kanri.get().strip(), # ★ 追加！
            "元のフォルダ名": os.path.basename(folder_path),
            "アーティスト名": self.entry_artist.get().strip(),
            "アルバム名": self.entry_album.get().strip(),
            "CD番号": self.entry_cd.get().strip(),
            "Disc番号": self.format_disc_number()
        }

        parts = []
        for combo in self.folder_combos:
            val = combo.get()
            if val in mapping and mapping[val]:
                parts.append(mapping[val])

        if not parts:
            return os.path.basename(folder_path)

        return "_".join(parts)

    def generate_new_file_name(self, path, index):
        original_name = os.path.basename(path)
        name_only, ext = os.path.splitext(original_name)

        clean_title = re.sub(r'^\d+[\s_\-\.]*', '', name_only)
        if not clean_title:
            clean_title = name_only

        try:
            start_track = int(self.entry_track.get())
        except ValueError:
            start_track = 1

        track_str = f"Tr{start_track + index}"

        mapping = {
            "管理番号": self.entry_kanri.get().strip(), # ★ 追加！（ファイル名にも使えるようにしました）
            "アーティスト名": self.entry_artist.get().strip(),
            "アルバム名": self.entry_album.get().strip(),
            "CD番号": self.entry_cd.get().strip(),
            "Disc番号": self.format_disc_number(),
            "Track番号": track_str,
            "曲名": clean_title
        }

        parts = []
        for combo in self.file_combos:
            val = combo.get()
            if val in mapping and mapping[val]:
                parts.append(mapping[val])

        if not parts:
            return original_name

        return "_".join(parts) + ext

    # --- ドラッグ＆ドロップ処理 ---
    def drop_files(self, event):
        items = self.tk.splitlist(event.data)
        self.dropped_folders = []
        self.file_paths = []

        for item in items:
            if os.path.isdir(item):
                self.dropped_folders.append(item)
                for root, _, files in os.walk(item):
                    for f in sorted(files):
                        if not f.startswith('.'):
                            self.file_paths.append(os.path.join(root, f))
            elif os.path.isfile(item):
                if not os.path.basename(item).startswith('.'):
                    self.file_paths.append(item)

        self.file_paths.sort()
        self.update_preview()

    def update_preview(self):
        self.textbox_preview.delete("0.0", "end")

        if not self.dropped_folders and not self.file_paths:
            self.textbox_preview.insert("0.0", "ファイルやフォルダがありません。\n")
            return

        preview_text = ""

        # 1. フォルダ変更プレビュー
        if self.dropped_folders and self.switch_folder_enable.get() == 1:
            preview_text += f"【 📁 フォルダのリネーム ({len(self.dropped_folders)}件) 】\n"
            for folder_path in self.dropped_folders:
                old_folder = os.path.basename(folder_path)
                new_folder = self.generate_new_folder_name(folder_path)
                preview_text += f"📁 {old_folder}\n   ↓\n✨ {new_folder}\n\n"
            preview_text += "--------------------------------------------------\n\n"

        # 2. ファイル変更プレビュー
        if self.file_paths:
            preview_text += f"【 🎵 ファイルのリネーム ({len(self.file_paths)}件) 】\n\n"
            for index, path in enumerate(self.file_paths):
                original_name = os.path.basename(path)
                new_name = self.generate_new_file_name(path, index)
                preview_text += f"🎵 {original_name}\n   ↓\n✨ {new_name}\n\n"

        self.textbox_preview.insert("0.0", preview_text)

    def clear_all(self):
        self.file_paths = []
        self.dropped_folders = []
        self.textbox_preview.delete("0.0", "end")
        self.textbox_preview.insert("0.0", "👇 ここにファイルやフォルダをドラッグ＆ドロップしてください！\n（クリアされました）\n")

    # --- リネーム実行処理 ---
    def execute_rename(self):
        if not self.file_paths and not self.dropped_folders:
            messagebox.showwarning("警告", "対象のファイルやフォルダがありません。")
            return

        confirm = messagebox.askyesno("確認", "ファイル・フォルダのリネームを実行します。\nよろしいですか？")
        if not confirm:
            return

        self.last_rename_history = []
        success_count = 0
        error_count = 0

        # Step 1: ファイルのリネーム
        new_file_paths = []
        for index, path in enumerate(self.file_paths):
            folder_path = os.path.dirname(path)
            new_name = self.generate_new_file_name(path, index)
            new_path = os.path.join(folder_path, new_name)

            try:
                os.rename(path, new_path)
                self.last_rename_history.append((path, new_path))
                new_file_paths.append(new_path)
                success_count += 1
            except Exception as e:
                print(f"ファイルエラー ({path}): {e}")
                new_file_paths.append(path)
                error_count += 1

        self.file_paths = new_file_paths

        # Step 2: フォルダのリネーム
        if self.switch_folder_enable.get() == 1 and self.dropped_folders:
            new_dropped_folders = []
            for folder_path in self.dropped_folders:
                parent_dir = os.path.dirname(folder_path)
                new_folder_name = self.generate_new_folder_name(folder_path)
                new_folder_path = os.path.join(parent_dir, new_folder_name)

                if folder_path != new_folder_path:
                    try:
                        os.rename(folder_path, new_folder_path)
                        self.last_rename_history.append((folder_path, new_folder_path))

                        self.file_paths = [
                            p.replace(folder_path, new_folder_path, 1) for p in self.file_paths
                        ]
                        new_dropped_folders.append(new_folder_path)
                        success_count += 1
                    except Exception as e:
                        print(f"フォルダエラー ({folder_path}): {e}")
                        new_dropped_folders.append(folder_path)
                        error_count += 1
                else:
                    new_dropped_folders.append(folder_path)

            self.dropped_folders = new_dropped_folders

        self.update_preview()

        if error_count == 0:
            messagebox.showinfo("完了", f"🎉 {success_count}件の処理が正常に完了しました！")
        else:
            messagebox.showwarning("一部完了", f"{success_count}件成功、{error_count}件でエラーが発生しました。")

    # --- 元に戻す (Undo) 処理 ---
    def undo_rename(self):
        if not self.last_rename_history:
            messagebox.showinfo("情報", "元に戻せるリネーム履歴がありません。")
            return

        confirm = messagebox.askyesno("確認", f"直前の {len(self.last_rename_history)} 件のリネームを取り消し、元の名称に戻しますか？")
        if not confirm:
            return

        restored_count = 0
        error_count = 0

        for old_path, new_path in reversed(self.last_rename_history):
            try:
                if os.path.exists(new_path):
                    os.rename(new_path, old_path)
                    restored_count += 1
                else:
                    error_count += 1
            except Exception as e:
                print(f"Undoエラー ({new_path}): {e}")
                error_count += 1

        self.last_rename_history = []
        self.clear_all()
        messagebox.showinfo("復元完了", f"↩️ {restored_count} 件のファイル/フォルダを元の名称に戻しました！")

if __name__ == "__main__":
    app = RenameApp()
    app.mainloop()