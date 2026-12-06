
import time
from pathlib import Path
import customtkinter as ctk

from tkinter import filedialog, messagebox

from encryption import hybrid
from security import key_manager
from database.history import log_operation


BG = "#080E19"
PANEL = "#121F32"
ACCENT = "#27D6C1"
TEXT = "#EDF4FF"
MUTED = "#8DA2BB"


class HybridPage(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(
            master,
            fg_color="transparent"
        )

        self.selected_file = None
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
            padx=15,
            pady=10
        )

        ctk.CTkLabel(
            body,
            text="RSA + AES HYBRID ENCRYPTION",
            text_color=ACCENT,
            font=ctk.CTkFont(size=23, weight="bold")
        ).pack(
            anchor="w",
            padx=12,
            pady=(15, 5)
        )

        ctk.CTkLabel(
            body,
            text="Advanced public-key file protection and secure decryption.",
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=12,
            pady=(0, 20)
        )

        # Operation selection
        card = ctk.CTkFrame(
            body,
            fg_color=PANEL,
            corner_radius=14
        )

        card.pack(
            fill="x",
            padx=10,
            pady=8
        )

        ctk.CTkLabel(
            card,
            text="SELECT OPERATION",
            text_color=TEXT,
            font=ctk.CTkFont(weight="bold")
        ).pack(
            anchor="w",
            padx=17,
            pady=(17, 8)
        )

        self.operation_menu = ctk.CTkOptionMenu(
            card,
            values=["Encrypt", "Decrypt"],
            height=40,
            command=self.on_operation_change
        )

        self.operation_menu.pack(
            fill="x",
            padx=17,
            pady=(0, 15)
        )

        # File selection
        ctk.CTkLabel(
            card,
            text="SELECT FILE",
            text_color=TEXT,
            font=ctk.CTkFont(weight="bold")
        ).pack(
            anchor="w",
            padx=17,
            pady=(5, 8)
        )

        self.file_label = ctk.CTkLabel(
            card,
            text="No file selected.",
            text_color=MUTED,
            wraplength=650
        )

        self.file_label.pack(
            anchor="w",
            padx=17,
            pady=6
        )

        ctk.CTkButton(
            card,
            text="BROWSE FILE",
            fg_color="#192A40",
            hover_color="#263A56",
            command=self.browse_file
        ).pack(
            fill="x",
            padx=17,
            pady=(6, 17)
        )

        # RSA key selection
        key_card = ctk.CTkFrame(
            body,
            fg_color=PANEL,
            corner_radius=14
        )

        key_card.pack(
            fill="x",
            padx=10,
            pady=8
        )

        ctk.CTkLabel(
            key_card,
            text="RSA KEY VAULT",
            text_color=ACCENT,
            font=ctk.CTkFont(weight="bold")
        ).pack(
            anchor="w",
            padx=17,
            pady=(17, 8)
        )

        self.key_menu = ctk.CTkOptionMenu(
            key_card,
            values=["No saved keys"]
        )

        self.key_menu.pack(
            fill="x",
            padx=17,
            pady=7
        )

        ctk.CTkButton(
            key_card,
            text="REFRESH SAVED KEYS",
            fg_color="#192A40",
            command=self.refresh_keys
        ).pack(
            fill="x",
            padx=17,
            pady=(5, 17)
        )

        # Private key password
        self.password_label = ctk.CTkLabel(
            body,
            text="PRIVATE KEY PASSWORD (DECRYPTION ONLY)",
            text_color=TEXT,
            font=ctk.CTkFont(weight="bold")
        )

        self.password_label.pack(
            anchor="w",
            padx=23,
            pady=(15, 6)
        )

        self.password_entry = ctk.CTkEntry(
            body,
            height=42,
            placeholder_text="Required for decryption",
            show="*"
        )

        self.password_entry.pack(
            fill="x",
            padx=22,
            pady=5
        )

        # Main operation button
        self.action_button = ctk.CTkButton(
            body,
            text="ENCRYPT FOR RECIPIENT",
            height=48,
            fg_color=ACCENT,
            hover_color="#1CA999",
            text_color=BG,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.process_file
        )

        self.action_button.pack(
            fill="x",
            padx=12,
            pady=20
        )

        self.status_label = ctk.CTkLabel(
            body,
            text="HYBRID ENGINE READY",
            text_color=ACCENT
        )

        self.status_label.pack(
            anchor="w",
            padx=17,
            pady=10
        )

        ctk.CTkLabel(
            body,
            text=(
                "AES-256-GCM protects file contents. "
                "RSA-OAEP protects the temporary AES key. "
                "Only the matching private key can decrypt."
            ),
            text_color=MUTED,
            wraplength=700,
            justify="left"
        ).pack(
            anchor="w",
            padx=17,
            pady=15
        )

        self.on_operation_change("Encrypt")

    # =====================================
    # KEY VAULT
    # =====================================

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

            self.key_menu.configure(values=choices)
            self.key_menu.set(choices[0])

        except Exception as error:

            messagebox.showerror(
                "Key Vault Error",
                str(error)
            )

    def get_selected_key(self):

        selected = self.key_menu.get()

        key_id = self.key_lookup.get(selected)

        if not key_id:
            raise ValueError(
                "No RSA key found. Generate a key pair in Key Vault first."
            )

        return key_id

    # =====================================
    # OPERATION CHANGE
    # =====================================

    def on_operation_change(self, operation):

        self.selected_file = None

        self.file_label.configure(
            text="No file selected.",
            text_color=MUTED
        )

        if operation == "Encrypt":

            self.action_button.configure(
                text="ENCRYPT FOR RECIPIENT"
            )

            self.password_entry.configure(
                state="disabled"
            )

            self.password_label.configure(
                text="PRIVATE KEY PASSWORD (NOT REQUIRED)"
            )

        else:

            self.action_button.configure(
                text="DECRYPT WITH PRIVATE KEY"
            )

            self.password_entry.configure(
                state="normal"
            )

            self.password_label.configure(
                text="PRIVATE KEY PASSWORD"
            )

    # =====================================
    # FILE SELECTION
    # =====================================

    def browse_file(self):

        if self.operation_menu.get() == "Encrypt":

            selected = filedialog.askopenfilename(
                title="Select original file",
                filetypes=[
                    ("All files", "*.*")
                ]
            )

        else:

            selected = filedialog.askopenfilename(
                title="Select hybrid encrypted file",
                filetypes=[
                    ("CipherX Hybrid Files", "*.cxh")
                ]
            )

        if selected:

            self.selected_file = Path(selected)

            self.file_label.configure(
                text=str(self.selected_file),
                text_color=ACCENT
            )

    # =====================================
    # FILE PROCESSING
    # =====================================

    def process_file(self):

        if not self.selected_file:

            messagebox.showwarning(
                "File Required",
                "Please select a file first."
            )

            return

        try:

            key_id = self.get_selected_key()

            operation = self.operation_menu.get()

            if operation == "Encrypt":

                output_path = filedialog.asksaveasfilename(
                    title="Save hybrid encrypted file",
                    initialfile=self.selected_file.name + ".cxh",
                    defaultextension=".cxh",
                    filetypes=[
                        ("CipherX Hybrid Files", "*.cxh")
                    ]
                )

            else:

                password = self.password_entry.get()

                if not password:
                    raise ValueError(
                        "Enter your private key password."
                    )

                output_path = filedialog.asksaveasfilename(
                    title="Save decrypted file",
                    initialfile=self.selected_file.name[:-4],
                    filetypes=[
                        ("All files", "*.*")
                    ]
                )

            if not output_path:
                return

            self.action_button.configure(state="disabled")
            self.status_label.configure(
                text="PROCESSING...",
                text_color="#F5AD62"
            )

            self.update_idletasks()

            started = time.perf_counter()

            if operation == "Encrypt":

                public_key = key_manager.load_public_key(
                    key_id
                )

                result = hybrid.encrypt_file(
                    self.selected_file,
                    output_path,
                    public_key
                )

                algorithm = "RSA + AES Hybrid"
                history_operation = "ENCRYPT"

            else:

                private_key = key_manager.load_private_key(
                    key_id,
                    password
                )

                result = hybrid.decrypt_file(
                    self.selected_file,
                    output_path,
                    private_key
                )

                algorithm = "RSA + AES Hybrid"
                history_operation = "DECRYPT"

            duration = (
                time.perf_counter() - started
            ) * 1000

            log_operation(
                file_name=self.selected_file.name,
                operation=history_operation,
                algorithm=algorithm,
                status="SUCCESS",
                duration_ms=round(duration, 2)
            )

            self.status_label.configure(
                text="OPERATION COMPLETED SUCCESSFULLY",
                text_color=ACCENT
            )

            messagebox.showinfo(
                "CipherX Success",
                f"{operation} completed successfully!\n\n"
                f"Output:\n{result}\n\n"
                f"Duration: {duration:.2f} ms"
            )

        except Exception as error:

            self.status_label.configure(
                text=f"Operation failed: {error}",
                text_color="#F5AD62"
            )

            messagebox.showerror(
                "Hybrid Encryption Error",
                str(error)
            )

        finally:

            self.action_button.configure(
                state="normal"
            )
            self.password_entry.delete(0, "end")
