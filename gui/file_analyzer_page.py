import time
from pathlib import Path
import customtkinter as ctk
from tkinter import filedialog, messagebox

from file_manager.file_analyzer import analyze_file
from security.integrity_checker import verify_sha256
from database.history import log_operation


BG = "#080E19"
PANEL = "#121F32"
ACCENT = "#27D6C1"
TEXT = "#EDF4FF"
MUTED = "#8DA2BB"


class FileAnalyzerPage(ctk.CTkFrame):
    """Inspect file metadata and verify file integrity with SHA-256."""

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.selected_file = None
        self.current_hash = None
        self.create_interface()

    def create_interface(self):
        body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=18, pady=14)

        ctk.CTkLabel(
            body, text="FILE ANALYZER & INTEGRITY CHECK",
            text_color=ACCENT, font=ctk.CTkFont(size=24, weight="bold")
        ).pack(anchor="w", padx=10, pady=(12, 5))

        ctk.CTkLabel(
            body,
            text="View file information and calculate its SHA-256 fingerprint.",
            text_color=MUTED
        ).pack(anchor="w", padx=10, pady=(0, 18))

        card = ctk.CTkFrame(body, fg_color=PANEL, corner_radius=14)
        card.pack(fill="x", padx=8, pady=8)

        self.file_label = ctk.CTkLabel(
            card, text="No file selected.", text_color=MUTED,
            wraplength=760, justify="left"
        )
        self.file_label.pack(anchor="w", padx=18, pady=(18, 8))

        ctk.CTkButton(
            card, text="BROWSE FILE", fg_color="#192A40",
            hover_color="#263A56", command=self.browse_file
        ).pack(fill="x", padx=18, pady=7)

        ctk.CTkButton(
            card, text="ANALYZE FILE", height=42,
            fg_color=ACCENT, hover_color="#1CA999", text_color=BG,
            command=self.analyze_selected_file
        ).pack(fill="x", padx=18, pady=(7, 18))

        report_card = ctk.CTkFrame(body, fg_color=PANEL, corner_radius=14)
        report_card.pack(fill="x", padx=8, pady=8)

        ctk.CTkLabel(
            report_card, text="FILE REPORT", text_color=ACCENT,
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w", padx=18, pady=(17, 8))

        self.report_box = ctk.CTkTextbox(
            report_card, height=220, fg_color="#0D1726",
            text_color=TEXT, wrap="word"
        )
        self.report_box.pack(fill="x", padx=18, pady=(5, 17))
        self.report_box.insert("1.0", "Select a file and click Analyze File.")
        self.report_box.configure(state="disabled")

        verify_card = ctk.CTkFrame(body, fg_color=PANEL, corner_radius=14)
        verify_card.pack(fill="x", padx=8, pady=8)

        ctk.CTkLabel(
            verify_card, text="VERIFY FILE INTEGRITY",
            text_color=ACCENT, font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w", padx=18, pady=(17, 8))

        ctk.CTkLabel(
            verify_card,
            text="Paste a trusted SHA-256 hash. It must come from a trusted source or an earlier trusted report.",
            text_color=MUTED, wraplength=740, justify="left"
        ).pack(anchor="w", padx=18, pady=5)

        self.expected_hash = ctk.CTkEntry(
            verify_card, height=42,
            placeholder_text="Expected SHA-256 hash (64 hexadecimal characters)"
        )
        self.expected_hash.pack(fill="x", padx=18, pady=7)

        ctk.CTkButton(
            verify_card, text="VERIFY SELECTED FILE",
            fg_color="#192A40", hover_color="#263A56",
            command=self.verify_selected_file
        ).pack(fill="x", padx=18, pady=(7, 18))

        self.status_label = ctk.CTkLabel(
            body, text="Ready.", text_color=MUTED
        )
        self.status_label.pack(anchor="w", padx=10, pady=10)

    def browse_file(self):
        selected = filedialog.askopenfilename(title="Select a file")
        if selected:
            self.selected_file = selected
            self.current_hash = None
            self.file_label.configure(text=selected, text_color=ACCENT)
            self.status_label.configure(text="File selected. Click Analyze File.")

    def analyze_selected_file(self):
        if not self.selected_file:
            messagebox.showwarning("File Required", "Select a file first.")
            return

        try:
            report = analyze_file(self.selected_file)
            self.current_hash = report["sha256"]

            details = (
                f"File name: {report['file_name']}\n"
                f"Full path: {report['full_path']}\n"
                f"Extension: {report['extension']}\n"
                f"Size: {report['size_readable']} ({report['size_bytes']} bytes)\n"
                f"Detected type: {report['file_type']}\n"
                f"Created: {report['created_at']}\n"
                f"Last modified: {report['modified_at']}\n\n"
                f"SHA-256 ({report['algorithm']}):\n{report['sha256']}\n\n"
                "Keep this hash somewhere trusted if you want to compare the file later."
            )

            self.report_box.configure(state="normal")
            self.report_box.delete("1.0", "end")
            self.report_box.insert("1.0", details)
            self.report_box.configure(state="disabled")

            self.expected_hash.delete(0, "end")
            self.expected_hash.insert(0, report["sha256"])
            self.status_label.configure(
                text="File analysis completed.", text_color=ACCENT
            )
        except Exception as error:
            messagebox.showerror("File Analysis Error", str(error))

    def verify_selected_file(self):
        if not self.selected_file:
            messagebox.showwarning("File Required", "Select a file first.")
            return

        expected = self.expected_hash.get().strip()
        if not expected:
            messagebox.showwarning(
                "Expected Hash Required",
                "Paste a trusted SHA-256 hash first."
            )
            return

        started = time.perf_counter()
        try:
            valid = verify_sha256(self.selected_file, expected)
            duration = round((time.perf_counter() - started) * 1000, 2)

            log_operation(
                file_name=Path(self.selected_file).name,
                operation="VERIFY",
                algorithm="SHA-256",
                status="SUCCESS" if valid else "FAILED",
                duration_ms=duration,
            )

            if valid:
                self.status_label.configure(
                    text="INTEGRITY VERIFIED — hashes match.",
                    text_color=ACCENT
                )
                messagebox.showinfo(
                    "Integrity Verified",
                    "The selected file matches the trusted SHA-256 hash."
                )
            else:
                self.status_label.configure(
                    text="INTEGRITY CHECK FAILED — hashes differ.",
                    text_color="#F06B75"
                )
                messagebox.showwarning(
                    "Integrity Check Failed",
                    "The selected file does not match the expected hash."
                )
        except Exception as error:
            messagebox.showerror("Verification Error", str(error))
