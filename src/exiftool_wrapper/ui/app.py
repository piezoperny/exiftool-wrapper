"""Main CustomTkinter application window."""

from __future__ import annotations

import queue
from pathlib import Path
from tkinter import filedialog, messagebox

import customtkinter as ctk

from exiftool_wrapper.constants import (
    APP_NAME,
    APP_VERSION,
    PHOTO_EXTENSIONS,
    VIDEO_EXTENSIONS,
)
from exiftool_wrapper.core.command_builder import build_steps, format_command_preview
from exiftool_wrapper.core.exiftool_locator import find_exiftool
from exiftool_wrapper.core.models import (
    FavoriteLocation,
    MediaScope,
    RunOptions,
    WipeMetadataSpec,
)
from exiftool_wrapper.core.runner import ExifToolRunner
from exiftool_wrapper.core.storage import load_settings, save_settings
from exiftool_wrapper.ui.tasks.custom_args import CustomArgsPanel
from exiftool_wrapper.ui.tasks.dates_from_filename import DatesFromFilenamePanel
from exiftool_wrapper.ui.tasks.gps_fixed import GpsFixedPanel
from exiftool_wrapper.ui.tasks.gps_randomize import GpsRandomizePanel
from exiftool_wrapper.ui.tasks.rename_files import RenameFilesPanel
from exiftool_wrapper.ui.tasks.rotate_images import RotateImagesPanel
from exiftool_wrapper.ui.tasks.set_randomize_date import SetRandomizeDatePanel
from exiftool_wrapper.ui.tasks.wipe_metadata import WipeMetadataPanel


