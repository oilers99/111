from __future__ import annotations

import tkinter as tk
from dataclasses import dataclass
from tkinter import messagebox, ttk
from typing import List, Optional

try:  # попытка относительного импорта, когда запускаем как пакет
    from .loto import LotoConfig, generate_sequence
except ImportError:  # fallback, если файл запускают напрямую
    from loto import LotoConfig, generate_sequence


@dataclass
class _State:
    running: bool = False
    paused: bool = False
    after_id: Optional[str] = None
    sequence: List[int] = None  # type: ignore[assignment]
    index: int = 0


class LotoWindow(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Лото 1–99")
        self.minsize(520, 360)

        self.state = _State(sequence=[], index=0)

        self._build_ui()
        self._set_status("Готово. Нажмите «Старт».")

    def _build_ui(self) -> None:
        root = ttk.Frame(self, padding=16)
        root.pack(fill=tk.BOTH, expand=True)

        top = ttk.Frame(root)
        top.pack(fill=tk.X)

        ttk.Label(top, text="Диапазон:").pack(side=tk.LEFT)
        self.start_var = tk.IntVar(value=LotoConfig().start)
        self.end_var = tk.IntVar(value=LotoConfig().end)
        self.interval_var = tk.DoubleVar(value=LotoConfig().interval_seconds)

        self.start_spin = ttk.Spinbox(top, from_=1, to=999, textvariable=self.start_var, width=6)
        self.start_spin.pack(side=tk.LEFT, padx=(8, 4))
        ttk.Label(top, text="…").pack(side=tk.LEFT)
        self.end_spin = ttk.Spinbox(top, from_=1, to=999, textvariable=self.end_var, width=6)
        self.end_spin.pack(side=tk.LEFT, padx=(4, 12))

        ttk.Label(top, text="Интервал (сек):").pack(side=tk.LEFT)
        self.interval_entry = ttk.Entry(top, textvariable=self.interval_var, width=8)
        self.interval_entry.pack(side=tk.LEFT, padx=(8, 0))

        center = ttk.Frame(root)
        center.pack(fill=tk.BOTH, expand=True, pady=(16, 8))

        self.number_var = tk.StringVar(value="—")
        self.number_label = ttk.Label(
            center,
            textvariable=self.number_var,
            anchor="center",
            font=("Segoe UI", 64, "bold"),
        )
        self.number_label.pack(fill=tk.X)

        bottom = ttk.Frame(root)
        bottom.pack(fill=tk.BOTH, expand=True)

        left = ttk.Frame(bottom)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        ttk.Label(left, text="Выпавшие числа:").pack(anchor="w")
        self.listbox = tk.Listbox(left, height=8)
        self.listbox.pack(fill=tk.BOTH, expand=True, pady=(6, 0))

        right = ttk.Frame(bottom)
        right.pack(side=tk.RIGHT, fill=tk.Y, padx=(12, 0))

        self.start_btn = ttk.Button(right, text="Старт", command=self.on_start)
        self.start_btn.pack(fill=tk.X)

        self.pause_btn = ttk.Button(right, text="Пауза", command=self.on_pause, state=tk.DISABLED)
        self.pause_btn.pack(fill=tk.X, pady=8)

        self.stop_btn = ttk.Button(right, text="Стоп", command=self.on_stop, state=tk.DISABLED)
        self.stop_btn.pack(fill=tk.X)

        self.status_var = tk.StringVar(value="")
        ttk.Label(root, textvariable=self.status_var, foreground="#555").pack(anchor="w", pady=(10, 0))

        self.protocol("WM_DELETE_WINDOW", self.on_close)

    def _set_status(self, text: str) -> None:
        self.status_var.set(text)

    def _validate_config(self) -> Optional[LotoConfig]:
        try:
            start = int(self.start_var.get())
            end = int(self.end_var.get())
            interval = float(self.interval_var.get())
        except Exception:
            messagebox.showerror("Ошибка", "Проверьте значения диапазона и интервала.")
            return None

        if start > end:
            messagebox.showerror("Ошибка", "Начало диапазона должно быть меньше или равно концу.")
            return None
        if interval < 0:
            messagebox.showerror("Ошибка", "Интервал не может быть отрицательным.")
            return None

        return LotoConfig(start=start, end=end, interval_seconds=interval)

    def _schedule_next(self) -> None:
        if not self.state.running or self.state.paused:
            return

        if self.state.index >= len(self.state.sequence):
            self._finish()
            return

        n = self.state.sequence[self.state.index]
        self.state.index += 1

        self.number_var.set(str(n))
        self.listbox.insert(tk.END, str(n))
        self.listbox.see(tk.END)

        total = len(self.state.sequence)
        self._set_status(f"{self.state.index}/{total}")

        if self.state.index >= total:
            self._finish()
            return

        ms = int(self._current_interval_seconds() * 1000)
        self.state.after_id = self.after(ms, self._schedule_next)

    def _current_interval_seconds(self) -> float:
        try:
            return float(self.interval_var.get())
        except Exception:
            return LotoConfig().interval_seconds

    def _finish(self) -> None:
        self._cancel_timer()
        self.state.running = False
        self.state.paused = False
        self.pause_btn.configure(text="Пауза", state=tk.DISABLED)
        self.stop_btn.configure(state=tk.DISABLED)
        self.start_btn.configure(state=tk.NORMAL)
        self._set_status("Все числа показаны. Готово.")

    def _cancel_timer(self) -> None:
        if self.state.after_id is not None:
            try:
                self.after_cancel(self.state.after_id)
            except Exception:
                pass
        self.state.after_id = None

    def on_start(self) -> None:
        if self.state.running and self.state.paused:
            # resume
            self.state.paused = False
            self.pause_btn.configure(text="Пауза")
            self._set_status("Продолжаем…")
            self._schedule_next()
            return

        if self.state.running:
            return

        config = self._validate_config()
        if config is None:
            return

        self.listbox.delete(0, tk.END)
        self.number_var.set("—")

        self.state.sequence = generate_sequence(config.start, config.end, config.seed)
        self.state.index = 0
        self.state.running = True
        self.state.paused = False

        self.start_btn.configure(state=tk.DISABLED)
        self.pause_btn.configure(state=tk.NORMAL, text="Пауза")
        self.stop_btn.configure(state=tk.NORMAL)

        self._set_status("Старт…")
        self._schedule_next()

    def on_pause(self) -> None:
        if not self.state.running:
            return
        if self.state.paused:
            # resume via Start button for clarity
            self.on_start()
            return

        self.state.paused = True
        self._cancel_timer()
        self.pause_btn.configure(text="Продолжить")
        self.start_btn.configure(state=tk.NORMAL)
        self._set_status("Пауза.")

    def on_stop(self) -> None:
        if not self.state.running and not self.state.paused:
            return
        self._cancel_timer()
        self.state.running = False
        self.state.paused = False
        self.state.sequence = []
        self.state.index = 0
        self.number_var.set("—")
        self.listbox.delete(0, tk.END)

        self.start_btn.configure(state=tk.NORMAL)
        self.pause_btn.configure(state=tk.DISABLED, text="Пауза")
        self.stop_btn.configure(state=tk.DISABLED)
        self._set_status("Остановлено. Нажмите «Старт».")

    def on_close(self) -> None:
        self._cancel_timer()
        self.destroy()


def run_gui() -> None:
    app = LotoWindow()
    app.mainloop()

