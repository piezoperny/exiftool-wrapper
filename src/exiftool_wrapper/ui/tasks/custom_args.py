"""Task 8: Custom ExifTool Arguments (Escape Hatch)."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from exiftool_wrapper.core.models import CustomArgsSpec, MediaScope


class CustomArgsPanel(ctk.CTkFrame):
    def __init__(self, master: ctk.CTkBaseClass, on_change: Callable[[], None]) -> None:
        super().__init__(master, fg_color="transparent")
        ctk.CTkLabel(
            self,
            text='Enter raw ExifTool arguments (e.g. -Artist="Marco" -Copyright="2026"):',
            font=ctk.CTkFont(weight="bold"),
        ).pack(anchor="w", pady=(0, 6))

        self.args_box = ctk.CTkTextbox(self, height=90)
        self.args_box.pack(fill="x")
        self.args_box.bind("<KeyRelease>", lambda _: on_change())

    def get_scope(self) -> MediaScope:
        return MediaScope.BOTH

    def get_spec(self) -> CustomArgsSpec:
        return CustomArgsSpec(raw_args=self.args_box.get("1.0", "end").strip())
