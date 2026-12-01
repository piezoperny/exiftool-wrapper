"""Task 2: Rename Files from Date."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from exiftool_wrapper.core.models import MediaScope, RenameFilesSpec
from exiftool_wrapper.ui.components import MediaScopeSelector


class RenameFilesPanel(ctk.CTkFrame):
    def __init__(self, master: ctk.CTkBaseClass, on_change: Callable[[], None]) -> None:
        super().__init__(master, fg_color="transparent")
        self._on_change = on_change

        self.scope_sel = MediaScopeSelector(self, on_change=on_change, default=MediaScope.BOTH)
        self.scope_sel.pack(anchor="w", pady=(0, 10))

        self.mode_var = ctk.StringVar(value="standard")
        ctk.CTkLabel(self, text="Rename Format:", font=ctk.CTkFont(weight="bold")).pack(
            anchor="w", pady=(0, 4)
        )
        ctk.CTkRadioButton(
            self,
            text="Standard Date Rename (YYYYMMDD_HHMMSS.ext)",
            variable=self.mode_var,
            value="standard",
            command=on_change,
        ).pack(anchor="w", pady=2)
        ctk.CTkRadioButton(
            self,
            text="Portfolio Rename (Date-Make Model_ISO_FNumber_Exp--Lat_Lon.ext, Photos only)",
            variable=self.mode_var,
            value="portfolio",
            command=on_change,
        ).pack(anchor="w", pady=2)

        self.collision_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            self,
            text="Avoid filename collisions (append -1, -2 suffix via %%-c)",
            variable=self.collision_var,
            command=on_change,
        ).pack(anchor="w", pady=(10, 0))

    def get_scope(self) -> MediaScope:
        if self.mode_var.get() == "portfolio":
            return MediaScope.PHOTOS
        return self.scope_sel.get_scope()

    def get_spec(self) -> RenameFilesSpec:
        mode = "portfolio" if self.mode_var.get() == "portfolio" else "standard"
        return RenameFilesSpec(mode=mode, avoid_collisions=self.collision_var.get())
