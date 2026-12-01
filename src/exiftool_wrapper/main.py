"""Application entry point."""

from __future__ import annotations

import customtkinter as ctk

from exiftool_wrapper.ui.app import ExifToolWrapperApp


def main() -> None:
    ctk.set_appearance_mode("System")
    ctk.set_default_color_theme("blue")
    app = ExifToolWrapperApp()
    app.mainloop()


if __name__ == "__main__":
    main()
