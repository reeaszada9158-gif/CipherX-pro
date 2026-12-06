
import customtkinter as ctk

from tkinter import filedialog, messagebox
from pathlib import Path

from file_manager.batch_processor import (
    batch_encrypt,
    batch_decrypt
)

from file_manager.folder_processor import (
    folder_encrypt,
    folder_decrypt
)

from database.history import log_operation


BG = "#080E19"
PANEL = "#121F32"
ACCENT = "#27D6C1"
TEXT = "#EDF4FF"
MUTED = "#8DA2BB"


ALGORITHMS = [
    "AES-GCM",
    "Monoalphabetic",
    "Rail Fence",
    "Caesar",
    "Vigenere"
]


class BatchPage(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(
            master,
            fg_color="transparent"
        )

        self.selected_files = []
        self.selected_folder = None
        self.output_folder = None

        self.create_interface()

    # =====================================
    # MAIN INTERFACE
    # =====================================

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
            text="BATCH & FOLDER PROCESSING",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=ACCENT
        ).pack(anchor="w", padx=12, pady=(12, 5))

        ctk.CTkLabel(
            body,
            text="Process multiple files or an entire folder at once.",
            text_color=MUTED
        ).pack(anchor="w", padx=12, pady=(0, 20))

        # Operation selection
        self.add_heading(body, "SELECT OPERATION")

        self.operation_menu = ctk.CTkOptionMenu(
            body,
            values=["Encrypt", "Decrypt"],
            height=40,
            command=self.on_operation_change
        )

        self.operation_menu.pack(fill="x", padx=12, pady=(0, 15))

        # Source type
        self.add_heading(body, "SELECT SOURCE TYPE")

        self.source_menu = ctk.CTkOptionMenu(
            body,
            values=["Multiple Files", "Folder"],
            height=40,
            command=self.on_source_change
        )

        self.source_menu.pack(fill="x", padx=12, pady=(0, 10))

        # Input selection
        self.input_label = ctk.CTkLabel(
            body,
            text="No files or folder selected.",
            text_color=MUTED,
            wraplength=700,
            justify="left"
        )

        self.input_label.pack(
            anchor="w",
            padx=15,
            pady=8
        )

        self.browse_button = ctk.CTkButton(
            body,
            text="BROWSE FILES",
            height=40,
            fg_color=ACCENT,
            hover_color="#1CA999",
            text_color=BG,
            command=self.browse_source
        )

        self.browse_button.pack(
            fill="x",
            padx=12,
            pady=(0, 18)
        )

        # Algorithm selection
        self.add_heading(body, "ENCRYPTION TECHNIQUE")

        self.algorithm_menu = ctk.CTkOptionMenu(
            body,
            values=ALGORITHMS,
            height=40,
            command=self.on_algorithm_change
        )

        self.algorithm_menu.pack(
            fill="x",
            padx=12,
            pady=(0, 10)
        )

        self.algorithm_hint = ctk.CTkLabel(
            body,
            text="AES-GCM is recommended for actual file protection.",
            text_color=MUTED,
            wraplength=700,
            justify="left"
        )

        self.algorithm_hint.pack(
            anchor="w",
            padx=15,
            pady=(0, 15)
        )

        # Key input
        self.add_heading(body, "SECRET KEY / PASSWORD")

        self.key_entry = ctk.CTkEntry(
            body,
            height=42,
            placeholder_text="Enter password or classical cipher key",
            show="*"
        )

        self.key_entry.pack(
            fill="x",
            padx=12,
            pady=(0, 15)
        )

        self.algorithm_menu.set("AES-GCM")

        # Output folder
        self.add_heading(body, "OUTPUT DIRECTORY")

        self.output_label = ctk.CTkLabel(
            body,
            text="No output folder selected.",
            text_color=MUTED,
            wraplength=700
        )

        self.output_label.pack(
            anchor="w",
            padx=15,
            pady=8
        )

        ctk.CTkButton(
            body,
            text="CHOOSE OUTPUT FOLDER",
            height=40,
            fg_color="#192A40",
            hover_color="#263A56",
            command=self.choose_output
        ).pack(
            fill="x",
            padx=12,
            pady=(0, 18)
        )

        # Start button
        self.run_button = ctk.CTkButton(
            body,
            text="START BATCH PROCESSING",
            height=48,
            fg_color=ACCENT,
            hover_color="#1CA999",
            text_color=BG,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.run_processing
        )

        self.run_button.pack(
            fill="x",
            padx=12,
            pady=(5, 15)
        )

        # Status
        self.status_label = ctk.CTkLabel(
            body,
            text="SYSTEM READY",
            text_color=ACCENT
        )

        self.status_label.pack(pady=8)

        # Results panel
        self.add_heading(body, "PROCESSING RESULTS")

        self.results_box = ctk.CTkTextbox(
            body,
            height=220,
            fg_color=PANEL,
            text_color=TEXT,
            corner_radius=12
        )

        self.results_box.pack(
            fill="both",
            expand=True,
            padx=12,
            pady=(5, 20)
        )

        self.results_box.insert(
            "1.0",
            "No processing operations yet."
        )

        self.results_box.configure(state="disabled")

    # =====================================
    # REUSABLE HEADING
    # =====================================

    def add_heading(self, parent, text):

        ctk.CTkLabel(
            parent,
            text=text,
            text_color=TEXT,
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(
            anchor="w",
            padx=15,
            pady=(8, 7)
        )

    # =====================================
    # OPERATION CHANGE
    # =====================================

    def on_operation_change(self, operation):

        self.selected_files = []
        self.selected_folder = None

        self.input_label.configure(
            text="No files or folder selected."
        )

        if operation == "Decrypt":

            self.algorithm_menu.configure(
                state="disabled"
            )

            self.algorithm_hint.configure(
                text=(
                    "The encryption algorithm is detected from "
                    "the CipherX file format."
                )
            )

            self.key_entry.configure(
                show="*"
            )

        else:

            self.algorithm_menu.configure(
                state="normal"
            )

            self.algorithm_hint.configure(
                text=(
                    "AES-GCM is recommended for actual file protection. "
                    "Classical ciphers are educational demonstrations."
                )
            )

            self.on_algorithm_change(
                self.algorithm_menu.get()
            )

    # =====================================
    # SOURCE CHANGE
    # =====================================

    def on_source_change(self, source_type):

        self.selected_files = []
        self.selected_folder = None

        self.input_label.configure(
            text="No files or folder selected."
        )

        if source_type == "Folder":
            self.browse_button.configure(
                text="BROWSE FOLDER"
            )

        else:
            self.browse_button.configure(
                text="BROWSE MULTIPLE FILES"
            )

    # =====================================
    # ALGORITHM CHANGE
    # =====================================

    def on_algorithm_change(self, algorithm):

        if algorithm == "AES-GCM":

            self.key_entry.configure(show="*")
            self.key_entry.configure(
                placeholder_text="Enter a strong password"
            )

        elif algorithm == "Monoalphabetic":

            self.key_entry.configure(
                show="",
                placeholder_text="Enter 26-letter substitution key"
            )

        elif algorithm == "Rail Fence":

            self.key_entry.configure(
                show="",
                placeholder_text="Enter number of rails, e.g. 3"
            )

        elif algorithm == "Caesar":

            self.key_entry.configure(
                show="",
                placeholder_text="Enter shift value, e.g. 5"
            )

        elif algorithm == "Vigenere":

            self.key_entry.configure(
                show="",
                placeholder_text="Enter keyword, e.g. LEMON"
            )

    # =====================================
    # BROWSE SOURCE
    # =====================================

    def browse_source(self):

        source_type = self.source_menu.get()
        operation = self.operation_menu.get()

        if source_type == "Folder":

            selected = filedialog.askdirectory(
                title="Select CipherX source folder"
            )

            if selected:
                self.selected_folder = Path(selected)
                self.selected_files = []

                self.input_label.configure(
                    text=f"Selected folder: {selected}",
                    text_color=ACCENT
                )

        else:

            if operation == "Decrypt":

                file_types = [
                    ("CipherX encrypted files", "*.cxf *.cxc"),
                    ("All files", "*.*")
                ]

            else:

                file_types = [
                    ("All files", "*.*")
                ]

            selected = filedialog.askopenfilenames(
                title="Select multiple files",
                filetypes=file_types
            )

            if selected:

                self.selected_files = [
                    Path(file) for file in selected
                ]

                self.selected_folder = None

                names = "\n".join(
                    file.name
                    for file in self.selected_files
                )

                self.input_label.configure(
                    text=(
                        f"{len(self.selected_files)} files selected:\n"
                        f"{names}"
                    ),
                    text_color=ACCENT
                )

    # =====================================
    # OUTPUT DIRECTORY
    # =====================================

    def choose_output(self):

        selected = filedialog.askdirectory(
            title="Select output directory"
        )

        if selected:

            self.output_folder = Path(selected)

            self.output_label.configure(
                text=str(self.output_folder),
                text_color=ACCENT
            )

    # =====================================
    # HISTORY STORAGE
    # =====================================

    def save_history(self, results, operation, algorithm):

        errors = []

        for result in results:

            try:
                filename = Path(
                    result.get("source", "Unknown")
                ).name

                log_operation(
                    file_name=filename,
                    operation=operation,
                    algorithm=result.get("algorithm", algorithm),
                    status=result.get("status", "FAILED"),
                    duration_ms=result.get("duration_ms")
                )

            except Exception as error:
                errors.append(str(error))

        return errors

    # =====================================
    # RUN PROCESSING
    # =====================================

    def run_processing(self):

        operation = self.operation_menu.get()
        source_type = self.source_menu.get()
        algorithm = self.algorithm_menu.get()
        key = self.key_entry.get()

        if not self.selected_files and not self.selected_folder:

            messagebox.showwarning(
                "Source Required",
                "Please select files or a folder first."
            )
            return

        if not self.output_folder:

            messagebox.showwarning(
                "Output Required",
                "Please select an output folder."
            )
            return

        if not key.strip():

            messagebox.showwarning(
                "Key Required",
                "Please enter the required password or cipher key."
            )
            return

        if (
            operation == "Decrypt"
            and not self.selected_folder
            and any(
                file.suffix.lower() not in (".cxf", ".cxc")
                for file in self.selected_files
            )
        ):

            messagebox.showwarning(
                "Invalid Files",
                "Only CipherX .cxf and .cxc files can be decrypted."
            )
            return

        self.run_button.configure(state="disabled")
        self.status_label.configure(
            text="PROCESSING...",
            text_color="#F5AD62"
        )

        self.update_idletasks()

        try:

            if operation == "Encrypt":

                if source_type == "Folder":

                    results = folder_encrypt(
                        self.selected_folder,
                        self.output_folder,
                        algorithm,
                        key
                    )

                else:

                    results = batch_encrypt(
                        self.selected_files,
                        self.output_folder,
                        algorithm,
                        key
                    )

                history_operation = "ENCRYPT"

            else:

                if source_type == "Folder":

                    results = folder_decrypt(
                        self.selected_folder,
                        self.output_folder,
                        key
                    )

                else:

                    results = batch_decrypt(
                        self.selected_files,
                        self.output_folder,
                        key
                    )

                history_operation = "DECRYPT"

            history_errors = self.save_history(
                results,
                history_operation,
                algorithm
            )

            successful = sum(
                1 for item in results
                if item["status"] == "SUCCESS"
            )

            failed = sum(
                1 for item in results
                if item["status"] == "FAILED"
            )

            skipped = sum(
                1 for item in results
                if item["status"] == "SKIPPED"
            )

            report = [
                "CIPHERX PROCESSING REPORT",
                "=" * 35,
                f"Operation: {operation}",
                f"Source: {source_type}",
                f"Total items: {len(results)}",
                f"Successful: {successful}",
                f"Failed: {failed}",
                f"Skipped: {skipped}",
                "",
                "FILE DETAILS",
                "-" * 35
            ]

            for item in results:

                report.extend([
                    "",
                    f"File: {item['source']}",
                    f"Status: {item['status']}",
                    f"Algorithm: {item.get('algorithm', algorithm)}",
                    f"Output: {item.get('output') or 'Not generated'}",
                    f"Message: {item.get('message', '')}"
                ])

            if history_errors:
                report.extend([
                    "",
                    f"History warnings: {len(history_errors)}"
                ])

            self.results_box.configure(state="normal")
            self.results_box.delete("1.0", "end")
            self.results_box.insert("1.0", "\n".join(report))
            self.results_box.configure(state="disabled")

            self.status_label.configure(
                text=(
                    f"COMPLETED | Success: {successful} | "
                    f"Failed: {failed} | Skipped: {skipped}"
                ),
                text_color=ACCENT if failed == 0 else "#F5AD62"
            )

            messagebox.showinfo(
                "CipherX Batch Processing",
                f"Operation: {operation}\n\n"
                f"Successful: {successful}\n"
                f"Failed: {failed}\n"
                f"Skipped: {skipped}\n\n"
                f"Output folder:\n{self.output_folder}"
            )

        except Exception as error:

            self.status_label.configure(
                text=f"Processing failed: {error}",
                text_color="#F5AD62"
            )

            messagebox.showerror(
                "CipherX Error",
                str(error)
            )

        finally:

            self.run_button.configure(state="normal")
