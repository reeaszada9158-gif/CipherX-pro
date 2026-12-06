import customtkinter as ctk


BG = "#080E19"
PANEL = "#121F32"
ACCENT = "#27D6C1"
BLUE = "#5594FF"
TEXT = "#EDF4FF"
MUTED = "#8DA2BB"


class AboutProjectPage(ctk.CTkFrame):
    """Project information and attribution page."""

    def __init__(self, master):
        super().__init__(master, fg_color="transparent")
        self.create_interface()

    def create_interface(self):
        body = ctk.CTkScrollableFrame(self, fg_color="transparent")
        body.pack(fill="both", expand=True, padx=25, pady=18)

        hero = ctk.CTkFrame(
            body, fg_color="#142B3D", corner_radius=18,
            border_width=1, border_color="#24546A"
        )
        hero.pack(fill="x", padx=5, pady=(5, 16))

        ctk.CTkLabel(
            hero, text="CIPHERX", text_color=TEXT,
            font=ctk.CTkFont(size=31, weight="bold")
        ).pack(pady=(25, 5))

        ctk.CTkLabel(
            hero, text="ADVANCED FILE ENCRYPTION & DECRYPTION SYSTEM",
            text_color=ACCENT, font=ctk.CTkFont(size=12, weight="bold"),
            wraplength=700, justify="center"
        ).pack(padx=20, pady=(0, 18))

        ctk.CTkLabel(
            hero, text="PROJECT BY", text_color=MUTED,
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(pady=(8, 2))

        ctk.CTkLabel(
            hero, text="ABSUM", text_color=ACCENT,
            font=ctk.CTkFont(size=34, weight="bold")
        ).pack(pady=(0, 25))

        info = ctk.CTkFrame(body, fg_color=PANEL, corner_radius=15)
        info.pack(fill="x", padx=5, pady=9)

        ctk.CTkLabel(
            info, text="PROJECT INFORMATION", text_color=ACCENT,
            font=ctk.CTkFont(size=16, weight="bold")
        ).pack(anchor="w", padx=20, pady=(18, 10))

        rows = [
            ("Project Title", "CipherX"),
            ("Project Type", "Final Year Project"),
            ("Programming Language", "Python"),
            ("GUI Framework", "CustomTkinter"),
            ("Database", "SQLite"),
            ("Version", "1.0"),
        ]

        for label, value in rows:
            row = ctk.CTkFrame(info, fg_color="transparent")
            row.pack(fill="x", padx=20, pady=5)
            ctk.CTkLabel(
                row, text=label, text_color=MUTED,
                font=ctk.CTkFont(size=12)
            ).pack(side="left")
            ctk.CTkLabel(
                row, text=value, text_color=TEXT,
                font=ctk.CTkFont(size=12, weight="bold")
            ).pack(side="right")

        ctk.CTkFrame(info, height=1, fg_color="#26364B").pack(
            fill="x", padx=20, pady=12
        )

        ctk.CTkLabel(
            info, text="PROJECT DESCRIPTION", text_color=ACCENT,
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(anchor="w", padx=20, pady=(5, 6))

        ctk.CTkLabel(
            info,
            text=(
                "CipherX is a desktop application designed to protect files "
                "through encryption and controlled decryption. It combines "
                "classical cipher demonstrations with AES-256-GCM file "
                "encryption, password-based key derivation, user authentication, "
                "batch processing, activity history and performance analytics."
            ),
            text_color=TEXT, wraplength=760, justify="left"
        ).pack(anchor="w", padx=20, pady=(0, 18))

        features = ctk.CTkFrame(body, fg_color=PANEL, corner_radius=15)
        features.pack(fill="x", padx=5, pady=9)

        ctk.CTkLabel(
            features, text="CORE CAPABILITIES", text_color=ACCENT,
            font=ctk.CTkFont(size=15, weight="bold")
        ).pack(anchor="w", padx=20, pady=(18, 8))

        capability_text = (
            "• AES-256-GCM file encryption and decryption\n"
            "• Scrypt password-based key derivation\n"
            "• Classical cipher demonstrations\n"
            "• Batch and folder processing\n"
            "• User authentication and optional two-factor authentication\n"
            "• File integrity checking with SHA-256\n"
            "• SQLite activity history and performance reports"
        )
        ctk.CTkLabel(
            features, text=capability_text, text_color=TEXT,
            justify="left", wraplength=760
        ).pack(anchor="w", padx=20, pady=(0, 18))
