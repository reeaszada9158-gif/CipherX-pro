
import customtkinter as ctk

# ==========================================
# CIPHERX - PREMIUM COLOR THEME
# ==========================================

BG = "#080E19"
SIDEBAR = "#0D1726"
PANEL = "#121F32"
PANEL_LIGHT = "#192A40"
LINE = "#26364B"

ACCENT = "#27D6C1"
BLUE = "#5594FF"
ORANGE = "#F5AD62"

TEXT = "#EDF4FF"
MUTED = "#8DA2BB"


class CipherXApp(ctk.CTk):

    def __init__(self, username=None):
        super().__init__()
        self.username = username
        self.title("CipherX | Advanced Security Suite")
        self.geometry("1250x800")
        self.minsize(1000, 650)

        self.configure(fg_color=BG)

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self.nav_buttons = {}

        # Sidebar
        self.sidebar = ctk.CTkFrame(
            self,
            width=245,
            corner_radius=0,
            fg_color=SIDEBAR
        )

        self.sidebar.grid(
            row=0,
            column=0,
            sticky="nsew"
        )

        self.sidebar.grid_propagate(False)

        # Main content
        self.content = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=BG
        )

        self.content.grid(
            row=0,
            column=1,
            sticky="nsew"
        )

        self.create_sidebar()
        self.show_page("Dashboard")

    # ======================================
    # SIDEBAR
    # ======================================

    def create_sidebar(self):

        brand = ctk.CTkFrame(
            self.sidebar,
            fg_color="transparent"
        )

        brand.pack(
            fill="x",
            padx=20,
            pady=(28, 25)
        )

        logo = ctk.CTkFrame(
            brand,
            width=43,
            height=43,
            corner_radius=12,
            fg_color=ACCENT
        )

        logo.pack(side="left")
        logo.pack_propagate(False)

        ctk.CTkLabel(
            logo,
            text="CX",
            text_color=BG,
            font=ctk.CTkFont(size=17, weight="bold")
        ).pack(expand=True)

        brand_text = ctk.CTkFrame(
            brand,
            fg_color="transparent"
        )

        brand_text.pack(side="left", padx=11)

        ctk.CTkLabel(
            brand_text,
            text="CIPHERX",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=TEXT
        ).pack(anchor="w")

        ctk.CTkLabel(
            brand_text,
            text="ADVANCED SECURITY",
            font=ctk.CTkFont(size=9, weight="bold"),
            text_color=ACCENT
        ).pack(anchor="w")

        ctk.CTkFrame(
            self.sidebar,
            height=1,
            fg_color=LINE
        ).pack(fill="x", padx=18, pady=(0, 20))

        ctk.CTkLabel(
            self.sidebar,
            text="WORKSPACE",
            text_color=MUTED,
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(anchor="w", padx=23, pady=(0, 10))

        navigation = [
            "Dashboard",
            "Text Encryption",
            "Encrypt Files",
            "Decrypt Files",
            "Batch & Folder",
            "QR Encryption",
            "Password Strength",
            "Password Generator",
            "File Analyzer",
            "Performance",
            "Activity Log",
            "Settings",
            "About Project"
        ]

        for page in navigation:

            button = ctk.CTkButton(
                self.sidebar,
                text=page,
                height=43,
                corner_radius=9,
                anchor="w",
                fg_color="transparent",
                hover_color=PANEL_LIGHT,
                text_color=MUTED,
                font=ctk.CTkFont(size=13),
                command=lambda p=page: self.show_page(p)
            )

            button.pack(
                fill="x",
                padx=15,
                pady=3
            )

            self.nav_buttons[page] = button

        # Bottom status card
        status = ctk.CTkFrame(
            self.sidebar,
            fg_color=PANEL,
            corner_radius=12
        )

        status.pack(
            side="bottom",
            fill="x",
            padx=14,
            pady=18
        )

        ctk.CTkLabel(
            status,
            text="●  LOCAL WORKSPACE",
            text_color=ACCENT,
            font=ctk.CTkFont(size=11, weight="bold")
        ).pack(anchor="w", padx=13, pady=(13, 5))

        ctk.CTkLabel(
            status,
            text="Database: SQLite",
            text_color=MUTED,
            font=ctk.CTkFont(size=11)
        ).pack(anchor="w", padx=13, pady=(0, 13))

    # ======================================
    # PAGE NAVIGATION
    # ======================================

    def show_page(self, page):

        for widget in self.content.winfo_children():
            widget.destroy()

        if page == "Dashboard":
            self.create_dashboard()

        elif page == "Settings":
            from gui.settings_page import SettingsPage
            SettingsPage(self.content, username=self.username)
        else:
            self.create_module_page(page)

    # ======================================
    # HEADER
    # ======================================

    def create_header(self, page):

        header = ctk.CTkFrame(
            self.content,
            fg_color="transparent"
        )

        header.pack(
            fill="x",
            padx=32,
            pady=(25, 14)
        )

        ctk.CTkLabel(
            header,
            text="CIPHERX  /  SECURITY WORKSPACE",
            text_color=ACCENT,
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(anchor="w")

        row = ctk.CTkFrame(
            header,
            fg_color="transparent"
        )

        row.pack(fill="x", pady=(7, 0))

        ctk.CTkLabel(
            row,
            text=page,
            font=ctk.CTkFont(size=29, weight="bold"),
            text_color=TEXT
        ).pack(side="left")

        ctk.CTkLabel(
            row,
            text="●  APPLICATION READY",
            fg_color=PANEL,
            text_color=ACCENT,
            corner_radius=8,
            padx=12,
            pady=8,
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(side="right")

    # ======================================
    # STAT CARDS
    # ======================================

    def create_stat_card(
        self,
        parent,
        column,
        heading,
        value,
        description,
        color=ACCENT
    ):

        card = ctk.CTkFrame(
            parent,
            fg_color=PANEL,
            corner_radius=15,
            border_width=1,
            border_color=LINE
        )

        card.grid(
            row=0,
            column=column,
            padx=7,
            sticky="nsew"
        )

        ctk.CTkLabel(
            card,
            text=heading.upper(),
            text_color=MUTED,
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(anchor="w", padx=17, pady=(17, 8))

        ctk.CTkLabel(
            card,
            text=value,
            text_color=color,
            font=ctk.CTkFont(size=25, weight="bold")
        ).pack(anchor="w", padx=17)

        ctk.CTkLabel(
            card,
            text=description,
            text_color=MUTED,
            font=ctk.CTkFont(size=10)
        ).pack(anchor="w", padx=17, pady=(5, 17))

    # ======================================
    # DASHBOARD
    # ======================================

    def create_dashboard(self):

        body = ctk.CTkScrollableFrame(
            self.content,
            fg_color="transparent",
            corner_radius=0
        )

        body.pack(
            fill="both",
            expand=True,
            padx=25,
            pady=(0, 20)
        )

        # Introduction banner
        banner = ctk.CTkFrame(
            body,
            fg_color="#142B3D",
            corner_radius=17,
            border_width=1,
            border_color="#24546A"
        )

        banner.pack(
            fill="x",
            padx=5,
            pady=(5, 20)
        )

        ctk.CTkLabel(
            banner,
            text="YOUR FILES. YOUR SECURITY.",
            font=ctk.CTkFont(size=23, weight="bold"),
            text_color=TEXT
        ).pack(
            anchor="w",
            padx=23,
            pady=(21, 5)
        )

        ctk.CTkLabel(
            banner,
            text=(
                "A multi-technique environment for file encryption, "
                "decryption and security analysis."
            ),
            text_color="#AAC3D9",
            font=ctk.CTkFont(size=12)
        ).pack(
            anchor="w",
            padx=23,
            pady=(0, 21)
        )

        # Statistics
        stats = ctk.CTkFrame(
            body,
            fg_color="transparent"
        )

        stats.pack(
            fill="x",
            padx=5,
            pady=(0, 20)
        )

        for i in range(4):
            stats.grid_columnconfigure(i, weight=1)

        self.create_stat_card(
            stats, 0, "Algorithms", "05",
            "Available techniques", ACCENT
        )

        self.create_stat_card(
            stats, 1, "Modern Engine", "AES-GCM",
            "Primary file protection", BLUE
        )

        self.create_stat_card(
            stats, 2, "Database", "SQLite",
            "Local storage", ORANGE
        )

        self.create_stat_card(
            stats, 3, "Application", "ACTIVE",
            "Development mode", ACCENT
        )

        # Quick actions
        ctk.CTkLabel(
            body,
            text="QUICK ACTIONS",
            text_color=TEXT,
            font=ctk.CTkFont(size=17, weight="bold")
        ).pack(
            anchor="w",
            padx=8,
            pady=(5, 10)
        )

        actions = ctk.CTkFrame(
            body,
            fg_color="transparent"
        )

        actions.pack(
            fill="x",
            padx=5,
            pady=(0, 20)
        )

        actions.grid_columnconfigure((0, 1), weight=1)

        self.create_action_card(
            actions,
            0,
            "01",
            "Encrypt Files",
            "Protect documents, images and other files.",
            "OPEN ENCRYPTION CENTER",
            "Encrypt Files",
            ACCENT
        )

        self.create_action_card(
            actions,
            1,
            "02",
            "Decrypt Files",
            "Restore files using their correct keys.",
            "OPEN DECRYPTION CENTER",
            "Decrypt Files",
            BLUE
        )

        # Lower panels
        lower = ctk.CTkFrame(
            body,
            fg_color="transparent"
        )

        lower.pack(
            fill="x",
            padx=5,
            pady=(0, 20)
        )

        lower.grid_columnconfigure(0, weight=1)
        lower.grid_columnconfigure(1, weight=1)

        self.create_activity_panel(lower)
        self.create_algorithm_panel(lower)

        ctk.CTkLabel(
            body,
            text="CIPHERX  |  PROJECT BY ABSUM",
            text_color=MUTED,
            font=ctk.CTkFont(size=10)
        ).pack(pady=15)

    # ======================================
    # QUICK ACTION CARDS
    # ======================================

    def create_action_card(
        self,
        parent,
        column,
        number,
        title,
        description,
        button_text,
        target_page,
        color
    ):

        card = ctk.CTkFrame(
            parent,
            fg_color=PANEL,
            corner_radius=15,
            border_width=1,
            border_color=LINE
        )

        card.grid(
            row=0,
            column=column,
            padx=7,
            sticky="nsew"
        )

        ctk.CTkLabel(
            card,
            text=number,
            text_color=color,
            font=ctk.CTkFont(size=27, weight="bold")
        ).pack(
            anchor="w",
            padx=18,
            pady=(16, 3)
        )

        ctk.CTkLabel(
            card,
            text=title,
            text_color=TEXT,
            font=ctk.CTkFont(size=19, weight="bold")
        ).pack(
            anchor="w",
            padx=18,
            pady=3
        )

        ctk.CTkLabel(
            card,
            text=description,
            text_color=MUTED,
            font=ctk.CTkFont(size=11),
            wraplength=300
        ).pack(
            anchor="w",
            padx=18,
            pady=(0, 15)
        )

        ctk.CTkButton(
            card,
            text=button_text,
            height=37,
            corner_radius=9,
            fg_color=color,
            hover_color="#219E98" if color == ACCENT else "#3474DB",
            text_color=BG,
            font=ctk.CTkFont(size=10, weight="bold"),
            command=lambda: self.show_page(target_page)
        ).pack(
            fill="x",
            padx=18,
            pady=(0, 18)
        )

    # ======================================
    # ACTIVITY PANEL
    # ======================================

    def create_activity_panel(self, parent):

        panel = ctk.CTkFrame(
            parent,
            fg_color=PANEL,
            corner_radius=15
        )

        panel.grid(
            row=0,
            column=0,
            padx=7,
            sticky="nsew"
        )

        ctk.CTkLabel(
            panel,
            text="RECENT ACTIVITY",
            text_color=TEXT,
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(
            anchor="w",
            padx=17,
            pady=(17, 8)
        )

        ctk.CTkLabel(
            panel,
            text="No operations recorded yet.",
            text_color=MUTED,
            font=ctk.CTkFont(size=12)
        ).pack(
            anchor="w",
            padx=17,
            pady=(18, 5)
        )

        ctk.CTkLabel(
            panel,
            text="Your encryption history will appear here.",
            text_color=MUTED,
            font=ctk.CTkFont(size=10)
        ).pack(
            anchor="w",
            padx=17,
            pady=(0, 20)
        )

    # ======================================
    # ALGORITHM PANEL
    # ======================================

    def create_algorithm_panel(self, parent):

        panel = ctk.CTkFrame(
            parent,
            fg_color=PANEL,
            corner_radius=15
        )

        panel.grid(
            row=0,
            column=1,
            padx=7,
            sticky="nsew"
        )

        ctk.CTkLabel(
            panel,
            text="ALGORITHM ROADMAP",
            text_color=TEXT,
            font=ctk.CTkFont(size=13, weight="bold")
        ).pack(
            anchor="w",
            padx=17,
            pady=(17, 10)
        )

        algorithms = [
            ("AES-GCM", "MODERN"),
            ("MONOALPHABETIC", "CLASSICAL"),
            ("RAIL FENCE", "CLASSICAL"),
            ("CAESAR", "CLASSICAL"),
            ("VIGENERE", "CLASSICAL")
        ]

        for name, category in algorithms:

            row = ctk.CTkFrame(
                panel,
                fg_color="transparent"
            )

            row.pack(
                fill="x",
                padx=17,
                pady=5
            )

            ctk.CTkLabel(
                row,
                text=name,
                text_color=TEXT,
                font=ctk.CTkFont(size=10, weight="bold")
            ).pack(side="left")

            ctk.CTkLabel(
                row,
                text=category,
                text_color=ACCENT if category == "MODERN" else MUTED,
                font=ctk.CTkFont(size=9)
            ).pack(side="right")

    # ======================================
    # FUNCTIONAL MODULE PAGES
    # ======================================

    def create_module_page(self, page):

        # Direct text encryption
        if page == "Text Encryption":

            from gui.text_crypto_page import TextCryptoPage

            screen = TextCryptoPage(self.content)
            screen.pack(fill="both", expand=True, padx=32, pady=(10, 30))
            return

        # Password Strength Checker
        if page == "Password Strength":

            from gui.password_strength_page import PasswordStrengthPage

            screen = PasswordStrengthPage(self.content)
            screen.pack(fill="both", expand=True, padx=32, pady=(10, 30))
            return

        # Secure Password Generator
        if page == "Password Generator":

            from gui.password_generator_page import PasswordGeneratorPage

            screen = PasswordGeneratorPage(self.content)
            screen.pack(fill="both", expand=True, padx=32, pady=(10, 30))
            return

        # File Analyzer and SHA-256 integrity verification
        if page == "File Analyzer":

            from gui.file_analyzer_page import FileAnalyzerPage

            screen = FileAnalyzerPage(self.content)
            screen.pack(fill="both", expand=True, padx=32, pady=(10, 30))
            return

        # Project information and attribution
        if page == "About Project":

            from gui.about_page import AboutProjectPage

            screen = AboutProjectPage(self.content)
            screen.pack(fill="both", expand=True, padx=32, pady=(10, 30))
            return
        # QR Code Encryption
        if page == "QR Encryption":

            from gui.qr_encryption_page import QREncryptionPage

            screen = QREncryptionPage(self.content)

            screen.pack(
                fill="both",
                expand=True,
                padx=32,
                pady=(10, 30)
            )

            return
        # Encryption Center
        if page == "Encrypt Files":

            from gui.crypto_page import CryptoPage

            screen = CryptoPage(
                self.content,
                mode="encrypt"
            )

            screen.pack(
                fill="both",
                expand=True,
                padx=32,
                pady=(10, 30)
            )

            return

        # Decryption Center
        if page == "Decrypt Files":

            from gui.crypto_page import CryptoPage

            screen = CryptoPage(
                self.content,
                mode="decrypt"
            )

            screen.pack(
                fill="both",
                expand=True,
                padx=32,
                pady=(10, 30)
            )

            return

        # Batch and Folder
        if page == "Batch & Folder":

            from gui.batch_page import BatchPage

            screen = BatchPage(self.content)

            screen.pack(
                fill="both",
                expand=True,
                padx=32,
                pady=(10, 30)
            )

            return

        # Activity History
        if page == "Activity Log":

            from gui.history_page import ActivityHistoryPage

            screen = ActivityHistoryPage(self.content)

            screen.pack(
                fill="both",
                expand=True,
                padx=32,
                pady=(10, 30)
            )

            return

        # Performance Analytics
        if page == "Performance":

            from gui.performance_page import PerformancePage

            screen = PerformancePage(self.content)

            screen.pack(
                fill="both",
                expand=True,
                padx=32,
                pady=(10, 30)
            )

            return

        # Other modules
        card = ctk.CTkFrame(
            self.content,
            fg_color=PANEL,
            corner_radius=16
        )

        card.pack(
            fill="both",
            expand=True,
            padx=32,
            pady=(10, 30)
        )

        ctk.CTkLabel(
            card,
            text=page,
            text_color=ACCENT,
            font=ctk.CTkFont(size=27, weight="bold")
        ).pack(pady=(55, 15))

        ctk.CTkLabel(
            card,
            text="MODULE UNDER DEVELOPMENT",
            text_color=ORANGE,
            font=ctk.CTkFont(size=12, weight="bold")
        ).pack(pady=8)

        ctk.CTkLabel(
            card,
            text=(
                "This section is part of the CipherX architecture.\n"
                "Its actual functionality will be added in upcoming phases."
            ),
            text_color=MUTED,
            font=ctk.CTkFont(size=13),
            justify="center"
        ).pack(pady=15)

        ctk.CTkButton(
            card,
            text="RETURN TO DASHBOARD",
            fg_color=ACCENT,
            hover_color="#219E98",
            text_color=BG,
            command=lambda: self.show_page("Dashboard")
        ).pack(pady=15)


# ==========================================
# APPLICATION ENTRY POINT
# ==========================================

if __name__ == "__main__":

    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")

    app = CipherXApp()
    app.mainloop()
