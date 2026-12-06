
import customtkinter as ctk

from tkinter import messagebox

from security.auth_manager import (
    register_user,
    authenticate,
    begin_totp_setup,
    confirm_totp_setup
)

from security.password_checker import evaluate_password


BG = "#080E19"
PANEL = "#121F32"
ACCENT = "#27D6C1"
TEXT = "#EDF4FF"
MUTED = "#8DA2BB"


class AuthWindow(ctk.CTk):

    def __init__(self):

        super().__init__()

        self.title("CipherX | Secure Authentication")
        self.geometry("560x700")
        self.minsize(480, 620)

        self.configure(fg_color=BG)

        self.authenticated = False
        self.current_username = None

        self.create_login_page()

    # ==========================================
    # REUSABLE PAGE CONTAINER
    # ==========================================

    def clear_window(self):

        for widget in self.winfo_children():
            widget.destroy()

    def create_header(self, parent):

        logo = ctk.CTkFrame(
            parent,
            width=62,
            height=62,
            corner_radius=17,
            fg_color=ACCENT
        )

        logo.pack(pady=(28, 12))
        logo.pack_propagate(False)

        ctk.CTkLabel(
            logo,
            text="CX",
            text_color=BG,
            font=ctk.CTkFont(size=23, weight="bold")
        ).pack(expand=True)

        ctk.CTkLabel(
            parent,
            text="CIPHERX",
            text_color=TEXT,
            font=ctk.CTkFont(size=28, weight="bold")
        ).pack(pady=3)

        ctk.CTkLabel(
            parent,
            text="ADVANCED FILE SECURITY SYSTEM",
            text_color=ACCENT,
            font=ctk.CTkFont(size=10, weight="bold")
        ).pack(pady=(0, 20))

    def create_shell(self, heading, subtitle):

        self.clear_window()

        body = ctk.CTkFrame(
            self,
            fg_color=PANEL,
            corner_radius=20
        )

        body.pack(
            fill="both",
            expand=True,
            padx=35,
            pady=25
        )

        self.create_header(body)

        ctk.CTkLabel(
            body,
            text=heading,
            text_color=TEXT,
            font=ctk.CTkFont(size=23, weight="bold")
        ).pack(pady=(5, 5))

        ctk.CTkLabel(
            body,
            text=subtitle,
            text_color=MUTED,
            font=ctk.CTkFont(size=11),
            wraplength=400
        ).pack(pady=(0, 18))

        return body

    def create_entry(self, parent, placeholder, show=None):

        entry = ctk.CTkEntry(
            parent,
            height=43,
            corner_radius=9,
            placeholder_text=placeholder,
            show=show
        )

        entry.pack(
            fill="x",
            padx=35,
            pady=7
        )

        return entry

    # ==========================================
    # LOGIN PAGE
    # ==========================================

    def create_login_page(self, prefill=""):

        body = self.create_shell(
            "Welcome Back",
            "Sign in to access your CipherX security workspace."
        )

        self.login_username = self.create_entry(
            body,
            "Username"
        )

        self.login_username.insert(0, prefill)

        self.login_password = self.create_entry(
            body,
            "Password",
            show="*"
        )

        self.login_otp = self.create_entry(
            body,
            "Authenticator code (if 2FA is enabled)"
        )

        ctk.CTkButton(
            body,
            text="SECURE LOGIN",
            height=45,
            fg_color=ACCENT,
            hover_color="#1CA999",
            text_color=BG,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.login_user
        ).pack(
            fill="x",
            padx=35,
            pady=(18, 10)
        )

        ctk.CTkLabel(
            body,
            text="Don't have an account?",
            text_color=MUTED
        ).pack(pady=(14, 5))

        ctk.CTkButton(
            body,
            text="CREATE NEW ACCOUNT",
            height=38,
            fg_color="#192A40",
            hover_color="#263A56",
            command=self.create_registration_page
        ).pack(
            fill="x",
            padx=35,
            pady=(5, 12)
        )

        ctk.CTkLabel(
            body,
            text="AES-GCM  |  RSA  |  DIGITAL SECURITY",
            text_color=MUTED,
            font=ctk.CTkFont(size=9)
        ).pack(pady=12)

        self.login_username.focus_set()

    # ==========================================
    # REGISTRATION PAGE
    # ==========================================

    def create_registration_page(self):

        body = self.create_shell(
            "Create Account",
            "Register for your personal CipherX workspace."
        )

        self.reg_username = self.create_entry(
            body,
            "Choose username"
        )

        self.reg_password = self.create_entry(
            body,
            "Create strong password",
            show="*"
        )

        self.reg_confirm = self.create_entry(
            body,
            "Confirm password",
            show="*"
        )

        self.strength_label = ctk.CTkLabel(
            body,
            text="Password strength: Not checked",
            text_color=MUTED,
            font=ctk.CTkFont(size=11)
        )

        self.strength_label.pack(pady=7)

        self.reg_password.bind(
            "<KeyRelease>",
            self.update_password_strength
        )

        self.reg_username.bind(
            "<KeyRelease>",
            self.update_password_strength
        )

        ctk.CTkButton(
            body,
            text="REGISTER ACCOUNT",
            height=45,
            fg_color=ACCENT,
            hover_color="#1CA999",
            text_color=BG,
            font=ctk.CTkFont(size=13, weight="bold"),
            command=self.register_account
        ).pack(
            fill="x",
            padx=35,
            pady=(15, 10)
        )

        ctk.CTkButton(
            body,
            text="BACK TO LOGIN",
            height=38,
            fg_color="#192A40",
            hover_color="#263A56",
            command=self.create_login_page
        ).pack(
            fill="x",
            padx=35,
            pady=8
        )

    # ==========================================
    # PASSWORD STRENGTH
    # ==========================================

    def update_password_strength(self, event=None):

        password = self.reg_password.get()
        username = self.reg_username.get()

        if not password:

            self.strength_label.configure(
                text="Password strength: Not checked",
                text_color=MUTED
            )

            return

        try:

            result = evaluate_password(
                password,
                username
            )

            strength = result["strength"]
            score = result["score"]

            colors = {
                "Weak": "#F87171",
                "Medium": "#F5AD62",
                "Strong": ACCENT
            }

            self.strength_label.configure(
                text=f"Password Strength: {strength} ({score}/10)",
                text_color=colors[strength]
            )

        except (ValueError, TypeError):

            self.strength_label.configure(
                text="Invalid password input",
                text_color="#F87171"
            )

    # ==========================================
    # REGISTER ACCOUNT
    # ==========================================

    def register_account(self):

        username = self.reg_username.get().strip()
        password = self.reg_password.get()
        confirmation = self.reg_confirm.get()

        if not username or not password or not confirmation:

            messagebox.showwarning(
                "Missing Information",
                "Please complete all registration fields."
            )

            return

        if password != confirmation:

            messagebox.showerror(
                "Password Mismatch",
                "Both passwords must match."
            )

            return

        try:

            register_user(
                username,
                password
            )

            messagebox.showinfo(
                "Registration Successful",
                "Your CipherX account has been created.\n\n"
                "You can now log in."
            )

            self.create_login_page(username)

        except Exception as error:

            messagebox.showerror(
                "Registration Error",
                str(error)
            )

    # ==========================================
    # LOGIN ACCOUNT
    # ==========================================

    def login_user(self):

        username = self.login_username.get().strip()
        password = self.login_password.get()
        otp = self.login_otp.get().strip()

        if not username or not password:

            messagebox.showwarning(
                "Missing Information",
                "Enter your username and password."
            )

            return

        try:

            result = authenticate(
                username,
                password,
                otp if otp else None
            )

            self.current_username = result["username"]

            # Offer optional 2FA setup after successful login
            if not result["two_factor_enabled"]:

                enable = messagebox.askyesno(
                    "Additional Security",
                    "Your account is authenticated.\n\n"
                    "Would you like to enable Two-Factor "
                    "Authentication now?"
                )

                if enable:

                    self.show_totp_setup(
                        username,
                        password
                    )

                    return

            self.finish_login()

        except Exception as error:

            messagebox.showerror(
                "Login Failed",
                str(error)
            )

    # ==========================================
    # TWO-FACTOR SETUP PAGE
    # ==========================================

    def show_totp_setup(self, username, password):

        try:

            setup = begin_totp_setup(
                username,
                password
            )

            secret = setup["secret"]

            body = self.create_shell(
                "Enable Two-Factor Authentication",
                "Connect a TOTP-compatible authenticator application."
            )

            ctk.CTkLabel(
                body,
                text="YOUR AUTHENTICATOR SECRET",
                text_color=ACCENT,
                font=ctk.CTkFont(size=11, weight="bold")
            ).pack(pady=(8, 5))

            secret_box = ctk.CTkEntry(
                body,
                height=43,
                justify="center"
            )

            secret_box.pack(
                fill="x",
                padx=35,
                pady=7
            )

            secret_box.insert(0, secret)
            secret_box.configure(state="readonly")

            ctk.CTkButton(
                body,
                text="COPY SECRET",
                fg_color="#192A40",
                command=lambda: self.copy_secret(secret)
            ).pack(
                fill="x",
                padx=35,
                pady=6
            )

            ctk.CTkLabel(
                body,
                text=(
                    "Open a compatible authenticator app.\n"
                    "Add an account manually using the secret above.\n"
                    "Choose time-based one-time password (TOTP).\n"
                    "Then enter the six-digit code below."
                ),
                text_color=MUTED,
                justify="center",
                wraplength=390,
                font=ctk.CTkFont(size=11)
            ).pack(pady=15)

            self.totp_confirmation = ctk.CTkEntry(
                body,
                height=45,
                justify="center",
                placeholder_text="Enter six-digit verification code"
            )

            self.totp_confirmation.pack(
                fill="x",
                padx=35,
                pady=7
            )

            ctk.CTkButton(
                body,
                text="CONFIRM AND ENABLE 2FA",
                fg_color=ACCENT,
                hover_color="#1CA999",
                text_color=BG,
                height=45,
                command=lambda: self.confirm_totp(
                    username,
                    password
                )
            ).pack(
                fill="x",
                padx=35,
                pady=15
            )

            ctk.CTkButton(
                body,
                text="SKIP FOR NOW",
                fg_color="#192A40",
                hover_color="#263A56",
                command=self.finish_login
            ).pack(
                fill="x",
                padx=35,
                pady=5
            )

        except Exception as error:

            messagebox.showerror(
                "2FA Setup Error",
                str(error)
            )

            self.create_login_page(username)

    def copy_secret(self, secret):

        self.clipboard_clear()
        self.clipboard_append(secret)

        messagebox.showinfo(
            "Copied",
            "Authenticator secret copied."
        )

    def confirm_totp(self, username, password):

        code = self.totp_confirmation.get().strip()

        try:

            confirm_totp_setup(
                username,
                password,
                code
            )

            messagebox.showinfo(
                "2FA Enabled",
                "Two-Factor Authentication is now enabled.\n\n"
                "Your next login will require an authenticator code."
            )

            self.finish_login()

        except Exception as error:

            messagebox.showerror(
                "Verification Failed",
                str(error)
            )

    # ==========================================
    # OPEN MAIN APPLICATION
    # ==========================================

    def finish_login(self):

        self.authenticated = True

        self.destroy()
