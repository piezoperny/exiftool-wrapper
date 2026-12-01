"""Task 7: Wipe All Metadata."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from exiftool_wrapper.core.models import MediaScope, WipeMetadataSpec
from exiftool_wrapper.ui.components import MediaScopeSelector


class WipeMetadataPanel(ctk.CTkFrame):
    def __init__(self, master: ctk.CTkBaseClass, on_change: Callable[[], None]) -> None:
        super().__init__(master, fg_color="transparent")
        self.scope_sel = MediaScopeSelector(self, on_change=on_change, default=MediaScope.BOTH)
        self.scope_sel.pack(anchor="w", pady=(0, 10))

        warn = ctk.CTkLabel(
            self,
            text="Warning: This will strip ALL EXIF, XMP, IPTC, GPS, and QuickTime metadata (-all=).\n"
            "You will be asked to confirm before execution.",
            text_color="#d97706",
            justify="left",
        )
        warn.pack(anchor="w", pady=(4, 0))

    def get_scope(self) -> MediaScope:
        return self.scope_sel.get_scope()

    def get_spec(self) -> WipeMetadataSpec:
        return WipeMetadataSpec()
