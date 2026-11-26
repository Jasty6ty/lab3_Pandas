import os
import time
import numpy as np
import pandas as pd

df_src = pd.read_csv("employees.csv")

targets = [
    ("CSV", "employees.csv", lambda d, p: d.to_csv(p, index=False), lambda p: pd.read_csv(p)),
    (
        "Parquet (snappy)",
        "employees_snappy.parquet",
        lambda d, p: d.to_parquet(p, engine="pyarrow", compression="snappy", index=False),
        lambda p: pd.read_parquet(p, engine="pyarrow"),
    ),
    (
        "Parquet (gzip)",
        "employees_gzip.parquet",
        lambda d, p: d.to_parquet(p, engine="pyarrow", compression="gzip", index=False),
        lambda p: pd.read_parquet(p, engine="pyarrow"),
    ),
    (
        "Parquet (brotli)",
        "employees_brotli.parquet",
        lambda d, p: d.to_parquet(p, engine="pyarrow", compression="brotli", index=False),
        lambda p: pd.read_parquet(p, engine="pyarrow"),
    ),
]

runs = 3
metrics = []

for fmt_name, path, writer, reader in targets:
    write_times = []
    read_times = []

    for _ in range(runs):
        t0 = time.perf_counter()
        writer(df_src, path)
        write_times.append((time.perf_counter() - t0) * 1000)

        t0 = time.perf_counter()
        _ = reader(path)
        read_times.append((time.perf_counter() - t0) * 1000)

    metrics.append({
        "format": fmt_name,
        "file_size_bytes": os.path.getsize(path),
        "write_ms": round(float(np.median(write_times)), 2),
        "read_ms": round(float(np.median(read_times)), 2),
    })

report_df = pd.DataFrame(metrics)
print("\nИтоговый отчёт:")
print(report_df.to_string(index=False))