class ExifToolWrapperApp(ctk.CTk):
    def __init__(self) -> None:
        super().__init__()
        self.title(f"{APP_NAME} v{APP_VERSION}")
        self.geometry("1040x760")
        self.minsize(900, 660)

        self._settings = load_settings()
        self._exiftool_path = find_exiftool()
        self._runner = ExifToolRunner()
        self._log_queue: queue.Queue[tuple[str, str]] = queue.Queue()

        self._build_layout()
        self._load_initial_folder()
        self._update_preview()
        self.after(50, self._poll_queue)

    def _build_layout(self) -> None:
        # Top bar: Folder picker + options
        top = ctk.CTkFrame(self)
        top.pack(fill="x", padx=12, pady=(12, 6))

        folder_row = ctk.CTkFrame(top, fg_color="transparent")
        folder_row.pack(fill="x", padx=10, pady=(8, 4))
        ctk.CTkLabel(folder_row, text="Target Folder:", font=ctk.CTkFont(weight="bold")).pack(
            side="left", padx=(0, 8)
        )
        self.folder_entry = ctk.CTkEntry(folder_row, placeholder_text="Select a folder...")
        self.folder_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        self.folder_entry.bind("<KeyRelease>", lambda _: self._on_folder_changed())
        ctk.CTkButton(folder_row, text="Browse...", width=90, command=self._browse_folder).pack(
            side="left"
        )

        opts_row = ctk.CTkFrame(top, fg_color="transparent")
        opts_row.pack(fill="x", padx=10, pady=(2, 8))
        self.keep_backups_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            opts_row,
            text="Keep _original backups",
            variable=self.keep_backups_var,
            command=self._update_preview,
        ).pack(side="left", padx=(0, 16))

        self.subfolders_var = ctk.BooleanVar(value=False)
        ctk.CTkCheckBox(
            opts_row,
            text="Include subfolders (-r)",
            variable=self.subfolders_var,
            command=self._on_folder_changed,
        ).pack(side="left", padx=(0, 16))

        self.count_label = ctk.CTkLabel(opts_row, text="No folder selected", text_color="gray")
        self.count_label.pack(side="right")

        if self._exiftool_path is None:
            banner = ctk.CTkLabel(
                self,
                text="ExifTool binary not found! Place exiftool.exe in vendor/exiftool/ or install exiftool on PATH.",
                fg_color="#8b2635",
                text_color="white",
                corner_radius=6,
                height=30,
            )
            banner.pack(fill="x", padx=12, pady=(0, 6))

        # Middle split: Sidebar + Task Pane
        mid = ctk.CTkFrame(self, fg_color="transparent")
        mid.pack(fill="both", expand=True, padx=12, pady=4)

        sidebar = ctk.CTkFrame(mid, width=220)
        sidebar.pack(side="left", fill="y", padx=(0, 8))
        sidebar.pack_propagate(False)
        ctk.CTkLabel(sidebar, text="Tasks", font=ctk.CTkFont(size=15, weight="bold")).pack(
            anchor="w", padx=12, pady=(10, 6)
        )

        self.task_container = ctk.CTkFrame(mid)
        self.task_container.pack(side="left", fill="both", expand=True)

        self._panels = {
            "Dates from Filename": DatesFromFilenamePanel(
                self.task_container, self._update_preview
            ),
            "Rename Files": RenameFilesPanel(self.task_container, self._update_preview),
            "Set / Randomize Date": SetRandomizeDatePanel(
                self.task_container, self._update_preview
            ),
            "Set Fixed GPS": GpsFixedPanel(
                self.task_container,
                self._settings.favorites,
                self._update_preview,
                self._save_favorite,
                self._delete_favorite,
            ),
            "Randomize GPS": GpsRandomizePanel(
                self.task_container,
                self._settings.favorites,
                self._update_preview,
                self._save_favorite,
                self._delete_favorite,
            ),
            "Rotate Images": RotateImagesPanel(self.task_container, self._update_preview),
            "Wipe All Metadata": WipeMetadataPanel(self.task_container, self._update_preview),
            "Custom ExifTool Args": CustomArgsPanel(self.task_container, self._update_preview),
        }

        self._nav_buttons: dict[str, ctk.CTkButton] = {}
        for name in self._panels:
            btn = ctk.CTkButton(
                sidebar,
                text=name,
                anchor="w",
                fg_color="transparent",
                text_color=("gray10", "gray90"),
                hover_color=("gray80", "gray28"),
                command=lambda n=name: self._select_task(n),
            )
            btn.pack(fill="x", padx=8, pady=2)
            self._nav_buttons[name] = btn

        self._active_task = "Dates from Filename"
        self._select_task(self._active_task)

        # Bottom: Live Command Preview + Run/Cancel + Log Console
        bottom = ctk.CTkFrame(self)
        bottom.pack(fill="x", padx=12, pady=(6, 12))

        prev_hdr = ctk.CTkFrame(bottom, fg_color="transparent")
        prev_hdr.pack(fill="x", padx=10, pady=(8, 2))
        ctk.CTkLabel(
            prev_hdr, text="Live Command Preview", font=ctk.CTkFont(weight="bold")
        ).pack(side="left")
        ctk.CTkButton(prev_hdr, text="Copy", width=60, command=self._copy_preview).pack(
            side="right"
        )

        self.preview_box = ctk.CTkTextbox(bottom, height=64, font=ctk.CTkFont(family="Consolas", size=12))
        self.preview_box.pack(fill="x", padx=10, pady=(0, 6))
        self.preview_box.configure(state="disabled")
        self._update_preview()

        action_row = ctk.CTkFrame(bottom, fg_color="transparent")
        action_row.pack(fill="x", padx=10, pady=(0, 6))
        self.run_btn = ctk.CTkButton(
            action_row, text="Run Task", width=130, command=self._run_task
        )
        self.run_btn.pack(side="left", padx=(0, 8))
        self.cancel_btn = ctk.CTkButton(
            action_row,
            text="Cancel",
            width=90,
            fg_color="#8b2635",
            hover_color="#a83244",
            state="disabled",
            command=self._runner.cancel,
        )
        self.cancel_btn.pack(side="left")
        ctk.CTkButton(action_row, text="Clear Log", width=80, command=self._clear_log).pack(
            side="right"
        )

        self.log_box = ctk.CTkTextbox(bottom, height=130, font=ctk.CTkFont(family="Consolas", size=12))
        self.log_box.pack(fill="x", padx=10, pady=(0, 10))
        self.log_box.configure(state="disabled")

    def _select_task(self, name: str) -> None:
        self._active_task = name
        for k, panel in self._panels.items():
            if k == name:
                panel.pack(fill="both", expand=True, padx=14, pady=14)
                self._nav_buttons[k].configure(fg_color=("gray75", "gray30"))
            else:
                panel.pack_forget()
                self._nav_buttons[k].configure(fg_color="transparent")
        self._update_preview()

    def _load_initial_folder(self) -> None:
        if self._settings.last_folder and Path(self._settings.last_folder).is_dir():
            self.folder_entry.insert(0, self._settings.last_folder)
            self._refresh_counts()

    def _browse_folder(self) -> None:
        chosen = filedialog.askdirectory(title="Select Media Folder")
        if chosen:
            self.folder_entry.delete(0, "end")
            self.folder_entry.insert(0, chosen)
            self._settings.last_folder = chosen
            save_settings(self._settings)
            self._on_folder_changed()

    def _on_folder_changed(self) -> None:
        self._refresh_counts()
        self._update_preview()

    def _refresh_counts(self) -> None:
        folder = Path(self.folder_entry.get().strip())
        if not folder.is_dir():
            self.count_label.configure(text="Folder not found")
            return
        photos = 0
        videos = 0
        p_set = {f".{e}" for e in PHOTO_EXTENSIONS}
        v_set = {f".{e}" for e in VIDEO_EXTENSIONS}
        it = folder.rglob("*") if self.subfolders_var.get() else folder.iterdir()
        try:
            for item in it:
                if item.is_file():
                    suf = item.suffix.lower()
                    if suf in p_set:
                        photos += 1
                    elif suf in v_set:
                        videos += 1
        except OSError:
            pass
        self.count_label.configure(text=f"{photos} photos, {videos} videos found")

    def _current_options(self, scope: MediaScope) -> RunOptions:
        return RunOptions(
            folder=Path(self.folder_entry.get().strip() or "."),
            keep_backups=self.keep_backups_var.get(),
            include_subfolders=self.subfolders_var.get(),
            media_scope=scope,
        )

    def _update_preview(self) -> None:
        if not hasattr(self, "preview_box"):
            return
        panel = self._panels[self._active_task]
        try:
            spec = panel.get_spec()
            opts = self._current_options(panel.get_scope())
            steps = build_steps(spec, opts)
            text = format_command_preview(self._exiftool_path, steps)
        except Exception as exc:
            text = f"# {exc}"
        self.preview_box.configure(state="normal")
        self.preview_box.delete("1.0", "end")
        self.preview_box.insert("1.0", text)
        self.preview_box.configure(state="disabled")

    def _copy_preview(self) -> None:
        self.clipboard_clear()
        self.clipboard_append(self.preview_box.get("1.0", "end").strip())

    def _save_favorite(self, fav: FavoriteLocation) -> None:
        self._settings.favorites = [f for f in self._settings.favorites if f.name != fav.name]
        self._settings.favorites.append(fav)
        save_settings(self._settings)
        self._sync_favorites()

    def _delete_favorite(self, name: str) -> None:
        self._settings.favorites = [f for f in self._settings.favorites if f.name != name]
        save_settings(self._settings)
        self._sync_favorites()

    def _sync_favorites(self) -> None:
        for key in ("Set Fixed GPS", "Randomize GPS"):
            self._panels[key].coords.refresh_favorites(self._settings.favorites)  # type: ignore[attr-defined]

    def _run_task(self) -> None:
        if self._exiftool_path is None:
            messagebox.showerror("ExifTool Missing", "ExifTool executable was not found.")
            return
        folder = Path(self.folder_entry.get().strip())
        if not folder.is_dir():
            messagebox.showerror("Invalid Folder", "Please select a valid target folder.")
            return

        panel = self._panels[self._active_task]
        try:
            spec = panel.get_spec()
            opts = self._current_options(panel.get_scope())
            steps = build_steps(spec, opts)
        except Exception as exc:
            messagebox.showerror("Invalid Input", str(exc))
            return

        if isinstance(spec, WipeMetadataSpec):
            ok = messagebox.askyesno(
                "Confirm Wipe Metadata",
                f"This will permanently strip ALL metadata from files in:\n{folder}\n\nContinue?",
            )
            if not ok:
                return

        self.run_btn.configure(state="disabled")
        self.cancel_btn.configure(state="normal")
        self._runner.run_steps(
            self._exiftool_path,
            steps,
            on_log=lambda line: self._log_queue.put(("log", line)),
            on_done=lambda ok, msg: self._log_queue.put(("done", f"{'OK' if ok else 'ERROR'}: {msg}")),
        )

    def _poll_queue(self) -> None:
        while not self._log_queue.empty():
            kind, msg = self._log_queue.get_nowait()
            self._append_log(msg)
            if kind == "done":
                self.run_btn.configure(state="normal")
                self.cancel_btn.configure(state="disabled")
                self._refresh_counts()
        self.after(50, self._poll_queue)

    def _append_log(self, line: str) -> None:
        self.log_box.configure(state="normal")
        self.log_box.insert("end", line + "\n")
        self.log_box.see("end")
        self.log_box.configure(state="disabled")

    def _clear_log(self) -> None:
        self.log_box.configure(state="normal")
        self.log_box.delete("1.0", "end")
        self.log_box.configure(state="disabled")
