"""Reusable UI components: MediaScopeSelector and CoordInputPanel."""

from __future__ import annotations

from typing import Callable

import customtkinter as ctk

from exiftool_wrapper.core.coords import parse_google_maps_coords
from exiftool_wrapper.core.models import FavoriteLocation, MediaScope


class MediaScopeSelector(ctk.CTkFrame):
    """Segmented control for Both (Auto) / Photos only / Videos only."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        on_change: Callable[[], None],
        default: MediaScope = MediaScope.BOTH,
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self._on_change = on_change
        self._map = {
            "Both (Auto)": MediaScope.BOTH,
            "Photos only": MediaScope.PHOTOS,
            "Videos only": MediaScope.VIDEOS,
        }
        self._rev_map = {v: k for k, v in self._map.items()}

        ctk.CTkLabel(self, text="Media Scope:", font=ctk.CTkFont(weight="bold")).pack(
            side="left", padx=(0, 8)
        )
        self.seg = ctk.CTkSegmentedButton(
            self,
            values=list(self._map.keys()),
            command=lambda _: self._on_change(),
        )
        self.seg.set(self._rev_map[default])
        self.seg.pack(side="left")

    def get_scope(self) -> MediaScope:
        return self._map[self.seg.get()]


class CoordInputPanel(ctk.CTkFrame):
    """Google Maps quick-paste, Lat/Lon/Alt fields, and Saved Favorites."""

    def __init__(
        self,
        master: ctk.CTkBaseClass,
        favorites: list[FavoriteLocation],
        on_change: Callable[[], None],
        on_save_favorite: Callable[[FavoriteLocation], None],
        on_delete_favorite: Callable[[str], None],
        show_radius: bool = False,
    ) -> None:
        super().__init__(master, fg_color="transparent")
        self._favorites = favorites
        self._on_change = on_change
        self._on_save_favorite = on_save_favorite
        self._on_delete_favorite = on_delete_favorite
        self._show_radius = show_radius

        # Favorites row
        fav_row = ctk.CTkFrame(self, fg_color="transparent")
        fav_row.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(fav_row, text="Saved Spot:", width=110, anchor="w").pack(side="left")
        self.fav_var = ctk.StringVar(value="(None)")
        self.fav_menu = ctk.CTkOptionMenu(
            fav_row,
            variable=self.fav_var,
            values=self._fav_names(),
            command=self._load_favorite,
            width=200,
        )
        self.fav_menu.pack(side="left", padx=(0, 6))
        ctk.CTkButton(fav_row, text="Save Current", width=100, command=self._prompt_save).pack(
            side="left", padx=(0, 6)
        )
        ctk.CTkButton(
            fav_row,
            text="Delete",
            width=70,
            fg_color="#8b2635",
            hover_color="#a83244",
            command=self._delete_selected,
        ).pack(side="left")

        # Quick paste row
        paste_row = ctk.CTkFrame(self, fg_color="transparent")
        paste_row.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(paste_row, text="Quick Paste:", width=110, anchor="w").pack(side="left")
        self.paste_entry = ctk.CTkEntry(
            paste_row, placeholder_text="e.g. 45.5856972, 8.9486411 or 47.502, 19.035, 162"
        )
        self.paste_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        ctk.CTkButton(paste_row, text="Parse", width=70, command=self._parse_paste).pack(
            side="left"
        )

        # Lat / Lon / Alt row
        coords_row = ctk.CTkFrame(self, fg_color="transparent")
        coords_row.pack(fill="x", pady=(0, 8))
        ctk.CTkLabel(coords_row, text="Latitude:", width=110, anchor="w").pack(side="left")
        self.lat_entry = ctk.CTkEntry(coords_row, width=110, placeholder_text="45.585")
        self.lat_entry.pack(side="left", padx=(0, 10))
        self.lat_entry.bind("<KeyRelease>", lambda _: self._on_change())

        ctk.CTkLabel(coords_row, text="Longitude:").pack(side="left", padx=(0, 4))
        self.lon_entry = ctk.CTkEntry(coords_row, width=110, placeholder_text="8.949")
        self.lon_entry.pack(side="left", padx=(0, 10))
        self.lon_entry.bind("<KeyRelease>", lambda _: self._on_change())

        ctk.CTkLabel(coords_row, text="Alt (m):").pack(side="left", padx=(0, 4))
        self.alt_entry = ctk.CTkEntry(coords_row, width=80, placeholder_text="optional")
        self.alt_entry.pack(side="left")
        self.alt_entry.bind("<KeyRelease>", lambda _: self._on_change())

        if self._show_radius:
            rad_row = ctk.CTkFrame(self, fg_color="transparent")
            rad_row.pack(fill="x", pady=(0, 4))
            ctk.CTkLabel(rad_row, text="Radius (m):", width=110, anchor="w").pack(side="left")
            self.radius_entry = ctk.CTkEntry(rad_row, width=110)
            self.radius_entry.insert(0, "500")
            self.radius_entry.pack(side="left")
            self.radius_entry.bind("<KeyRelease>", lambda _: self._on_change())

    def _fav_names(self) -> list[str]:
        return ["(None)"] + [f.name for f in self._favorites]

    def refresh_favorites(self, favorites: list[FavoriteLocation]) -> None:
        self._favorites = favorites
        self.fav_menu.configure(values=self._fav_names())

    def _load_favorite(self, name: str) -> None:
        for fav in self._favorites:
            if fav.name == name:
                self._set_fields(fav.latitude, fav.longitude, fav.altitude, fav.radius_meters)
                self._on_change()
                return

    def _set_fields(
        self, lat: float, lon: float, alt: float | None, radius: float = 500.0
    ) -> None:
        self.lat_entry.delete(0, "end")
        self.lat_entry.insert(0, str(lat))
        self.lon_entry.delete(0, "end")
        self.lon_entry.insert(0, str(lon))
        self.alt_entry.delete(0, "end")
        if alt is not None:
            self.alt_entry.insert(0, str(alt))
        if self._show_radius:
            self.radius_entry.delete(0, "end")
            self.radius_entry.insert(0, str(radius))

    def _parse_paste(self) -> None:
        lat, lon, alt = parse_google_maps_coords(self.paste_entry.get())
        self._set_fields(lat, lon, alt)
        self._on_change()

    def _prompt_save(self) -> None:
        lat, lon, alt, radius = self.get_values()
        dialog = ctk.CTkInputDialog(text="Enter a name for this GPS spot:", title="Save GPS Spot")
        name = dialog.get_input()
        if name and name.strip():
            fav = FavoriteLocation(
                name=name.strip(),
                latitude=lat,
                longitude=lon,
                altitude=alt,
                radius_meters=radius,
            )
            self._on_save_favorite(fav)
            self.fav_var.set(fav.name)

    def _delete_selected(self) -> None:
        name = self.fav_var.get()
        if name and name != "(None)":
            self._on_delete_favorite(name)
            self.fav_var.set("(None)")

    def get_values(self) -> tuple[float, float, float | None, float]:
        lat = float(self.lat_entry.get().strip())
        lon = float(self.lon_entry.get().strip())
        alt_txt = self.alt_entry.get().strip()
        alt = float(alt_txt) if alt_txt else None
        radius = float(self.radius_entry.get().strip()) if self._show_radius else 500.0
        return lat, lon, alt, radius
