"""Background ExifTool subprocess runner with streaming logs and cancellation."""

from __future__ import annotations

import os
import subprocess
import threading
from pathlib import Path
from typing import Callable

from exiftool_wrapper.core.models import ExecutionStep


class ExifToolRunner:
    """Runs a sequence of ExecutionSteps in a background thread."""

    def __init__(self) -> None:
        self._proc: subprocess.Popen[str] | None = None
        self._cancelled = False
        self._lock = threading.Lock()

    @property
    def is_running(self) -> bool:
        with self._lock:
            return self._proc is not None and self._proc.poll() is None

    def cancel(self) -> None:
        with self._lock:
            self._cancelled = True
            proc = self._proc
        if proc and proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=3)
            except subprocess.TimeoutExpired:
                proc.kill()

    def run_steps(
        self,
        exiftool_path: Path,
        steps: list[ExecutionStep],
        on_log: Callable[[str], None],
        on_done: Callable[[bool, str], None],
    ) -> threading.Thread:
        self._cancelled = False
        thread = threading.Thread(
            target=self._worker,
            args=(exiftool_path, steps, on_log, on_done),
            daemon=True,
        )
        thread.start()
        return thread

    def _worker(
        self,
        exiftool_path: Path,
        steps: list[ExecutionStep],
        on_log: Callable[[str], None],
        on_done: Callable[[bool, str], None],
    ) -> None:
        creationflags = subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0
        try:
            for idx, step in enumerate(steps, start=1):
                if self._cancelled:
                    on_done(False, "Cancelled by user.")
                    return

                on_log(f"=== [{idx}/{len(steps)}] {step.label} ===")
                cmd = [str(exiftool_path), *step.args]
                proc = subprocess.Popen(
                    cmd,
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    bufsize=1,
                    creationflags=creationflags,
                )
                with self._lock:
                    self._proc = proc

                assert proc.stdout is not None
                for line in proc.stdout:
                    on_log(line.rstrip("\r\n"))

                rc = proc.wait()
                with self._lock:
                    self._proc = None

                if self._cancelled:
                    on_done(False, "Cancelled by user.")
                    return
                if rc != 0:
                    on_done(False, f"Step '{step.label}' exited with code {rc}.")
                    return

            on_done(True, "All steps completed successfully.")
        except Exception as exc:
            on_done(False, f"Execution error: {exc}")
