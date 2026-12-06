
import csv
import customtkinter as ctk

from tkinter import filedialog, messagebox
from database.db import get_connection


# ==========================================
# CIPHERX PERFORMANCE ANALYTICS
# ==========================================

BG = "#080E19"
PANEL = "#121F32"
ACCENT = "#27D6C1"
BLUE = "#5594FF"
ORANGE = "#F5AD62"
TEXT = "#EDF4FF"
MUTED = "#8DA2BB"


class PerformancePage(ctk.CTkFrame):

    def __init__(self, master):

        super().__init__(
            master,
            fg_color="transparent"
        )

        self.summary = {}
        self.algorithm_data = []

        self.create_interface()
        self.refresh_data()

    # ======================================
    # MAIN INTERFACE
    # ======================================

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
            text="CIPHERX PERFORMANCE ANALYTICS",
            text_color=ACCENT,
            font=ctk.CTkFont(size=24, weight="bold")
        ).pack(
            anchor="w",
            padx=12,
            pady=(15, 5)
        )

        ctk.CTkLabel(
            body,
            text="Monitor encryption and decryption performance.",
            text_color=MUTED
        ).pack(
            anchor="w",
            padx=12,
            pady=(0, 20)
        )

        # Statistics cards
        self.cards_frame = ctk.CTkFrame(
            body,
            fg_color="transparent"
        )

        self.cards_frame.pack(
            fill="x",
            padx=5,
            pady=5
        )

        for i in range(4):
            self.cards_frame.grid_columnconfigure(
                i,
                weight=1
            )

        # Action buttons
        actions = ctk.CTkFrame(
            body,
            fg_color="transparent"
        )

        actions.pack(
            fill="x",
            padx=7,
            pady=18
        )

        ctk.CTkButton(
            actions,
            text="REFRESH ANALYTICS",
            fg_color=ACCENT,
            hover_color="#1CA999",
            text_color=BG,
            command=self.refresh_data
        ).pack(
            side="left",
            padx=5
        )

        ctk.CTkButton(
            actions,
            text="EXPORT CSV REPORT",
            fg_color="#192A40",
            hover_color="#263A56",
            command=self.export_csv
        ).pack(
            side="left",
            padx=5
        )

        # Algorithm comparison
        comparison = ctk.CTkFrame(
            body,
            fg_color=PANEL,
            corner_radius=15
        )

        comparison.pack(
            fill="x",
            padx=7,
            pady=10
        )

        ctk.CTkLabel(
            comparison,
            text="ALGORITHM PERFORMANCE COMPARISON",
            text_color=ACCENT,
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(
            anchor="w",
            padx=18,
            pady=(18, 5)
        )

        ctk.CTkLabel(
            comparison,
            text="Average processing time based on recorded operations.",
            text_color=MUTED,
            font=ctk.CTkFont(size=11)
        ).pack(
            anchor="w",
            padx=18,
            pady=(0, 12)
        )

        self.comparison_frame = ctk.CTkFrame(
            comparison,
            fg_color="transparent"
        )

        self.comparison_frame.pack(
            fill="x",
            padx=15,
            pady=10
        )

        # Operation summary
        history = ctk.CTkFrame(
            body,
            fg_color=PANEL,
            corner_radius=15
        )

        history.pack(
            fill="x",
            padx=7,
            pady=10
        )

        ctk.CTkLabel(
            history,
            text="OPERATION SUMMARY",
            text_color=ACCENT,
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(
            anchor="w",
            padx=18,
            pady=(18, 10)
        )

        self.operation_label = ctk.CTkLabel(
            history,
            text="No operations recorded yet.",
            text_color=MUTED,
            justify="left",
            font=ctk.CTkFont(size=12)
        )

        self.operation_label.pack(
            anchor="w",
            padx=18,
            pady=(5, 20)
        )

        self.status_label = ctk.CTkLabel(
            body,
            text="Analytics ready.",
            text_color=MUTED
        )

        self.status_label.pack(
            anchor="w",
            padx=12,
            pady=15
        )

    # ======================================
    # DATABASE ANALYTICS
    # ======================================

    def read_analytics(self):

        with get_connection() as connection:

            summary = connection.execute("""
                SELECT

                    COUNT(*) AS total,

                    SUM(
                        CASE WHEN UPPER(status) = 'SUCCESS'
                        THEN 1 ELSE 0 END
                    ) AS successful,

                    SUM(
                        CASE WHEN UPPER(status) = 'FAILED'
                        THEN 1 ELSE 0 END
                    ) AS failed,

                    AVG(duration_ms) AS average_time

                FROM activity_history
            """).fetchone()

            algorithms = connection.execute("""
                SELECT

                    algorithm,

                    COUNT(*) AS total,

                    AVG(duration_ms) AS average_time,

                    MIN(duration_ms) AS fastest,

                    MAX(duration_ms) AS slowest

                FROM activity_history

                GROUP BY algorithm

                ORDER BY average_time ASC
            """).fetchall()

            operations = connection.execute("""
                SELECT
                    operation,
                    COUNT(*) AS total
                FROM activity_history
                GROUP BY operation
            """).fetchall()

        return dict(summary), [
            dict(row) for row in algorithms
        ], [dict(row) for row in operations]

    # ======================================
    # STATISTICS CARD
    # ======================================

    def create_card(
        self,
        column,
        title,
        value,
        description,
        color=ACCENT
    ):

        card = ctk.CTkFrame(
            self.cards_frame,
            fg_color=PANEL,
            corner_radius=13
        )

        card.grid(
            row=0,
            column=column,
            padx=6,
            pady=6,
            sticky="nsew"
        )

        ctk.CTkLabel(
            card,
            text=title.upper(),
            text_color=MUTED,
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(
            anchor="w",
            padx=13,
            pady=(15, 5)
        )

        ctk.CTkLabel(
            card,
            text=str(value),
            text_color=color,
            font=ctk.CTkFont(size=23, weight="bold")
        ).pack(
            anchor="w",
            padx=13
        )

        ctk.CTkLabel(
            card,
            text=description,
            text_color=MUTED,
            font=ctk.CTkFont(size=9)
        ).pack(
            anchor="w",
            padx=13,
            pady=(4, 14)
        )

    # ======================================
    # REFRESH ANALYTICS
    # ======================================

    def refresh_data(self):

        try:

            summary, algorithms, operations = (
                self.read_analytics()
            )

            self.summary = summary
            self.algorithm_data = algorithms

            total = summary["total"] or 0
            successful = summary["successful"] or 0
            failed = summary["failed"] or 0

            average = summary["average_time"]

            average_text = (
                f"{average:.2f} ms"
                if average is not None
                else "N/A"
            )

            # Clear old cards
            for widget in self.cards_frame.winfo_children():
                widget.destroy()

            # Display updated cards
            self.create_card(
                0, "Total Operations",
                total, "All recorded activities"
            )

            self.create_card(
                1, "Successful",
                successful, "Completed operations"
            )

            self.create_card(
                2, "Failed",
                failed, "Unsuccessful operations",
                ORANGE
            )

            self.create_card(
                3, "Average Time",
                average_text, "Recorded processing time",
                BLUE
            )

            self.show_algorithm_comparison()

            operation_text = "\n".join(
                f"{row['operation']}: {row['total']} operations"
                for row in operations
            )

            self.operation_label.configure(
                text=operation_text or "No operations recorded yet."
            )

            self.status_label.configure(
                text="Analytics successfully updated from SQLite.",
                text_color=ACCENT
            )

        except Exception as error:

            messagebox.showerror(
                "Analytics Error",
                str(error)
            )

    # ======================================
    # ALGORITHM COMPARISON
    # ======================================

    def show_algorithm_comparison(self):

        for widget in self.comparison_frame.winfo_children():
            widget.destroy()

        timed = [
            row for row in self.algorithm_data
            if row["average_time"] is not None
        ]

        maximum = max(
            (float(row["average_time"]) for row in timed),
            default=0
        )

        if not self.algorithm_data:

            ctk.CTkLabel(
                self.comparison_frame,
                text="No algorithm performance data available yet.",
                text_color=MUTED
            ).pack(
                anchor="w",
                pady=15
            )

            return

        for row in self.algorithm_data:

            average = row["average_time"]

            average_text = (
                f"{average:.2f} ms"
                if average is not None
                else "No timing data"
            )

            ctk.CTkLabel(
                self.comparison_frame,
                text=(
                    f"{row['algorithm']}  |  "
                    f"{row['total']} operations  |  "
                    f"Average: {average_text}"
                ),
                text_color=TEXT,
                font=ctk.CTkFont(
                    size=11,
                    weight="bold"
                )
            ).pack(
                anchor="w",
                pady=(10, 4)
            )

            bar = ctk.CTkProgressBar(
                self.comparison_frame,
                height=10,
                progress_color=ACCENT
            )

            bar.pack(
                fill="x",
                pady=(0, 5)
            )

            ratio = (
                float(average) / maximum
                if average is not None and maximum > 0
                else 0
            )

            bar.set(max(0, min(ratio, 1)))

    # ======================================
    # CSV REPORT EXPORT
    # ======================================

    def export_csv(self):

        try:
            summary, algorithms, operations = self.read_analytics()

        except Exception as error:

            messagebox.showerror(
                "Export Error",
                str(error)
            )

            return

        destination = filedialog.asksaveasfilename(
            title="Export Performance Report",
            initialfile="cipherx_performance.csv",
            defaultextension=".csv",
            filetypes=[
                ("CSV Files", "*.csv")
            ]
        )

        if not destination:
            return

        try:

            with open(
                destination,
                "w",
                newline="",
                encoding="utf-8-sig"
            ) as file:

                writer = csv.writer(file)

                writer.writerow([
                    "CIPHERX PERFORMANCE REPORT"
                ])

                writer.writerow([
                    "Total Operations",
                    summary["total"]
                ])

                writer.writerow([
                    "Successful Operations",
                    summary["successful"]
                ])

                writer.writerow([
                    "Failed Operations",
                    summary["failed"]
                ])

                writer.writerow([
                    "Average Processing Time (ms)",
                    summary["average_time"]
                ])

                writer.writerow([])

                writer.writerow([
                    "Algorithm",
                    "Total Operations",
                    "Average Time",
                    "Fastest",
                    "Slowest"
                ])

                for row in algorithms:

                    writer.writerow([
                        row["algorithm"],
                        row["total"],
                        row["average_time"],
                        row["fastest"],
                        row["slowest"]
                    ])

            messagebox.showinfo(
                "Report Exported",
                f"Performance report saved successfully:\n{destination}"
            )

        except OSError as error:

            messagebox.showerror(
                "Export Error",
                str(error)
            )
