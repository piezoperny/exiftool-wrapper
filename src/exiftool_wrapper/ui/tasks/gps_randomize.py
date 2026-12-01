"""Task 5: Randomize GPS Around Location."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from exiftool_wrapper.core.models import FavoriteLocation, GpsRandomizeSpec, MediaScope
from exiftool_wrapper.ui.components import CoordInputPanel, MediaScopeSelector


class GpsRandomizePanel(ctk.CTkFrame):
    def __init__(
        self,
        master: ctk.CTkBaseClass,
        favorites: list[FavoriteLocation],
        on_change: Callable[[], None],
        on_save_favorite: Callable[[FavoriteLocation], None],
        on_delete_favorite: Callable[[str], None],
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self.scope_sel = MediaScopeSelector(self, on_change=on_change, default=MediaScope.BOTH)
        self.scope_sel.pack(anchor="w", pady=(0, 10))

        self.coords = CoordInputPanel(
            self,
            favorites=favorites,
            on_change=on_change,
            on_save_favorite=on_save_favorite,
            on_delete_favorite=on_delete_favorite,
            show_radius=True,
        )
        self.coords.pack(fill="x")

    def get_scope(self) -> MediaScope:
        return self.scope_sel.get_scope()

    def get_spec(self) -> GpsRandomizeSpec:
        lat, lon, alt, radius = self.coords.get_values()
        return GpsRandomizeSpec(
            latitude=lat, longitude=lon, altitude=alt, radius_meters=radius
        )
