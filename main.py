
import customtkinter as ctk
import sqlite3

from database.db import initialize_database, DB_PATH
from gui.auth_pages import AuthWindow
from gui.dashboard import CipherXApp


def load_saved_appearance():

    try:
        with sqlite3.connect(DB_PATH) as connection:

            connection.execute("""
                CREATE TABLE IF NOT EXISTS app_settings (
                    setting_key TEXT PRIMARY KEY,
                    setting_value TEXT
                )
            """)

            result = connection.execute("""
                SELECT setting_value
                FROM app_settings
                WHERE setting_key = ?
            """, ("appearance",)).fetchone()

        if result and result[0] in ["Dark", "Light", "System"]:
            return result[0]

        return "Dark"

    except Exception as error:
        print(f"Appearance loading error: {error}")
        return "Dark"


def main():

    # Initialize database
    initialize_database()

    # Configure application theme
    ctk.set_default_color_theme("blue")

    # Restore saved appearance
    saved_appearance = load_saved_appearance()
    ctk.set_appearance_mode(saved_appearance)

    print(f"CipherX Appearance: {saved_appearance}")

    # Open login window
    login_window = AuthWindow()
    login_window.mainloop()

    # Open dashboard after successful login
    if login_window.authenticated:

        application = CipherXApp(
    username=login_window.current_username
)
        application.mainloop()

    print("CipherX application closed.")


if __name__ == "__main__":
    main()
