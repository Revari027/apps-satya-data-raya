import platform
import statistics
import time
import numpy as np
import pandas as pd
from .analytics import normalize_scores, calculate_mastery
from .config import FIELDS
from .demo_data import demo_rows


def measure(students, topics):
    results = []
    demo = pd.DataFrame(demo_rows(), columns=FIELDS)
    for size in [540, 10_000, 100_000]:
        frame = demo.iloc[np.arange(size) % len(demo)].reset_index(drop=True)
        frame["evaluation_id"] = [f"B{i}" for i in range(size)]
        times = []
        for _ in range(3):
            start = time.perf_counter()
            calculate_mastery(normalize_scores(frame), students, topics)
            times.append((time.perf_counter() - start) * 1000)
        results.append({"Baris":size, "Ukuran CSV (byte)":len(frame.to_csv(index=False).encode()),
                        **{f"Uji {i+1} (ms)": t for i,t in enumerate(times)},
                        "Median (ms)":statistics.median(times)})
    return pd.DataFrame(results), f"{platform.platform()} · {platform.machine()} · Python {platform.python_version()} · Pandas {pd.__version__}"
