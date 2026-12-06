
import customtkinter as ctk

from tkinter import filedialog, messagebox
from pathlib import Path

from security import key_manager
from security.integrity_checker import (
    calculate_sha256,
    verify_sha256,
    get_file_integrity_report
)

from security.digital_signature import (
    sign_file,
    verify_file
)


BG = "#080E19"
PANEL = "#121F32"
ACCENT = "#27D6C1"
TEXT = "#EDF4FF"
MUTED = "#8DA2BB"


# ==================================================
# SECURITY CENTER
# ==================================================

class SecurityPage(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(
            master,
            fg_color="transparent"
        )

        self.hash_file = None
        self.sign_source = None
        self.verify_source = None
        self.signature_file = None

        self.key_lookup = {}

        self.create_interface()
        self.refresh_keys()

    def section(self, parent, title):

        panel = ctk.CTkFrame(
            parent,
            fg_color=PANEL,
            corner_radius=14
        )

        panel.pack(
            fill="x",
            padx=12,
            pady=9
        )

        ctk.CTkLabel(
            panel,
            text=title,
            text_color=ACCENT,
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(
            anchor="w",
            padx=17,
            pady=(16, 12)
        )

        return panel

    def create_interface(self):

        body = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent"
        )

        body.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=10
        )

        ctk.CTkLabel(
            body,
            text="CIPHERX SECURITY CENTER",
            text_color=ACCENT,
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(
            anchor="w",
            padx=14,
            pady=(12, 5)
        )

        ctk.CTkLabel(
            body,
            text="File integrity, cryptographic signatures and verification.",
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=14,
            pady=(0, 15)
        )

        # ==========================================
        # SHA-256 SECTION
        # ==========================================

        hash_panel = self.section(
            body,
            "01  |  SHA-256 FILE INTEGRITY"
        )

        self.hash_label = ctk.CTkLabel(
            hash_panel,
            text="No file selected.",
            text_color=MUTED,
            wraplength=700
        )

        self.hash_label.pack(
            anchor="w",
            padx=17,
            pady=7
        )

        ctk.CTkButton(
            hash_panel,
            text="BROWSE FILE",
            fg_color="#192A40",
            hover_color="#263A56",
            command=self.browse_hash_file
        ).pack(
            fill="x",
            padx=17,
            pady=7
        )

        ctk.CTkButton(
            hash_panel,
            text="GENERATE SHA-256 HASH",
            fg_color=ACCENT,
            hover_color="#1CA999",
            text_color=BG,
            command=self.generate_hash
        ).pack(
            fill="x",
            padx=17,
            pady=7
        )

        ctk.CTkLabel(
            hash_panel,
            text="EXPECTED SHA-256 HASH",
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=17,
            pady=(12, 5)
        )

        self.hash_entry = ctk.CTkEntry(
            hash_panel,
            height=42,
            placeholder_text="Paste the trusted SHA-256 hash here"
        )

        self.hash_entry.pack(
            fill="x",
            padx=17,
            pady=6
        )

        ctk.CTkButton(
            hash_panel,
            text="VERIFY FILE INTEGRITY",
            fg_color="#192A40",
            hover_color="#263A56",
            command=self.verify_hash
        ).pack(
            fill="x",
            padx=17,
            pady=(7, 17)
        )

        # ==========================================
        # DIGITAL SIGNATURE SECTION
        # ==========================================

        signature_panel = self.section(
            body,
            "02  |  DIGITAL SIGNATURE"
        )

        ctk.CTkLabel(
            signature_panel,
            text="SIGN A FILE",
            text_color=TEXT,
            font=ctk.CTkFont(weight="bold")
        ).pack(
            anchor="w",
            padx=17,
            pady=(5, 8)
        )

        self.sign_label = ctk.CTkLabel(
            signature_panel,
            text="No file selected.",
            text_color=MUTED,
            wraplength=700
        )

        self.sign_label.pack(
            anchor="w",
            padx=17,
            pady=5
        )

        ctk.CTkButton(
            signature_panel,
            text="SELECT ORIGINAL FILE",
            fg_color="#192A40",
            command=self.browse_sign_file
        ).pack(
            fill="x",
            padx=17,
            pady=6
        )

        ctk.CTkLabel(
            signature_panel,
            text="SELECT SIGNING KEY",
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=17,
            pady=(10, 5)
        )

        self.sign_key_menu = ctk.CTkOptionMenu(
            signature_panel,
            values=["No saved keys"]
        )

        self.sign_key_menu.pack(
            fill="x",
            padx=17,
            pady=6
        )

        self.sign_password = ctk.CTkEntry(
            signature_panel,
            height=42,
            placeholder_text="Private key password",
            show="*"
        )

        self.sign_password.pack(
            fill="x",
            padx=17,
            pady=7
        )

        ctk.CTkButton(
            signature_panel,
            text="GENERATE DIGITAL SIGNATURE",
            fg_color=ACCENT,
            hover_color="#1CA999",
            text_color=BG,
            command=self.generate_signature
        ).pack(
            fill="x",
            padx=17,
            pady=(7, 18)
        )

        # ==========================================
        # SIGNATURE VERIFICATION
        # ==========================================

        ctk.CTkLabel(
            signature_panel,
            text="VERIFY A SIGNATURE",
            text_color=TEXT,
            font=ctk.CTkFont(weight="bold")
        ).pack(
            anchor="w",
            padx=17,
            pady=(5, 8)
        )

        self.verify_label = ctk.CTkLabel(
            signature_panel,
            text="No original file selected.",
            text_color=MUTED,
            wraplength=700
        )

        self.verify_label.pack(
            anchor="w",
            padx=17,
            pady=5
        )

        ctk.CTkButton(
            signature_panel,
            text="SELECT ORIGINAL FILE",
            fg_color="#192A40",
            command=self.browse_verify_file
        ).pack(
            fill="x",
            padx=17,
            pady=6
        )

        self.signature_label = ctk.CTkLabel(
            signature_panel,
            text="No signature file selected.",
            text_color=MUTED,
            wraplength=700
        )

        self.signature_label.pack(
            anchor="w",
            padx=17,
            pady=5
        )

        ctk.CTkButton(
            signature_panel,
            text="SELECT .CXSIG FILE",
            fg_color="#192A40",
            command=self.browse_signature
        ).pack(
            fill="x",
            padx=17,
            pady=6
        )

        self.verify_key_menu = ctk.CTkOptionMenu(
            signature_panel,
            values=["No saved keys"]
        )

        self.verify_key_menu.pack(
            fill="x",
            padx=17,
            pady=(10, 7)
        )

        ctk.CTkButton(
            signature_panel,
            text="VERIFY DIGITAL SIGNATURE",
            fg_color=ACCENT,
            hover_color="#1CA999",
            text_color=BG,
            command=self.verify_signature
        ).pack(
            fill="x",
            padx=17,
            pady=(7, 18)
        )

        ctk.CTkButton(
            body,
            text="REFRESH SAVED KEYS",
            fg_color="#192A40",
            command=self.refresh_keys
        ).pack(
            fill="x",
            padx=12,
            pady=12
        )

    # ==========================================
    # KEY DROPDOWN
    # ==========================================

    def refresh_keys(self):

        try:

            records = key_manager.list_key_pairs()

            self.key_lookup = {}

            choices = []

            for record in records:

                display = (
                    f"{record['key_name']} | "
                    f"{record['key_id'][:8]}"
                )

                choices.append(display)

                self.key_lookup[display] = record["key_id"]

            if not choices:
                choices = ["No saved keys"]

            self.sign_key_menu.configure(values=choices)
            self.verify_key_menu.configure(values=choices)

            self.sign_key_menu.set(choices[0])
            self.verify_key_menu.set(choices[0])

        except Exception as error:

            messagebox.showerror(
                "Key Vault Error",
                str(error)
            )

    def selected_key_id(self, menu):

        selected = menu.get()

        key_id = self.key_lookup.get(selected)

        if not key_id:
            raise ValueError("Please generate an RSA key first.")

        return key_id

    # ==========================================
    # HASH FUNCTIONS
    # ==========================================

    def browse_hash_file(self):

        selected = filedialog.askopenfilename()

        if selected:

            self.hash_file = Path(selected)

            self.hash_label.configure(
                text=str(self.hash_file),
                text_color=ACCENT
            )

    def generate_hash(self):

        if not self.hash_file:

            messagebox.showwarning(
                "File Required",
                "Select a file first."
            )
            return

        try:

            report = get_file_integrity_report(
                self.hash_file
            )

            self.hash_entry.delete(0, "end")

            self.hash_entry.insert(
                0,
                report["sha256"]
            )

            messagebox.showinfo(
                "SHA-256 Generated",
                f"File: {report['file_name']}\n"
                f"Size: {report['file_size']} bytes\n\n"
                f"SHA-256:\n{report['sha256']}"
            )

        except Exception as error:

            messagebox.showerror(
                "Hash Error",
                str(error)
            )

    def verify_hash(self):

        if not self.hash_file:

            messagebox.showwarning(
                "File Required",
                "Select a file first."
            )
            return

        expected = self.hash_entry.get().strip()

        if not expected:

            messagebox.showwarning(
                "Hash Required",
                "Enter a trusted expected hash."
            )
            return

        try:

            valid = verify_sha256(
                self.hash_file,
                expected
            )

            if valid:

                messagebox.showinfo(
                    "Integrity Verified",
                    "The file matches the trusted SHA-256 hash."
                )

            else:

                messagebox.showwarning(
                    "Integrity Check Failed",
                    "The file does not match the expected SHA-256 hash."
                )

        except Exception as error:

            messagebox.showerror(
                "Integrity Error",
                str(error)
            )

    # ==========================================
    # SIGNATURE FUNCTIONS
    # ==========================================

    def browse_sign_file(self):

        selected = filedialog.askopenfilename()

        if selected:

            self.sign_source = Path(selected)

            self.sign_label.configure(
                text=str(self.sign_source),
                text_color=ACCENT
            )

    def generate_signature(self):

        if not self.sign_source:

            messagebox.showwarning(
                "File Required",
                "Select an original file first."
            )
            return

        password = self.sign_password.get()

        if not password:

            messagebox.showwarning(
                "Password Required",
                "Enter your private key password."
            )
            return

        try:

            key_id = self.selected_key_id(
                self.sign_key_menu
            )

            destination = filedialog.asksaveasfilename(
                title="Save digital signature",
                initialfile=self.sign_source.name + ".cxsig",
                defaultextension=".cxsig",
                filetypes=[
                    ("CipherX signatures", "*.cxsig")
                ]
            )

            if not destination:
                return

            private_key = key_manager.load_private_key(
                key_id,
                password
            )

            sign_file(
                self.sign_source,
                destination,
                private_key
            )

            messagebox.showinfo(
                "Signature Created",
                f"Digital signature saved successfully:\n\n{destination}"
            )

        except Exception as error:

            messagebox.showerror(
                "Signature Error",
                str(error)
            )

        finally:

            self.sign_password.delete(0, "end")

    def browse_verify_file(self):

        selected = filedialog.askopenfilename()

        if selected:

            self.verify_source = Path(selected)

            self.verify_label.configure(
                text=str(self.verify_source),
                text_color=ACCENT
            )

    def browse_signature(self):

        selected = filedialog.askopenfilename(
            filetypes=[
                ("CipherX signature", "*.cxsig")
            ]
        )

        if selected:

            self.signature_file = Path(selected)

            self.signature_label.configure(
                text=str(self.signature_file),
                text_color=ACCENT
            )

    def verify_signature(self):

        if not self.verify_source or not self.signature_file:

            messagebox.showwarning(
                "Files Required",
                "Select the original file and its signature."
            )
            return

        try:

            key_id = self.selected_key_id(
                self.verify_key_menu
            )

            public_key = key_manager.load_public_key(
                key_id
            )

            valid = verify_file(
                self.verify_source,
                self.signature_file,
                public_key
            )

            if valid:

                messagebox.showinfo(
                    "Signature Valid",
                    "The digital signature is valid."
                )

            else:

                messagebox.showwarning(
                    "Signature Invalid",
                    "The signature does not match this file and public key."
                )

        except Exception as error:

            messagebox.showerror(
                "Verification Error",
                str(error)
            )


# ==================================================
# KEY VAULT PAGE
# ==================================================

class KeyVaultPage(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(
            master,
            fg_color="transparent"
        )

        self.key_lookup = {}

        self.create_interface()
        self.refresh_keys()

    def create_interface(self):

        body = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent"
        )

        body.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=10
        )

        ctk.CTkLabel(
            body,
            text="CIPHERX KEY VAULT",
            text_color=ACCENT,
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(
            anchor="w",
            padx=14,
            pady=(12, 5)
        )

        ctk.CTkLabel(
            body,
            text="Generate, store and manage RSA key pairs.",
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=14,
            pady=(0, 18)
        )

        # Generation panel
        panel = ctk.CTkFrame(
            body,
            fg_color=PANEL,
            corner_radius=14
        )

        panel.pack(
            fill="x",
            padx=12,
            pady=8
        )

        ctk.CTkLabel(
            panel,
            text="GENERATE RSA KEY PAIR",
            text_color=ACCENT,
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(
            anchor="w",
            padx=17,
            pady=(17, 10)
        )

        self.name_entry = ctk.CTkEntry(
            panel,
            height=42,
            placeholder_text="Enter key name"
        )

        self.name_entry.pack(
            fill="x",
            padx=17,
            pady=7
        )

        self.password_entry = ctk.CTkEntry(
            panel,
            height=42,
            placeholder_text="Create private key password",
            show="*"
        )

        self.password_entry.pack(
            fill="x",
            padx=17,
            pady=7
        )

        self.confirm_entry = ctk.CTkEntry(
            panel,
            height=42,
            placeholder_text="Confirm private key password",
            show="*"
        )

        self.confirm_entry.pack(
            fill="x",
            padx=17,
            pady=7
        )

        ctk.CTkLabel(
            panel,
            text="RSA KEY SIZE",
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=17,
            pady=(10, 5)
        )

        self.size_menu = ctk.CTkOptionMenu(
            panel,
            values=["2048", "3072", "4096"]
        )

        self.size_menu.set("3072")

        self.size_menu.pack(
            fill="x",
            padx=17,
            pady=7
        )

        ctk.CTkButton(
            panel,
            text="GENERATE RSA KEY PAIR",
            height=44,
            fg_color=ACCENT,
            hover_color="#1CA999",
            text_color=BG,
            command=self.generate_keys
        ).pack(
            fill="x",
            padx=17,
            pady=(12, 18)
        )

        # Saved keys panel
        saved = ctk.CTkFrame(
            body,
            fg_color=PANEL,
            corner_radius=14
        )

        saved.pack(
            fill="x",
            padx=12,
            pady=9
        )

        ctk.CTkLabel(
            saved,
            text="SAVED KEY RECORDS",
            text_color=ACCENT,
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(
            anchor="w",
            padx=17,
            pady=(17, 10)
        )

        self.key_list = ctk.CTkTextbox(
            saved,
            height=170,
            fg_color="#0D1726",
            text_color=TEXT
        )

        self.key_list.pack(
            fill="x",
            padx=17,
            pady=8
        )

        self.key_menu = ctk.CTkOptionMenu(
            saved,
            values=["No saved keys"]
        )

        self.key_menu.pack(
            fill="x",
            padx=17,
            pady=7
        )

        ctk.CTkButton(
            saved,
            text="EXPORT SELECTED PUBLIC KEY",
            fg_color="#192A40",
            hover_color="#263A56",
            command=self.export_key
        ).pack(
            fill="x",
            padx=17,
            pady=7
        )

        ctk.CTkButton(
            saved,
            text="REFRESH KEY LIST",
            fg_color="#192A40",
            hover_color="#263A56",
            command=self.refresh_keys
        ).pack(
            fill="x",
            padx=17,
            pady=(7, 18)
        )

        ctk.CTkLabel(
            body,
            text=(
                "Private key files are password-protected. "
                "Never share your private key or its password."
            ),
            text_color=MUTED,
            wraplength=700
        ).pack(
            anchor="w",
            padx=15,
            pady=15
        )

    # ==========================================
    # GENERATE KEYS
    # ==========================================

    def generate_keys(self):

        name = self.name_entry.get().strip()

        password = self.password_entry.get()

        confirm = self.confirm_entry.get()

        if not name or not password or not confirm:

            messagebox.showwarning(
                "Missing Information",
                "Complete all fields first."
            )
            return

        if password != confirm:

            messagebox.showwarning(
                "Password Mismatch",
                "Both passwords must match."
            )
            return

        if len(password) < 8:

            messagebox.showwarning(
                "Weak Password",
                "Use at least 8 characters."
            )
            return

        try:

            key_size = int(self.size_menu.get())

            self.update_idletasks()

            result = key_manager.generate_rsa_key_pair(
                name,
                password,
                key_size=key_size
            )

            messagebox.showinfo(
                "RSA Key Pair Created",
                f"Key: {result['key_name']}\n\n"
                f"RSA Size: {result['key_size']}\n\n"
                "Private key is password-protected.\n"
                "Public key can be shared."
            )

            self.name_entry.delete(0, "end")
            self.password_entry.delete(0, "end")
            self.confirm_entry.delete(0, "end")

            self.refresh_keys()

        except Exception as error:

            messagebox.showerror(
                "Key Generation Error",
                str(error)
            )

    # ==========================================
    # REFRESH KEYS
    # ==========================================

    def refresh_keys(self):

        try:

            records = key_manager.list_key_pairs()

            self.key_lookup = {}

            choices = []
            lines = []

            for record in records:

                display = (
                    f"{record['key_name']} | "
                    f"{record['key_id'][:8]}"
                )

                choices.append(display)

                self.key_lookup[display] = record["key_id"]

                lines.extend([
                    f"Name: {record['key_name']}",
                    f"Key ID: {record['key_id']}",
                    f"Created: {record['created_at']}",
                    f"Public file: {record['public_key_file']}",
                    "-" * 35
                ])

            if not choices:
                choices = ["No saved keys"]
                lines = ["No RSA key pairs have been generated."]

            self.key_menu.configure(values=choices)
            self.key_menu.set(choices[0])

            self.key_list.configure(state="normal")
            self.key_list.delete("1.0", "end")
            self.key_list.insert("1.0", "\n".join(lines))
            self.key_list.configure(state="disabled")

        except Exception as error:

            messagebox.showerror(
                "Key Vault Error",
                str(error)
            )

    # ==========================================
    # EXPORT PUBLIC KEY
    # ==========================================

    def export_key(self):

        selected = self.key_menu.get()

        key_id = self.key_lookup.get(selected)

        if not key_id:

            messagebox.showwarning(
                "Key Required",
                "Generate an RSA key pair first."
            )
            return

        destination = filedialog.asksaveasfilename(
            title="Export public key",
            defaultextension=".pem",
            filetypes=[
                ("PEM public keys", "*.pem")
            ]
        )

        if not destination:
            return

        try:

            key_manager.export_public_key(
                key_id,
                destination
            )

            messagebox.showinfo(
                "Public Key Exported",
                f"Public key saved:\n{destination}"
            )

        except Exception as error:

            messagebox.showerror(
                "Export Error",
                str(error)
            )
