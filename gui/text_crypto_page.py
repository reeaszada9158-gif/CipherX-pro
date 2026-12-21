import customtkinter as ctk
from tkinter import messagebox

from encryption.text_crypto import encrypt_text, decrypt_text


BG = "#080E19"
PANEL = "#121F32"
PANEL_LIGHT = "#192A40"
ACCENT = "#27D6C1"
TEXT = "#EDF4FF"
MUTED = "#8DA2BB"


class TextCryptoPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.create_interface()

    def create_interface(self):
        panel = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0
        )
        panel.pack(fill="both", expand=True, padx=5, pady=5)

        ctk.CTkLabel(
            panel,
            text="TEXT ENCRYPTION CENTER",
            font=ctk.CTkFont(size=23, weight="bold"),
            text_color=ACCENT
        ).pack(anchor="w", padx=15, pady=(15, 5))

        ctk.CTkLabel(
            panel,
            text="Encrypt and decrypt text directly. No files are created.",
            text_color=MUTED,
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=15, pady=(0, 20))

        tabs = ctk.CTkTabview(
            panel,
            fg_color=PANEL,
            segmented_button_fg_color=PANEL_LIGHT,
            segmented_button_selected_color=ACCENT,
            segmented_button_selected_hover_color="#1CA999",
            segmented_button_unselected_color=PANEL_LIGHT,
            segmented_button_unselected_hover_color="#22344D",
            text_color=TEXT
        )
        tabs.pack(fill="both", expand=True, padx=12, pady=8)
        encrypt_tab = tabs.add("Encrypt")
        decrypt_tab = tabs.add("Decrypt")

        self.encrypt_input = self._text_area(encrypt_tab, "TEXT TO ENCRYPT")
        self.encrypt_password = self._password_field(encrypt_tab)
        ctk.CTkButton(
            encrypt_tab,
            text="ENCRYPT TEXT",
            height=44,
            fg_color=ACCENT,
            hover_color="#1CA999",
            text_color=BG,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._encrypt
        ).pack(fill="x", padx=18, pady=(16, 8))
        self.encrypt_output = self._output_area(encrypt_tab, "ENCRYPTED TEXT")

        self.decrypt_input = self._text_area(decrypt_tab, "CIPHER TEXT")
        self.decrypt_password = self._password_field(decrypt_tab)
        ctk.CTkButton(
            decrypt_tab,
            text="DECRYPT TEXT",
            height=44,
            fg_color=ACCENT,
            hover_color="#1CA999",
            text_color=BG,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self._decrypt
        ).pack(fill="x", padx=18, pady=(16, 8))
        self.decrypt_output = self._output_area(decrypt_tab, "DECRYPTED TEXT")

    def _text_area(self, parent, label):
        ctk.CTkLabel(
            parent,
            text=label,
            text_color=TEXT,
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=18, pady=(18, 8))
        text = ctk.CTkTextbox(
            parent,
            height=150,
            fg_color=PANEL_LIGHT,
            text_color=TEXT,
            border_width=1,
            border_color="#2A4160",
            wrap="word"
        )
        text.pack(fill="x", padx=18, pady=(0, 8))
        return text

    def _password_field(self, parent):
        ctk.CTkLabel(
            parent,
            text="PASSWORD",
            text_color=TEXT,
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=18, pady=(12, 8))
        entry = ctk.CTkEntry(
            parent,
            height=42,
            placeholder_text="Enter a strong password",
            show="*"
        )
        entry.pack(fill="x", padx=18, pady=(0, 8))
        return entry

    def _output_area(self, parent, label):
        ctk.CTkLabel(
            parent,
            text=label,
            text_color=TEXT,
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", padx=18, pady=(12, 8))
        text = ctk.CTkTextbox(
            parent,
            height=150,
            fg_color=PANEL_LIGHT,
            text_color=TEXT,
            border_width=1,
            border_color="#2A4160",
            wrap="word"
        )
        text.pack(fill="x", padx=18, pady=(0, 18))
        return text

    def _encrypt(self):
        plain_text = self.encrypt_input.get("1.0", "end").rstrip("\n")
        password = self.encrypt_password.get()

        try:
            result = encrypt_text(plain_text, password)
            self.encrypt_output.delete("1.0", "end")
            self.encrypt_output.insert("1.0", result)
            messagebox.showinfo("CipherX", "Text encrypted successfully.")
        except (ValueError, TypeError) as error:
            messagebox.showerror("CipherX Error", str(error))

    def _decrypt(self):
        cipher_text = self.decrypt_input.get("1.0", "end").strip()
        password = self.decrypt_password.get()

        try:
            result = decrypt_text(cipher_text, password)
            self.decrypt_output.delete("1.0", "end")
            self.decrypt_output.insert("1.0", result)
            messagebox.showinfo("CipherX", "Text decrypted successfully.")
        except (ValueError, TypeError) as error:
            messagebox.showerror("CipherX Error", str(error))
