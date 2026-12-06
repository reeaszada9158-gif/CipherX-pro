
import customtkinter as ctk
from tkinter import messagebox

from database.history import (
    get_recent_operations,
    clear_history
)


BG = "#080E19"
PANEL = "#121F32"
ACCENT = "#27D6C1"
TEXT = "#EDF4FF"
MUTED = "#8DA2BB"


class ActivityHistoryPage(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(
            master,
            fg_color="transparent"
        )

        self.records = []

        self.create_interface()
        self.refresh_history()

    def create_interface(self):

        body = ctk.CTkFrame(
            self,
            fg_color="transparent"
        )

        body.pack(
            fill="both",
            expand=True,
            padx=18,
            pady=15
        )

        # Header
        ctk.CTkLabel(
            body,
            text="CIPHERX ACTIVITY HISTORY",
            text_color=ACCENT,
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(anchor="w", pady=(5, 5))

        ctk.CTkLabel(
            body,
            text="Monitor your previous encryption and decryption operations.",
            text_color=MUTED
        ).pack(anchor="w", pady=(0, 18))

        # Summary card
        summary = ctk.CTkFrame(
            body,
            fg_color=PANEL,
            corner_radius=13
        )

        summary.pack(fill="x", pady=8)

        self.total_label = ctk.CTkLabel(
            summary,
            text="TOTAL OPERATIONS: 0",
            text_color=ACCENT,
            font=ctk.CTkFont(size=17, weight="bold")
        )

        self.total_label.pack(
            anchor="w",
            padx=18,
            pady=18
        )

        # Action buttons
        actions = ctk.CTkFrame(
            body,
            fg_color="transparent"
        )

        actions.pack(fill="x", pady=12)

        ctk.CTkButton(
            actions,
            text="REFRESH HISTORY",
            fg_color=ACCENT,
            hover_color="#1CA999",
            text_color=BG,
            command=self.refresh_history
        ).pack(side="left", padx=5)

        ctk.CTkButton(
            actions,
            text="CLEAR HISTORY",
            fg_color="#783D46",
            hover_color="#A44755",
            command=self.clear_all_history
        ).pack(side="right", padx=5)

        # Records area
        self.records_frame = ctk.CTkScrollableFrame(
            body,
            fg_color="transparent",
            corner_radius=12
        )

        self.records_frame.pack(
            fill="both",
            expand=True,
            pady=10
        )

    # =====================================
    # REFRESH RECORDS
    # =====================================

    def refresh_history(self):

        for widget in self.records_frame.winfo_children():
            widget.destroy()

        try:

            self.records = get_recent_operations(100)

        except Exception as error:

            messagebox.showerror(
                "History Error",
                str(error)
            )

            return

        total = len(self.records)

        self.total_label.configure(
            text=f"TOTAL OPERATIONS: {total}"
        )

        if not self.records:

            ctk.CTkLabel(
                self.records_frame,
                text="No activity records found.",
                text_color=MUTED,
                font=ctk.CTkFont(size=16)
            ).pack(pady=50)

            return

        for record in self.records:

            self.create_record_card(record)

    # =====================================
    # RECORD CARD
    # =====================================

    def create_record_card(self, record):

        card = ctk.CTkFrame(
            self.records_frame,
            fg_color=PANEL,
            corner_radius=12
        )

        card.pack(
            fill="x",
            padx=5,
            pady=6
        )

        header = ctk.CTkFrame(
            card,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=16,
            pady=(13, 5)
        )

        operation = record["operation"]
        status = record["status"]

        ctk.CTkLabel(
            header,
            text=f"#{record['id']}  {operation}",
            text_color=ACCENT,
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(side="left")

        status_color = (
            ACCENT if status == "SUCCESS"
            else "#F5AD62"
        )

        ctk.CTkLabel(
            header,
            text=status,
            text_color=status_color,
            font=ctk.CTkFont(size=11, weight="bold")
        ).pack(side="right")

        details = (
            f"File: {record['file_name']}\n"
            f"Algorithm: {record['algorithm']}\n"
            f"Date: {record['created_at']}\n"
            f"Duration: {record['duration_ms'] if record['duration_ms'] is not None else 'N/A'} ms"
        )

        ctk.CTkLabel(
            card,
            text=details,
            text_color=MUTED,
            justify="left",
            font=ctk.CTkFont(size=11)
        ).pack(
            anchor="w",
            padx=16,
            pady=(4, 14)
        )

    # =====================================
    # CLEAR HISTORY
    # =====================================

    def clear_all_history(self):

        if not self.records:
            messagebox.showinfo(
                "History",
                "There are no records to clear."
            )
            return

        confirm = messagebox.askyesno(
            "Confirm",
            "Do you really want to clear all activity history?"
        )

        if not confirm:
            return

        try:

            clear_history()
            self.refresh_history()

            messagebox.showinfo(
                "Success",
                "Activity history cleared successfully."
            )

        except Exception as error:

            messagebox.showerror(
                "Error",
                str(error)
            )
