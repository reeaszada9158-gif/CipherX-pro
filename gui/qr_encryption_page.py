
"""CipherX QR Code Encryption GUI page."""

from pathlib import Path
import customtkinter as ctk
from tkinter import filedialog, messagebox

from encryption.qr_crypto import (
    encrypt_text_to_qr,
    decrypt_text_from_qr,
    encrypt_file_to_qr,
    decrypt_file_from_qr,
)

BG = "#080E19"
PANEL = "#121F32"
PANEL_LIGHT = "#192A40"
LINE = "#26364B"
ACCENT = "#27D6C1"
BLUE = "#5594FF"
TEXT = "#EDF4FF"
MUTED = "#8DA2BB"


class QREncryptionPage(ctk.CTkFrame):

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")

        self.text_qr_images = []
        self.file_qr_images = []
        self.text_output_dir = None
        self.file_output_dir = None
        self.selected_file = None

        self._build_ui()

    # ==========================================
    # MAIN INTERFACE
    # ==========================================

    def _build_ui(self):

        header = ctk.CTkFrame(self, fg_color="transparent")
        header.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(
            header,
            text="QR CODE ENCRYPTION",
            text_color=ACCENT,
            font=ctk.CTkFont(size=27, weight="bold")
        ).pack(anchor="w")

        ctk.CTkLabel(
            header,
            text="Encrypt text or files with AES-256-GCM, then carry the ciphertext in QR codes.",
            text_color=MUTED,
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", pady=(4, 0))

        info = ctk.CTkFrame(
            self,
            fg_color="#142B3D",
            corner_radius=12,
            border_width=1,
            border_color="#24546A"
        )
        info.pack(fill="x", pady=(0, 14))

        ctk.CTkLabel(
            info,
            text="SECURITY NOTE  •  QR codes contain encrypted data only. Your password is never stored in a QR code.",
            text_color="#B9D5E8",
            font=ctk.CTkFont(size=11),
            wraplength=900,
            justify="left"
        ).pack(anchor="w", padx=15, pady=12)

        self.tabs = ctk.CTkTabview(
            self,
            fg_color=PANEL,
            segmented_button_fg_color=PANEL_LIGHT,
            segmented_button_selected_color=ACCENT,
            segmented_button_selected_hover_color="#20B7A7",
            segmented_button_unselected_color=PANEL_LIGHT,
            text_color=TEXT
        )

        self.tabs.pack(fill="both", expand=True)

        # Create tabs
        self.tabs.add("Text QR")
        self.tabs.add("File QR")

        # TEXT QR SCROLLABLE CONTAINER
        text_tab = self.tabs.tab("Text QR")

        self.text_scroll = ctk.CTkScrollableFrame(
            text_tab,
            fg_color="transparent",
            scrollbar_button_color=ACCENT,
            scrollbar_button_hover_color="#20B7A7"
        )

        self.text_scroll.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=8
        )

        # FILE QR SCROLLABLE CONTAINER
        file_tab = self.tabs.tab("File QR")

        self.file_scroll = ctk.CTkScrollableFrame(
            file_tab,
            fg_color="transparent",
            scrollbar_button_color=ACCENT,
            scrollbar_button_hover_color="#20B7A7"
        )

        self.file_scroll.pack(
            fill="both",
            expand=True,
            padx=8,
            pady=8
        )

        # Build both interfaces
        self._build_text_tab(self.text_scroll)
        self._build_file_tab(self.file_scroll)

    # ==========================================
    # COMMON COMPONENTS
    # ==========================================

    def _label(self, parent, text):

        ctk.CTkLabel(
            parent,
            text=text,
            text_color=TEXT,
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(anchor="w", pady=(10, 5))

    def _password_entry(self, parent):

        entry = ctk.CTkEntry(
            parent,
            height=40,
            show="•",
            placeholder_text="Enter encryption password",
            fg_color=BG,
            border_color=LINE,
            text_color=TEXT
        )

        entry.pack(fill="x", pady=(0, 8))

        return entry

    # ==========================================
    # TEXT QR TAB
    # ==========================================

    def _build_text_tab(self, tab):

        self._label(tab, "TEXT TO ENCRYPT")

        self.text_input = ctk.CTkTextbox(
            tab,
            height=125,
            fg_color=BG,
            border_width=1,
            border_color=LINE,
            text_color=TEXT,
            corner_radius=9
        )

        self.text_input.pack(fill="x", pady=(0, 8))

        self._label(tab, "ENCRYPTION PASSWORD")

        self.text_password = self._password_entry(tab)

        self._label(tab, "OUTPUT FOLDER")

        folder_row = ctk.CTkFrame(
            tab,
            fg_color="transparent"
        )
        folder_row.pack(fill="x")

        self.text_folder_label = ctk.CTkLabel(
            folder_row,
            text="No output folder selected",
            text_color=MUTED,
            anchor="w"
        )

        self.text_folder_label.pack(
            side="left",
            fill="x",
            expand=True
        )

        ctk.CTkButton(
            folder_row,
            text="Choose Folder",
            width=130,
            fg_color=PANEL_LIGHT,
            hover_color=LINE,
            command=lambda: self._choose_folder("text")
        ).pack(side="right")

        ctk.CTkButton(
            tab,
            text="ENCRYPT TEXT → GENERATE QR",
            height=42,
            fg_color=ACCENT,
            hover_color="#20B7A7",
            text_color=BG,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._encrypt_text
        ).pack(fill="x", pady=(18, 8))

        self.text_status = ctk.CTkLabel(
            tab,
            text="Ready",
            text_color=MUTED,
            anchor="w"
        )
        self.text_status.pack(fill="x")

        ctk.CTkFrame(
            tab,
            height=1,
            fg_color=LINE
        ).pack(fill="x", pady=15)

        ctk.CTkLabel(
            tab,
            text="TEXT DECRYPTION",
            text_color=BLUE,
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w")

        ctk.CTkLabel(
            tab,
            text="Select QR images containing your encrypted text.",
            text_color=MUTED,
            font=ctk.CTkFont(size=11)
        ).pack(anchor="w", pady=(3, 8))

        decrypt_row = ctk.CTkFrame(
            tab,
            fg_color="transparent"
        )
        decrypt_row.pack(fill="x")

        self.text_qr_label = ctk.CTkLabel(
            decrypt_row,
            text="No QR images selected",
            text_color=MUTED,
            anchor="w"
        )

        self.text_qr_label.pack(
            side="left",
            fill="x",
            expand=True
        )

        ctk.CTkButton(
            decrypt_row,
            text="Select QR Images",
            width=150,
            fg_color=PANEL_LIGHT,
            hover_color=LINE,
            command=lambda: self._select_qr_images("text")
        ).pack(side="right")

        self._label(tab, "DECRYPTION PASSWORD")

        self.text_decrypt_password = self._password_entry(tab)

        ctk.CTkButton(
            tab,
            text="DECRYPT TEXT",
            height=38,
            fg_color=BLUE,
            hover_color="#3474DB",
            text_color="white",
            command=self._decrypt_text
        ).pack(fill="x", pady=(4, 8))

        self.text_output = ctk.CTkTextbox(
            tab,
            height=110,
            fg_color=BG,
            border_width=1,
            border_color=LINE,
            text_color=TEXT,
            corner_radius=9
        )

        self.text_output.pack(fill="x", pady=(0, 10))

    # ==========================================
    # FILE QR TAB
    # ==========================================

    def _build_file_tab(self, tab):

        ctk.CTkLabel(
            tab,
            text="FILE ENCRYPTION",
            text_color=ACCENT,
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w", pady=(8, 2))

        ctk.CTkLabel(
            tab,
            text="Select a file. CipherX encrypts it and creates one or more numbered QR images.",
            text_color=MUTED,
            font=ctk.CTkFont(size=11),
            wraplength=850,
            justify="left"
        ).pack(anchor="w", pady=(0, 8))

        file_row = ctk.CTkFrame(
            tab,
            fg_color="transparent"
        )
        file_row.pack(fill="x", pady=(4, 8))

        self.file_label = ctk.CTkLabel(
            file_row,
            text="No file selected",
            text_color=MUTED,
            anchor="w"
        )

        self.file_label.pack(
            side="left",
            fill="x",
            expand=True
        )

        ctk.CTkButton(
            file_row,
            text="Choose File",
            width=130,
            fg_color=PANEL_LIGHT,
            hover_color=LINE,
            command=self._choose_file
        ).pack(side="right")

        self._label(tab, "ENCRYPTION PASSWORD")

        self.file_password = self._password_entry(tab)

        self._label(tab, "QR OUTPUT FOLDER")

        out_row = ctk.CTkFrame(
            tab,
            fg_color="transparent"
        )
        out_row.pack(fill="x")

        self.file_folder_label = ctk.CTkLabel(
            out_row,
            text="No output folder selected",
            text_color=MUTED,
            anchor="w"
        )

        self.file_folder_label.pack(
            side="left",
            fill="x",
            expand=True
        )

        ctk.CTkButton(
            out_row,
            text="Choose Folder",
            width=130,
            fg_color=PANEL_LIGHT,
            hover_color=LINE,
            command=lambda: self._choose_folder("file")
        ).pack(side="right")

        ctk.CTkButton(
            tab,
            text="ENCRYPT FILE → GENERATE QR PARTS",
            height=42,
            fg_color=ACCENT,
            hover_color="#20B7A7",
            text_color=BG,
            font=ctk.CTkFont(size=12, weight="bold"),
            command=self._encrypt_file
        ).pack(fill="x", pady=(16, 8))

        self.file_status = ctk.CTkLabel(
            tab,
            text="Ready",
            text_color=MUTED,
            anchor="w"
        )
        self.file_status.pack(fill="x")

        ctk.CTkFrame(
            tab,
            height=1,
            fg_color=LINE
        ).pack(fill="x", pady=15)

        ctk.CTkLabel(
            tab,
            text="FILE DECRYPTION",
            text_color=BLUE,
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w")

        ctk.CTkLabel(
            tab,
            text="Select every QR part from the same set. You can select them in any order.",
            text_color=MUTED,
            font=ctk.CTkFont(size=11),
            wraplength=850,
            justify="left"
        ).pack(anchor="w", pady=(3, 8))

        dec_row = ctk.CTkFrame(
            tab,
            fg_color="transparent"
        )
        dec_row.pack(fill="x")

        self.file_qr_label = ctk.CTkLabel(
            dec_row,
            text="No QR images selected",
            text_color=MUTED,
            anchor="w"
        )

        self.file_qr_label.pack(
            side="left",
            fill="x",
            expand=True
        )

        ctk.CTkButton(
            dec_row,
            text="Select QR Images",
            width=150,
            fg_color=PANEL_LIGHT,
            hover_color=LINE,
            command=lambda: self._select_qr_images("file")
        ).pack(side="right")

        self._label(tab, "DECRYPTION PASSWORD")

        self.file_decrypt_password = self._password_entry(tab)

        ctk.CTkButton(
            tab,
            text="DECRYPT & RESTORE FILE",
            height=40,
            fg_color=BLUE,
            hover_color="#3474DB",
            text_color="white",
            command=self._decrypt_file
        ).pack(fill="x", pady=(5, 8))

        self.file_decrypt_status = ctk.CTkLabel(
            tab,
            text="Ready",
            text_color=MUTED,
            anchor="w"
        )

        self.file_decrypt_status.pack(fill="x", pady=(0, 12))

    # ==========================================
    # FILE AND FOLDER SELECTION
    # ==========================================

    def _choose_folder(self, mode):

        folder = filedialog.askdirectory(
            title="Select QR output folder"
        )

        if not folder:
            return

        if mode == "text":

            self.text_output_dir = folder
            self.text_folder_label.configure(text=folder)

        else:

            self.file_output_dir = folder
            self.file_folder_label.configure(text=folder)

    def _choose_file(self):

        path = filedialog.askopenfilename(
            title="Select a file to encrypt"
        )

        if path:

            self.selected_file = path

            self.file_label.configure(
                text=Path(path).name
            )

    def _select_qr_images(self, mode):

        paths = filedialog.askopenfilenames(
            title="Select all QR images from one CipherX set",
            filetypes=[
                ("PNG images", "*.png"),
                ("All files", "*.*")
            ]
        )

        if not paths:
            return

        if mode == "text":

            self.text_qr_images = list(paths)
            label = self.text_qr_label

        else:

            self.file_qr_images = list(paths)
            label = self.file_qr_label

        label.configure(
            text=f"{len(paths)} QR image(s) selected"
        )

    # ==========================================
    # TEXT ENCRYPTION
    # ==========================================

    def _encrypt_text(self):

        try:

            text = self.text_input.get(
                "1.0", "end"
            ).strip()

            password = self.text_password.get()

            if not text:
                raise ValueError("Enter some text first.")

            if not password:
                raise ValueError("Enter an encryption password.")

            if not self.text_output_dir:
                raise ValueError("Choose an output folder first.")

            paths = encrypt_text_to_qr(
                text,
                password,
                self.text_output_dir
            )

            self.text_status.configure(
                text=f"Success: generated {len(paths)} QR image(s).",
                text_color=ACCENT
            )

            messagebox.showinfo(
                "CipherX QR",
                f"Text encrypted successfully.\nQR images created: {len(paths)}"
            )

        except Exception as exc:

            messagebox.showerror(
                "QR Text Encryption",
                str(exc)
            )

    # ==========================================
    # TEXT DECRYPTION
    # ==========================================

    def _decrypt_text(self):

        try:

            if not self.text_qr_images:
                raise ValueError("Select QR images first.")

            password = self.text_decrypt_password.get()

            if not password:
                raise ValueError("Enter the decryption password.")

            result = decrypt_text_from_qr(
                self.text_qr_images,
                password
            )

            self.text_output.delete(
                "1.0", "end"
            )

            self.text_output.insert(
                "1.0", result
            )

            self.text_status.configure(
                text="Text decrypted and authenticated successfully.",
                text_color=ACCENT
            )

            messagebox.showinfo(
                "CipherX QR",
                "Text decrypted successfully."
            )

        except Exception as exc:

            messagebox.showerror(
                "QR Text Decryption",
                str(exc)
            )

    # ==========================================
    # FILE ENCRYPTION
    # ==========================================

    def _encrypt_file(self):

        try:

            if not self.selected_file:
                raise ValueError("Choose a file first.")

            if not self.file_password.get():
                raise ValueError("Enter an encryption password.")

            if not self.file_output_dir:
                raise ValueError("Choose an output folder first.")

            paths = encrypt_file_to_qr(
                self.selected_file,
                self.file_password.get(),
                self.file_output_dir
            )

            self.file_status.configure(
                text=f"Success: generated {len(paths)} QR image(s).",
                text_color=ACCENT
            )

            messagebox.showinfo(
                "CipherX QR",
                f"File encrypted successfully.\n"
                f"QR images created: {len(paths)}\n\n"
                "Keep every QR part to restore the file."
            )

        except Exception as exc:

            messagebox.showerror(
                "QR File Encryption",
                str(exc)
            )

    # ==========================================
    # FILE DECRYPTION
    # ==========================================

    def _decrypt_file(self):

        try:

            if not self.file_qr_images:
                raise ValueError("Select all QR images first.")

            if not self.file_decrypt_password.get():
                raise ValueError("Enter the decryption password.")

            output = filedialog.asksaveasfilename(
                title="Save restored file",
                initialfile="restored_file",
                defaultextension=""
            )

            if not output:
                return

            result = decrypt_file_from_qr(
                self.file_qr_images,
                self.file_decrypt_password.get(),
                output_path=output
            )

            self.file_decrypt_status.configure(
                text=f"File restored successfully: {result}",
                text_color=ACCENT
            )

            messagebox.showinfo(
                "CipherX QR",
                f"File restored successfully:\n{result}"
            )

        except Exception as exc:

            messagebox.showerror(
                "QR File Decryption",
                str(exc)
            )
