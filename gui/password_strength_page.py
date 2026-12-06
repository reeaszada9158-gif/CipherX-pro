import customtkinter as ctk
from tkinter import messagebox

from security.password_checker import evaluate_password


BG = "#080E19"
PANEL = "#121F32"
ACCENT = "#27D6C1"
BLUE = "#5594FF"
ORANGE = "#F5AD62"
TEXT = "#EDF4FF"
MUTED = "#8DA2BB"


class PasswordStrengthPage(ctk.CTkFrame):
    """A local password-strength checker. Passwords are never stored."""

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.create_interface()

    def create_interface(self):
        body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=18, pady=14)

        ctk.CTkLabel(
            body, text="PASSWORD STRENGTH CHECKER",
            text_color=ACCENT, font=ctk.CTkFont(size=24, weight="bold")
        ).pack(anchor="w", padx=10, pady=(12, 5))

        ctk.CTkLabel(
            body,
            text="Check password quality locally. CipherX does not save or transmit the password.",
            text_color=MUTED, wraplength=760, justify="left"
        ).pack(anchor="w", padx=10, pady=(0, 18))

        card = ctk.CTkFrame(body, fg_color=PANEL, corner_radius=14)
        card.pack(fill="x", padx=8, pady=8)

        ctk.CTkLabel(
            card, text="PASSWORD TO CHECK", text_color=TEXT,
            font=ctk.CTkFont(weight="bold")
        ).pack(anchor="w", padx=18, pady=(18, 7))

        self.password_entry = ctk.CTkEntry(
            card, height=42, placeholder_text="Enter a password to evaluate",
            show="*"
        )
        self.password_entry.pack(fill="x", padx=18, pady=6)

        ctk.CTkLabel(
            card, text="USERNAME (OPTIONAL)", text_color=TEXT,
            font=ctk.CTkFont(weight="bold")
        ).pack(anchor="w", padx=18, pady=(12, 7))

        self.username_entry = ctk.CTkEntry(
            card, height=42, placeholder_text="Optional: compare against username"
        )
        self.username_entry.pack(fill="x", padx=18, pady=6)

        self.show_password = ctk.CTkCheckBox(
            card, text="Show password", command=self.toggle_password
        )
        self.show_password.pack(anchor="w", padx=18, pady=10)

        ctk.CTkButton(
            card, text="CHECK PASSWORD STRENGTH", height=43,
            fg_color=ACCENT, hover_color="#1CA999", text_color=BG,
            command=self.check_password
        ).pack(fill="x", padx=18, pady=(8, 18))

        result_card = ctk.CTkFrame(body, fg_color=PANEL, corner_radius=14)
        result_card.pack(fill="x", padx=8, pady=8)

        ctk.CTkLabel(
            result_card, text="ANALYSIS RESULT", text_color=ACCENT,
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w", padx=18, pady=(17, 8))

        self.result_label = ctk.CTkLabel(
            result_card, text="No password checked yet.",
            text_color=MUTED, font=ctk.CTkFont(size=17, weight="bold")
        )
        self.result_label.pack(anchor="w", padx=18, pady=6)

        self.score_label = ctk.CTkLabel(
            result_card, text="Score: -- / 10", text_color=TEXT
        )
        self.score_label.pack(anchor="w", padx=18, pady=4)

        self.details = ctk.CTkTextbox(
            result_card, height=190, fg_color="#0D1726",
            text_color=TEXT, wrap="word"
        )
        self.details.pack(fill="x", padx=18, pady=(8, 18))
        self.details.insert("1.0", "Strength checks and suggestions will appear here.")
        self.details.configure(state="disabled")

    def toggle_password(self):
        self.password_entry.configure(
            show="" if self.show_password.get() else "*"
        )

    def check_password(self):
        password = self.password_entry.get()
        username = self.username_entry.get().strip() or None

        if not password:
            messagebox.showwarning("Password Required", "Enter a password first.")
            return

        try:
            result = evaluate_password(password, username)
        except Exception as error:
            messagebox.showerror("Password Check Error", str(error))
            return

        strength = result["strength"]
        color = ACCENT if strength == "Strong" else ORANGE if strength == "Medium" else "#F06B75"
        self.result_label.configure(
            text=f"{strength.upper()} PASSWORD", text_color=color
        )
        self.score_label.configure(
            text=f"Score: {result['score']} / 10 checks passed"
        )

        lines = ["CHECK RESULTS"]
        for key, passed in result["checks"].items():
            readable = key.replace("_", " ").title()
            lines.append(f"{'PASS' if passed else 'NEEDS IMPROVEMENT'}  -  {readable}")

        lines.append("")
        lines.append("SUGGESTIONS")
        if result["suggestions"]:
            lines.extend(f"• {item}" for item in result["suggestions"])
        else:
            lines.append("No suggestions. The password passed the configured checks.")

        self.details.configure(state="normal")
        self.details.delete("1.0", "end")
        self.details.insert("1.0", "\n".join(lines))
        self.details.configure(state="disabled")
