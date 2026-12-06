
import customtkinter as ctk
import sqlite3
import shutil

from pathlib import Path
from tkinter import messagebox
from datetime import datetime

from database.db import DB_PATH
from security.auth_manager import change_password


class SettingsPage(ctk.CTkFrame):

    def __init__(self, parent, username=None):
        super().__init__(parent, fg_color="transparent")

        self.db_path = Path(DB_PATH)
        self.username = username

        self.pack(fill="both", expand=True, padx=20, pady=15)

        self.create_settings_table()
        self.create_ui()
        self.load_theme()

    # ======================================
    # DATABASE SETTINGS
    # ======================================

    def create_settings_table(self):

        with sqlite3.connect(self.db_path) as connection:
            connection.execute("""
                CREATE TABLE IF NOT EXISTS app_settings (
                    setting_key TEXT PRIMARY KEY,
                    setting_value TEXT
                )
            """)

    def save_setting(self, key, value):

        with sqlite3.connect(self.db_path) as connection:
            connection.execute("""
                INSERT OR REPLACE INTO app_settings
                (setting_key, setting_value)
                VALUES (?, ?)
            """, (key, value))

    def get_setting(self, key, default=None):

        with sqlite3.connect(self.db_path) as connection:
            result = connection.execute("""
                SELECT setting_value
                FROM app_settings
                WHERE setting_key = ?
            """, (key,)).fetchone()

        return result[0] if result else default

    # ======================================
    # THEME
    # ======================================

    def load_theme(self):

        theme = self.get_setting("appearance", "Dark")

        if theme not in ("Dark", "Light", "System"):
            theme = "Dark"

        ctk.set_appearance_mode(theme)
        self.theme_option.set(theme)

    def change_theme(self, selected_theme):

        ctk.set_appearance_mode(selected_theme)
        self.save_setting("appearance", selected_theme)

        messagebox.showinfo(
            "Settings Updated",
            "Appearance preference saved successfully."
        )

    # ======================================
    # MAIN UI
    # ======================================

    def create_ui(self):

        self.scroll_frame = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            scrollbar_button_color="#27D6C1",
            scrollbar_button_hover_color="#5594FF",
            corner_radius=0
        )

        self.scroll_frame.pack(
            fill="both",
            expand=True
        )

        self.scroll_frame.grid_columnconfigure(
            0,
            weight=1
        )

        self.create_header()
        self.create_appearance_section()
        self.create_password_section()
        self.create_database_section()
        self.create_backup_section()
        self.create_about_section()

    def create_header(self):

        ctk.CTkLabel(
            self.scroll_frame,
            text="Settings",
            font=ctk.CTkFont(size=28, weight="bold")
        ).pack(anchor="w", pady=(5, 5))

        ctk.CTkLabel(
            self.scroll_frame,
            text="Manage your CipherX application preferences",
            text_color="gray"
        ).pack(anchor="w", pady=(0, 20))

    def create_card(self, title, description):

        card = ctk.CTkFrame(
            self.scroll_frame,
            corner_radius=12
        )

        card.pack(
            fill="x",
            pady=10
        )

        ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=19, weight="bold")
        ).pack(
            anchor="w",
            padx=20,
            pady=(18, 5)
        )

        ctk.CTkLabel(
            card,
            text=description,
            text_color="gray",
            wraplength=700
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 12)
        )

        return card

    # ======================================
    # APPEARANCE
    # ======================================

    def create_appearance_section(self):

        card = self.create_card(
            "Appearance",
            "Choose your preferred application theme."
        )

        self.theme_option = ctk.CTkOptionMenu(
            card,
            values=["Dark", "Light", "System"],
            command=self.change_theme,
            width=180
        )

        self.theme_option.pack(
            anchor="w",
            padx=20,
            pady=(0, 20)
        )

    # ======================================
    # CHANGE LOGIN PASSWORD
    # ======================================

    def create_password_section(self):

        card = self.create_card(
            "Change Login Password",
            "Update your CipherX account password securely."
        )

        self.current_password = ctk.CTkEntry(
            card,
            placeholder_text="Current Password",
            show="*",
            width=320
        )
        self.current_password.pack(
            anchor="w",
            padx=20,
            pady=7
        )

        self.new_password = ctk.CTkEntry(
            card,
            placeholder_text="New Password",
            show="*",
            width=320
        )
        self.new_password.pack(
            anchor="w",
            padx=20,
            pady=7
        )

        self.confirm_password = ctk.CTkEntry(
            card,
            placeholder_text="Confirm New Password",
            show="*",
            width=320
        )
        self.confirm_password.pack(
            anchor="w",
            padx=20,
            pady=7
        )

        self.show_password = ctk.CTkCheckBox(
            card,
            text="Show passwords",
            command=self.toggle_password_visibility
        )
        self.show_password.pack(
            anchor="w",
            padx=20,
            pady=8
        )

        ctk.CTkButton(
            card,
            text="CHANGE PASSWORD",
            command=self.update_password,
            width=220,
            fg_color="#168F82",
            hover_color="#116E65"
        ).pack(
            anchor="w",
            padx=20,
            pady=(8, 20)
        )

    def toggle_password_visibility(self):

        show = "" if self.show_password.get() else "*"

        self.current_password.configure(show=show)
        self.new_password.configure(show=show)
        self.confirm_password.configure(show=show)

    def update_password(self):

        if not self.username:
            messagebox.showerror(
                "Account Error",
                "Logged-in username is unavailable."
            )
            return

        current = self.current_password.get()
        new = self.new_password.get()
        confirm = self.confirm_password.get()

        if not current or not new or not confirm:
            messagebox.showwarning(
                "Missing Information",
                "Please fill in all password fields."
            )
            return

        if new != confirm:
            messagebox.showwarning(
                "Password Mismatch",
                "New password and confirmation do not match."
            )
            return

        if current == new:
            messagebox.showwarning(
                "Invalid Password",
                "New password must be different."
            )
            return

        try:

            change_password(
                self.username,
                current,
                new
            )

            messagebox.showinfo(
                "Password Changed",
                "Your login password was updated successfully."
            )

            self.current_password.delete(0, "end")
            self.new_password.delete(0, "end")
            self.confirm_password.delete(0, "end")

        except Exception as error:

            messagebox.showerror(
                "Password Change Failed",
                str(error)
            )

    # ======================================
    # DATABASE INFORMATION
    # ======================================

    def create_database_section(self):

        card = self.create_card(
            "Database Information",
            "SQLite database information."
        )

        self.database_location = ctk.CTkLabel(
            card,
            text=f"Location: {self.db_path}",
            text_color="gray",
            wraplength=700,
            justify="left"
        )

        self.database_location.pack(
            anchor="w",
            padx=20,
            pady=5
        )

        self.database_size = ctk.CTkLabel(
            card,
            text=self.get_database_size(),
            text_color="gray"
        )

        self.database_size.pack(
            anchor="w",
            padx=20,
            pady=5
        )

        ctk.CTkButton(
            card,
            text="Refresh Database Information",
            command=self.refresh_database_info,
            width=220
        ).pack(
            anchor="w",
            padx=20,
            pady=(10, 20)
        )

    def get_database_size(self):

        if not self.db_path.exists():
            return "Database size: Database not found"

        size_kb = self.db_path.stat().st_size / 1024

        return f"Database size: {size_kb:.2f} KB"

    def refresh_database_info(self):

        self.database_size.configure(
            text=self.get_database_size()
        )

        self.database_location.configure(
            text=f"Location: {self.db_path}"
        )

        messagebox.showinfo(
            "Database Information",
            "Database information refreshed."
        )

    # ======================================
    # DATABASE BACKUP
    # ======================================

    def create_backup_section(self):

        card = self.create_card(
            "Database Backup",
            "Create a backup copy of your CipherX database."
        )

        ctk.CTkButton(
            card,
            text="Create Database Backup",
            command=self.create_backup,
            width=220
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 20)
        )

    def create_backup(self):

        try:

            if not self.db_path.exists():
                messagebox.showerror(
                    "Backup Error",
                    "Database file was not found."
                )
                return

            backup_folder = (
                self.db_path.parent / "backups"
            )

            backup_folder.mkdir(
                parents=True,
                exist_ok=True
            )

            timestamp = datetime.now().strftime(
                "%Y%m%d_%H%M%S"
            )

            backup_path = backup_folder / (
                f"cipherx_backup_{timestamp}.db"
            )

            with sqlite3.connect(self.db_path) as source:
                with sqlite3.connect(backup_path) as destination:
                    source.backup(destination)

            messagebox.showinfo(
                "Backup Successful",
                f"Database backup created successfully!\n\n"
                f"Location:\n{backup_path}"
            )

        except Exception as error:

            messagebox.showerror(
                "Backup Failed",
                str(error)
            )

    # ======================================
    # ABOUT CIPHERX
    # ======================================

    def create_about_section(self):

        card = self.create_card(
            "About CipherX",
            "CipherX - Advanced File Encryption & Decryption System"
        )

        ctk.CTkLabel(
            card,
            text="Version 1.0",
            text_color="gray"
        ).pack(
            anchor="w",
            padx=20,
            pady=(0, 20)
        )
