"""Task 1: Set Dates from Filename."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from exiftool_wrapper.constants import PHOTO_DATE_TAGS, VIDEO_DATE_TAGS
from exiftool_wrapper.core.models import DatesFromFilenameSpec, MediaScope
from exiftool_wrapper.ui.components import MediaScopeSelector


class DatesFromFilenamePanel(ctk.CTkFrame):
    def __init__(self, master: ctk.CTkBaseClass, on_change: Callable[[], None]) -> None:
        super().__init__(master, fg_color="transparent")
        self._on_change = on_change

        self.scope_sel = MediaScopeSelector(self, on_change=on_change, default=MediaScope.BOTH)
        self.scope_sel.pack(anchor="w", pady=(0, 10))

        cols = ctk.CTkFrame(self, fg_color="transparent")
        cols.pack(fill="x", pady=(0, 8))

        # Photo tags
        p_frame = ctk.CTkFrame(cols)
        p_frame.pack(side="left", fill="both", expand=True, padx=(0, 8))
        ctk.CTkLabel(p_frame, text="Photo Date Tags", font=ctk.CTkFont(weight="bold")).pack(
            anchor="w", padx=10, pady=(8, 4)
        )
        self.photo_vars: dict[str, ctk.BooleanVar] = {}
        for tag in PHOTO_DATE_TAGS:
            var = ctk.BooleanVar(value=(tag == "AllDates"))
            self.photo_vars[tag] = var
            ctk.CTkCheckBox(p_frame, text=tag, variable=var, command=on_change).pack(
                anchor="w", padx=10, pady=2
            )

        # Video tags
        v_frame = ctk.CTkFrame(cols)
        v_frame.pack(side="left", fill="both", expand=True)
        ctk.CTkLabel(v_frame, text="Video Date Tags", font=ctk.CTkFont(weight="bold")).pack(
            anchor="w", padx=10, pady=(8, 4)
        )
        self.video_vars: dict[str, ctk.BooleanVar] = {}
        for tag in VIDEO_DATE_TAGS:
            var = ctk.BooleanVar(value=(tag == "AllDates"))
            self.video_vars[tag] = var
            ctk.CTkCheckBox(v_frame, text=tag, variable=var, command=on_change).pack(
                anchor="w", padx=10, pady=2
            )

        self.qt_utc_var = ctk.BooleanVar(value=True)
        ctk.CTkCheckBox(
            self,
            text="Use -api QuickTimeUTC for videos",
            variable=self.qt_utc_var,
            command=on_change,
        ).pack(anchor="w", pady=(4, 0))

    def get_scope(self) -> MediaScope:
        return self.scope_sel.get_scope()

    def get_spec(self) -> DatesFromFilenameSpec:
        p_tags = tuple(t for t, v in self.photo_vars.items() if v.get())
        v_tags = tuple(t for t, v in self.video_vars.items() if v.get())
        return DatesFromFilenameSpec(
            photo_tags=p_tags,
            video_tags=v_tags,
            quicktime_utc=self.qt_utc_var.get(),
        )
