
import customtkinter as ctk

from tkinter import filedialog, messagebox
from pathlib import Path

from encryption import aes_gcm, classical_file


ALGORITHMS = [
    "AES-GCM",
    "Monoalphabetic",
    "Rail Fence",
    "Caesar",
    "Vigenere"
]


class CryptoPage(ctk.CTkFrame):

    def __init__(self, master, mode):
        super().__init__(master, fg_color="transparent")

        if mode not in ("encrypt", "decrypt"):
            raise ValueError("Mode must be encrypt or decrypt.")

        self.mode = mode
        self.selected_file = None

        self.pack_propagate(False)

        self.create_interface()

    # =====================================
    # MAIN INTERFACE
    # =====================================

    def create_interface(self):

        panel = ctk.CTkScrollableFrame(
            self,
            fg_color="transparent",
            corner_radius=0
        )

        panel.pack(fill="both", expand=True, padx=5, pady=5)

        if self.mode == "encrypt":
            heading = "FILE ENCRYPTION CENTER"
            subtitle = "Select a file and choose your encryption technique."
        else:
            heading = "FILE DECRYPTION CENTER"
            subtitle = "Select a CipherX encrypted file to restore it."

        ctk.CTkLabel(
            panel,
            text=heading,
            font=ctk.CTkFont(size=23, weight="bold"),
            text_color="#27D6C1"
        ).pack(anchor="w", padx=15, pady=(15, 5))

        ctk.CTkLabel(
            panel,
            text=subtitle,
            text_color="#8DA2BB",
            font=ctk.CTkFont(size=12)
        ).pack(anchor="w", padx=15, pady=(0, 20))

        # File selection card
        file_card = ctk.CTkFrame(
            panel,
            fg_color="#121F32",
            corner_radius=14
        )

        file_card.pack(fill="x", padx=12, pady=8)

        ctk.CTkLabel(
            file_card,
            text="SELECT FILE",
            text_color="#EDF4FF",
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(anchor="w", padx=18, pady=(17, 8))

        self.file_label = ctk.CTkLabel(
            file_card,
            text="No file selected",
            text_color="#8DA2BB",
            wraplength=650,
            justify="left"
        )

        self.file_label.pack(
            anchor="w",
            padx=18,
            pady=8
        )

        ctk.CTkButton(
            file_card,
            text="BROWSE FILE",
            height=38,
            fg_color="#27D6C1",
            hover_color="#1CA999",
            text_color="#080E19",
            command=self.browse_file
        ).pack(anchor="w", padx=18, pady=(5, 18))

        # Algorithm selection - encryption only
        if self.mode == "encrypt":

            algorithm_card = ctk.CTkFrame(
                panel,
                fg_color="#121F32",
                corner_radius=14
            )

            algorithm_card.pack(fill="x", padx=12, pady=8)

            ctk.CTkLabel(
                algorithm_card,
                text="ENCRYPTION TECHNIQUE",
                text_color="#EDF4FF",
                font=ctk.CTkFont(size=13, weight="bold")
            ).pack(anchor="w", padx=18, pady=(17, 8))

            self.algorithm_menu = ctk.CTkOptionMenu(
                algorithm_card,
                values=ALGORITHMS,
                height=40,
                fg_color="#192A40",
                button_color="#27D6C1",
                button_hover_color="#1CA999",
                text_color="#EDF4FF",
                command=self.on_algorithm_change
            )

            self.algorithm_menu.pack(
                fill="x",
                padx=18,
                pady=(0, 12)
            )

            ctk.CTkLabel(
                algorithm_card,
                text=(
                    "AES-GCM is recommended for real file protection. "
                    "Classical methods are educational demonstrations."
                ),
                text_color="#8DA2BB",
                font=ctk.CTkFont(size=10),
                wraplength=650,
                justify="left"
            ).pack(anchor="w", padx=18, pady=(0, 16))

        else:

            detection_card = ctk.CTkFrame(
                panel,
                fg_color="#142B3D",
                corner_radius=14
            )

            detection_card.pack(fill="x", padx=12, pady=8)

            ctk.CTkLabel(
                detection_card,
                text="AUTOMATIC ALGORITHM DETECTION",
                text_color="#27D6C1",
                font=ctk.CTkFont(size=13, weight="bold")
            ).pack(anchor="w", padx=18, pady=(16, 7))

            ctk.CTkLabel(
                detection_card,
                text=(
                    "CipherX identifies AES-GCM (.cxf) and classical "
                    "(.cxc) file formats automatically."
                ),
                text_color="#AAC3D9",
                wraplength=650,
                justify="left",
                font=ctk.CTkFont(size=11)
            ).pack(anchor="w", padx=18, pady=(0, 16))

        # Password or cipher key card
        key_card = ctk.CTkFrame(
            panel,
            fg_color="#121F32",
            corner_radius=14
        )

        key_card.pack(fill="x", padx=12, pady=8)

        self.key_title = ctk.CTkLabel(
            key_card,
            text="SECRET KEY / PASSWORD",
            text_color="#EDF4FF",
            font=ctk.CTkFont(size=13, weight="bold")
        )

        self.key_title.pack(anchor="w", padx=18, pady=(17, 8))

        self.key_entry = ctk.CTkEntry(
            key_card,
            height=42,
            placeholder_text="Enter your password or cipher key",
            show="*"
        )

        self.key_entry.pack(
            fill="x",
            padx=18,
            pady=(0, 8)
        )

        self.key_hint = ctk.CTkLabel(
            key_card,
            text="Use the same password during decryption.",
            text_color="#8DA2BB",
            font=ctk.CTkFont(size=10)
        )

        self.key_hint.pack(
            anchor="w",
            padx=18,
            pady=(0, 16)
        )

        # Operation button
        button_text = (
            "ENCRYPT FILE"
            if self.mode == "encrypt"
            else "DECRYPT FILE"
        )

        ctk.CTkButton(
            panel,
            text=button_text,
            height=48,
            corner_radius=10,
            fg_color="#27D6C1",
            hover_color="#1CA999",
            text_color="#080E19",
            font=ctk.CTkFont(size=14, weight="bold"),
            command=self.process_file
        ).pack(fill="x", padx=12, pady=(18, 10))

        self.status_label = ctk.CTkLabel(
            panel,
            text="Ready for file processing.",
            text_color="#8DA2BB",
            font=ctk.CTkFont(size=11),
            wraplength=700
        )

        self.status_label.pack(
            anchor="w",
            padx=17,
            pady=12
        )

        if self.mode == "encrypt":
            self.on_algorithm_change("AES-GCM")

    # =====================================
    # FILE SELECTION
    # =====================================

    def browse_file(self):

        if self.mode == "encrypt":

            selected = filedialog.askopenfilename(
                title="Select a file to encrypt",
                filetypes=[
                    ("All files", "*.*")
                ]
            )

        else:

            selected = filedialog.askopenfilename(
                title="Select a CipherX encrypted file",
                filetypes=[
                    ("CipherX files", "*.cxf *.cxc"),
                    ("All files", "*.*")
                ]
            )

        if not selected:
            return

        self.selected_file = Path(selected)

        self.file_label.configure(
            text=str(self.selected_file),
            text_color="#27D6C1"
        )

        if self.mode == "decrypt":

            if self.selected_file.suffix.lower() == ".cxf":
                self.key_title.configure(text="AES DECRYPTION PASSWORD")
                self.key_entry.configure(show="*")
                self.key_hint.configure(
                    text="Enter the password used during AES-GCM encryption."
                )

            elif self.selected_file.suffix.lower() == ".cxc":
                self.key_title.configure(text="CLASSICAL CIPHER KEY")
                self.key_entry.configure(show="")
                self.key_hint.configure(
                    text="Enter the original substitution key, rail count, shift, or keyword."
                )

            else:
                self.status_label.configure(
                    text="Please select a .cxf or .cxc file.",
                    text_color="#F5AD62"
                )
                return

        self.status_label.configure(
            text="File selected successfully. Ready for processing.",
            text_color="#27D6C1"
        )

    # =====================================
    # ALGORITHM CHANGE
    # =====================================

    def on_algorithm_change(self, algorithm):

        if algorithm == "AES-GCM":

            self.key_title.configure(
                text="AES ENCRYPTION PASSWORD"
            )

            self.key_entry.configure(show="*")

            self.key_hint.configure(
                text="Use a strong password. Remember it for decryption."
            )

        elif algorithm == "Monoalphabetic":

            self.key_title.configure(
                text="26-LETTER SUBSTITUTION KEY"
            )

            self.key_entry.configure(show="")

            self.key_hint.configure(
                text="Enter all 26 English letters exactly once."
            )

        elif algorithm == "Rail Fence":

            self.key_title.configure(
                text="NUMBER OF RAILS"
            )

            self.key_entry.configure(show="")

            self.key_hint.configure(
                text="Enter a positive whole number, for example 3."
            )

        elif algorithm == "Caesar":

            self.key_title.configure(
                text="CAESAR SHIFT VALUE"
            )

            self.key_entry.configure(show="")

            self.key_hint.configure(
                text="Enter an integer shift value, for example 5."
            )

        elif algorithm == "Vigenere":

            self.key_title.configure(
                text="VIGENERE KEYWORD"
            )

            self.key_entry.configure(show="")

            self.key_hint.configure(
                text="Enter an English alphabetic keyword."
            )

    # =====================================
    # OUTPUT FILE SELECTION
    # =====================================

    def choose_output_path(self, extension=None):

        source = self.selected_file

        if self.mode == "encrypt":

            algorithm = self.algorithm_menu.get()

            extension = (
                ".cxf"
                if algorithm == "AES-GCM"
                else ".cxc"
            )

            initial_name = source.name + extension

        else:

            if source.suffix.lower() == ".cxf":
                initial_name = source.name[:-4]

            else:
                initial_name = source.stem

        return filedialog.asksaveasfilename(
            title="Save CipherX output file",
            initialfile=initial_name,
            defaultextension=extension or "",
            filetypes=[
                ("All files", "*.*")
            ]
        )

    # =====================================
    # ENCRYPTION AND DECRYPTION
    # =====================================

    def process_file(self):

        if not self.selected_file:
            messagebox.showwarning(
                "File Required",
                "Please select a file first."
            )
            return

        key = self.key_entry.get()

        if not key.strip():
            messagebox.showwarning(
                "Key Required",
                "Please enter the required password or key."
            )
            return

        output_path = self.choose_output_path()

        if not output_path:
            return

        try:

            if self.mode == "encrypt":

                algorithm = self.algorithm_menu.get()

                if algorithm == "AES-GCM":

                    result = aes_gcm.encrypt_file(
                        self.selected_file,
                        output_path,
                        key
                    )

                else:

                    classical_names = {
                        "Monoalphabetic": "monoalphabetic",
                        "Rail Fence": "rail fence",
                        "Caesar": "caesar",
                        "Vigenere": "vigenere"
                    }

                    cipher_key = key

                    if algorithm in ("Rail Fence", "Caesar"):
                        try:
                            cipher_key = int(key)
                        except ValueError as error:
                            raise ValueError(
                                "Rail count and Caesar shift must be integers."
                            ) from error

                    result = classical_file.encrypt_file(
                        self.selected_file,
                        output_path,
                        classical_names[algorithm],
                        cipher_key
                    )

                operation = "Encryption"

            else:

                extension = self.selected_file.suffix.lower()

                if extension == ".cxf":

                    result = aes_gcm.decrypt_file(
                        self.selected_file,
                        output_path,
                        key
                    )

                elif extension == ".cxc":

                    result = classical_file.decrypt_file(
                        self.selected_file,
                        output_path,
                        key
                    )

                else:
                    raise ValueError(
                        "Unsupported file. Select a .cxf or .cxc file."
                    )

                operation = "Decryption"

            self.status_label.configure(
                text=f"{operation} completed successfully: {result}",
                text_color="#27D6C1"
            )

            messagebox.showinfo(
                "CipherX Success",
                f"{operation} completed successfully!\n\n"
                f"Output file:\n{result}"
            )

        except (
            ValueError,
            TypeError,
            OSError
        ) as error:

            self.status_label.configure(
                text=f"Operation failed: {error}",
                text_color="#F5AD62"
            )

            messagebox.showerror(
                "CipherX Error",
                str(error)
            )
