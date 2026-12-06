import customtkinter as ctk
from tkinter import messagebox

from security.password_generator import generate_password


BG = "#080E19"
PANEL = "#121F32"
ACCENT = "#27D6C1"
TEXT = "#EDF4FF"
MUTED = "#8DA2BB"


class PasswordGeneratorPage(ctk.CTkFrame):
    """Generate strong random passwords with Python's secrets module."""

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.create_interface()

    def create_interface(self):
        body = ctk.CTkFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=28, pady=20)

        ctk.CTkLabel(
            body, text="SECURE PASSWORD GENERATOR",
            text_color=ACCENT, font=ctk.CTkFont(size=24, weight="bold")
        ).pack(anchor="w", pady=(12, 5))

        ctk.CTkLabel(
            body,
            text="Create random passwords using Python's secure random generator.",
            text_color=MUTED
        ).pack(anchor="w", pady=(0, 18))

        card = ctk.CTkFrame(body, fg_color=PANEL, corner_radius=14)
        card.pack(fill="x", pady=8)

        ctk.CTkLabel(
            card, text="PASSWORD LENGTH (8–128)", text_color=TEXT,
            font=ctk.CTkFont(weight="bold")
        ).pack(anchor="w", padx=18, pady=(18, 7))

        self.length_entry = ctk.CTkEntry(card, height=40)
        self.length_entry.insert(0, "16")
        self.length_entry.pack(fill="x", padx=18, pady=6)

        ctk.CTkLabel(
            card, text="CHARACTER GROUPS", text_color=TEXT,
            font=ctk.CTkFont(weight="bold")
        ).pack(anchor="w", padx=18, pady=(13, 6))

        options = ctk.CTkFrame(card, fg_color="transparent")
        options.pack(fill="x", padx=14, pady=5)

        self.lower_var = ctk.CTkCheckBox(options, text="Lowercase (a-z)")
        self.upper_var = ctk.CTkCheckBox(options, text="Uppercase (A-Z)")
        self.digits_var = ctk.CTkCheckBox(options, text="Numbers (0-9)")
        self.symbols_var = ctk.CTkCheckBox(options, text="Symbols (!@#)")

        for checkbox in (
            self.lower_var, self.upper_var, self.digits_var, self.symbols_var
        ):
            checkbox.pack(anchor="w", padx=6, pady=6)
            checkbox.select()

        ctk.CTkButton(
            card, text="GENERATE PASSWORD", height=43,
            fg_color=ACCENT, hover_color="#1CA999", text_color=BG,
            command=self.create_password
        ).pack(fill="x", padx=18, pady=(12, 18))

        result_card = ctk.CTkFrame(body, fg_color=PANEL, corner_radius=14)
        result_card.pack(fill="x", pady=10)

        ctk.CTkLabel(
            result_card, text="GENERATED PASSWORD", text_color=ACCENT,
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w", padx=18, pady=(18, 8))

        self.password_output = ctk.CTkEntry(
            result_card, height=44, show="*",
            placeholder_text="Your generated password will appear here"
        )
        self.password_output.pack(fill="x", padx=18, pady=7)

        self.show_var = ctk.CTkCheckBox(
            result_card, text="Show generated password",
            command=self.toggle_visibility
        )
        self.show_var.pack(anchor="w", padx=18, pady=7)

        buttons = ctk.CTkFrame(result_card, fg_color="transparent")
        buttons.pack(fill="x", padx=12, pady=(5, 16))

        ctk.CTkButton(
            buttons, text="COPY PASSWORD", fg_color="#192A40",
            hover_color="#263A56", command=self.copy_password
        ).pack(side="left", padx=6)

        ctk.CTkButton(
            buttons, text="GENERATE ANOTHER", fg_color="#192A40",
            hover_color="#263A56", command=self.create_password
        ).pack(side="left", padx=6)

        ctk.CTkLabel(
            body,
            text="Generated passwords are not saved in the CipherX database.",
            text_color=MUTED
        ).pack(anchor="w", pady=10)

    def toggle_visibility(self):
        self.password_output.configure(
            show="" if self.show_var.get() else "*"
        )

    def create_password(self):
        try:
            length = int(self.length_entry.get().strip())
            password = generate_password(
                length=length,
                use_lowercase=bool(self.lower_var.get()),
                use_uppercase=bool(self.upper_var.get()),
                use_digits=bool(self.digits_var.get()),
                use_symbols=bool(self.symbols_var.get()),
            )
        except (ValueError, TypeError) as error:
            messagebox.showwarning("Invalid Settings", str(error))
            return

        self.password_output.delete(0, "end")
        self.password_output.insert(0, password)

    def copy_password(self):
        password = self.password_output.get()
        if not password:
            messagebox.showwarning("No Password", "Generate a password first.")
            return

        self.clipboard_clear()
        self.clipboard_append(password)
        self.update()
        messagebox.showinfo("Copied", "Password copied to clipboard.")
