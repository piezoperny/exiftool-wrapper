"""Task 3: Set or Randomize CreateDate."""

from __future__ import annotations

from datetime import date
from typing import Callable

import customtkinter as ctk

from exiftool_wrapper.core.models import MediaScope, SetRandomizeDateSpec
from exiftool_wrapper.ui.components import MediaScopeSelector


class SetRandomizeDatePanel(ctk.CTkFrame):
    def __init__(self, master: ctk.CTkBaseClass, on_change: Callable[[], None]) -> None:
        super().__init__(master, fg_color="transparent")
        self._on_change = on_change

        self.scope_sel = MediaScopeSelector(self, on_change=on_change, default=MediaScope.BOTH)
        self.scope_sel.pack(anchor="w", pady=(0, 10))

        self.mode_var = ctk.StringVar(value="fixed")
        modes = [
            ("Set Fixed Date & Time", "fixed"),
            ("Randomize Offset (Shift Existing Date)", "random_offset"),
            ("Randomize Minutes & Seconds on Fixed Date + Hour", "random_time_on_date"),
        ]
        for label, val in modes:
            ctk.CTkRadioButton(
                self,
                text=label,
                variable=self.mode_var,
                value=val,
                command=self._mode_changed,
            ).pack(anchor="w", pady=2)

        self.sub_frame = ctk.CTkFrame(self)
        self.sub_frame.pack(fill="x", pady=(10, 0))

        today = date.today().strftime("%Y:%m:%d")
        # Fixed widgets
        self.date_entry = ctk.CTkEntry(self.sub_frame, width=120)
        self.date_entry.insert(0, today)
        self.date_entry.bind("<KeyRelease>", lambda _: on_change())

        self.time_entry = ctk.CTkEntry(self.sub_frame, width=100)
        self.time_entry.insert(0, "00:00:00")
        self.time_entry.bind("<KeyRelease>", lambda _: on_change())

        self.all_dates_var = ctk.BooleanVar(value=False)

        # Random offset widgets
        self.dir_var = ctk.StringVar(value="+")
        self.days_entry = ctk.CTkEntry(self.sub_frame, width=60)
        self.days_entry.insert(0, "365")
        self.hours_entry = ctk.CTkEntry(self.sub_frame, width=60)
        self.hours_entry.insert(0, "24")
        self.mins_entry = ctk.CTkEntry(self.sub_frame, width=60)
        self.mins_entry.insert(0, "60")
        self.secs_entry = ctk.CTkEntry(self.sub_frame, width=60)
        self.secs_entry.insert(0, "60")

        # Random time on date widgets
        self.hour_entry = ctk.CTkEntry(self.sub_frame, width=60)
        self.hour_entry.insert(0, "18")

        self._render_sub_frame()

    def _mode_changed(self) -> None:
        self._render_sub_frame()
        self._on_change()

    def _render_sub_frame(self) -> None:
        for w in self.sub_frame.winfo_children():
            w.pack_forget()

        mode = self.mode_var.get()
        row = ctk.CTkFrame(self.sub_frame, fg_color="transparent")
        row.pack(fill="x", padx=10, pady=10)

        if mode == "fixed":
            ctk.CTkLabel(row, text="Date (YYYY:MM:DD):").pack(side="left", padx=(0, 4))
            self.date_entry.pack(in_=row, side="left", padx=(0, 10))
            ctk.CTkLabel(row, text="Time (HH:MM:SS):").pack(side="left", padx=(0, 4))
            self.time_entry.pack(in_=row, side="left", padx=(0, 10))
            ctk.CTkCheckBox(
                self.sub_frame,
                text="Apply to AllDates instead of CreateDate only",
                variable=self.all_dates_var,
                command=self._on_change,
            ).pack(anchor="w", padx=10, pady=(0, 8))
        elif mode == "random_offset":
            ctk.CTkLabel(row, text="Direction:").pack(side="left", padx=(0, 4))
            ctk.CTkOptionMenu(
                row,
                variable=self.dir_var,
                values=["+", "-"],
                width=60,
                command=lambda _: self._on_change(),
            ).pack(side="left", padx=(0, 10))
            for lbl, ent in [
                ("Max Days:", self.days_entry),
                ("Hrs:", self.hours_entry),
                ("Min:", self.mins_entry),
                ("Sec:", self.secs_entry),
            ]:
                ctk.CTkLabel(row, text=lbl).pack(side="left", padx=(0, 4))
                ent.pack(in_=row, side="left", padx=(0, 8))
        else:
            ctk.CTkLabel(row, text="Date (YYYY:MM:DD):").pack(side="left", padx=(0, 4))
            self.date_entry.pack(in_=row, side="left", padx=(0, 10))
            ctk.CTkLabel(row, text="Hour (00-23):").pack(side="left", padx=(0, 4))
            self.hour_entry.pack(in_=row, side="left")

    def get_scope(self) -> MediaScope:
        return self.scope_sel.get_scope()

    def get_spec(self) -> SetRandomizeDateSpec:
        mode = self.mode_var.get()
        if mode == "fixed":
            return SetRandomizeDateSpec(
                mode="fixed",
                date_str=self.date_entry.get().strip(),
                time_str=self.time_entry.get().strip(),
                apply_all_dates=self.all_dates_var.get(),
            )
        if mode == "random_offset":
            return SetRandomizeDateSpec(
                mode="random_offset",
                max_days=int(self.days_entry.get().strip()),
                max_hours=int(self.hours_entry.get().strip()),
                max_minutes=int(self.mins_entry.get().strip()),
                max_seconds=int(self.secs_entry.get().strip()),
                direction="+" if self.dir_var.get() == "+" else "-",
            )
        return SetRandomizeDateSpec(
            mode="random_time_on_date",
            date_str=self.date_entry.get().strip(),
            hour=int(self.hour_entry.get().strip()),
        )
