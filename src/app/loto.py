from __future__ import annotations

import random
import time
from dataclasses import dataclass
from typing import Iterable, List, Optional


@dataclass(frozen=True)
class LotoConfig:
    start: int = 1
    end: int = 99
    interval_seconds: float = 10.0
    seed: Optional[int] = None


def generate_sequence(start: int, end: int, seed: Optional[int] = None) -> List[int]:
    if start > end:
        raise ValueError("start must be <= end")
    rng = random.Random(seed)
    numbers = list(range(start, end + 1))
    rng.shuffle(numbers)
    return numbers


def run_loto(config: LotoConfig) -> Iterable[int]:
    """
    Yields numbers one-by-one with pauses. Numbers never repeat within a run.
    """
    seq = generate_sequence(config.start, config.end, config.seed)
    for i, n in enumerate(seq, start=1):
        yield n
        if i != len(seq):
            time.sleep(config.interval_seconds)

