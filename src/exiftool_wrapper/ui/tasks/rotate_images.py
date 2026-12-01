"""Task 6: Rotate Images (EXIF Orientation)."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from exiftool_wrapper.constants import ORIENTATION_CHOICES
from exiftool_wrapper.core.models import MediaScope, RotateImagesSpec


class RotateImagesPanel(ctk.CTkFrame):
    def __init__(self, master: ctk.CTkBaseClass, on_change: Callable[[], None]) -> None:
        super().__init__(master, fg_color="transparent")
        ctk.CTkLabel(
            self,
            text="Select EXIF Orientation (Photos only):",
            font=ctk.CTkFont(weight="bold"),
        ).pack(anchor="w", pady=(0, 6))

        self.val_var = ctk.IntVar(value=8)
        for label, val in ORIENTATION_CHOICES.items():
            ctk.CTkRadioButton(
                self,
                text=f"{label} (-Orientation={val} -n)",
                variable=self.val_var,
                value=val,
                command=on_change,
            ).pack(anchor="w", pady=3)

    def get_scope(self) -> MediaScope:
        return MediaScope.PHOTOS

    def get_spec(self) -> RotateImagesSpec:
        return RotateImagesSpec(orientation_value=self.val_var.get())
