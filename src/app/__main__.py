import argparse
import sys
import time
from typing import List, Optional

try:  # когда запускаем как пакет: python -m app
    from .gui import run_gui
    from .loto import LotoConfig, run_loto
except ImportError:  # когда файл запускают напрямую, без пакета
    from gui import run_gui
    from loto import LotoConfig, run_loto



def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        prog="python -m app",
        description="Лото: выводит числа (по умолчанию 1.99) с интервалом, без повторов.",
    )
    parser.add_argument(
        "--cli",
        action="store_true",
        help="Запустить консольный режим вместо окна.",
    )
    defaults = LotoConfig()
    parser.add_argument("--start", type=int, default=defaults.start, help="Начальное число (включительно).")
    parser.add_argument("--end", type=int, default=defaults.end, help="Конечное число (включительно).")
    parser.add_argument(
        "--interval",
        type=float,
        default=defaults.interval_seconds,
        help="Интервал в секундах между числами (по умолчанию 10).",
    )
    parser.add_argument("--seed", type=int, default=None, help="Seed для воспроизводимого порядка.")
    args = parser.parse_args(argv)

    if not args.cli:
        run_gui()
        return 0

    config = LotoConfig(
        start=args.start,
        end=args.end,
        interval_seconds=args.interval,
        seed=args.seed,
    )

    total = config.end - config.start + 1
    print(f"Старт. Чисел в игре: {total}. Интервал: {config.interval_seconds} сек.")
    print("Нажмите Ctrl+C для остановки.\n")

    try:
        for idx, number in enumerate(run_loto(config), start=1):
            now = time.strftime("%H:%M:%S")
            print(f"[{now}] {idx}/{total}: {number}", flush=True)
    except KeyboardInterrupt:
        print("\nОстановлено пользователем.")
        return 130

    print("\nВсе числа показаны. Игра завершена.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))

