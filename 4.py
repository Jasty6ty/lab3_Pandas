import os
import time
import numpy as np
import pandas as pd

print("\nЗадача 4")
n = 100
rng = np.random.default_rng(42)

df = pd.DataFrame({
    'id': np.arange(1, n + 1),
    'name': rng.choice(
        [
            'Ivan Petrov',
            'Anna Smirnova',
            'Pavel Ivanov',
            'Maria Sokolova',
            'Elena Petrova',
        ],
        size=n,
    ),
    'age': rng.integers(20, 60, size=n),
    'salary': np.round(rng.uniform(40000, 220000, size=n), 2),
    'department': rng.choice(
        ['IT', 'Sales', 'HR', 'Finance', 'Operations'], size=n
    ),
    'hiredate': pd.date_range('2018-01-01', periods=n, freq='6h'),
    'is_active': rng.choice([True, False], size=n, p=[0.85, 0.15]),
})

csv_path = 'employees.csv'
df.to_csv(csv_path, index=False)


compressions = ['snappy', 'gzip', 'brotli']
parquet_paths = {}

for comp in compressions:
  path = f'employees_{comp}.parquet'
  df.to_parquet(path, compression=comp, index=False)
  parquet_paths[comp] = path


csv_size = os.path.getsize(csv_path)
print(f'CSV: {csv_size:,} байт')

for comp, path in parquet_paths.items():
  pq_size = os.path.getsize(path)
  ratio = (pq_size / csv_size) * 100
  print(f'Parquet ({comp}): {pq_size:,} байт ({ratio:.1f}% от размера CSV)')


t0 = time.perf_counter()
_ = pd.read_csv(csv_path, parse_dates=['hiredate'])
csv_read_ms = (time.perf_counter() - t0) * 1000
print(f'\nВремя чтения CSV: {csv_read_ms:.2f} мс')

for comp, path in parquet_paths.items():
  t0 = time.perf_counter()
  _ = pd.read_parquet(path)
  pq_read_ms = (time.perf_counter() - t0) * 1000
  print(f'Время чтения Parquet ({comp}): {pq_read_ms:.2f} мс')


pruned_cols = ['id', 'name', 'salary']
t0 = time.perf_counter()
df_pruned = pd.read_parquet(parquet_paths['snappy'], columns=pruned_cols)
pruned_ms = (time.perf_counter() - t0) * 1000
print(f'\nColumn pruning {pruned_cols}: {pruned_ms:.2f} мс')
print('Загруженные колонки:', list(df_pruned.columns))


df_restored = pd.read_parquet(parquet_paths['snappy'])
print('\nИсходные dtypes:\n', df.dtypes)
print('\nВосстановленные из Parquet dtypes:\n', df_restored.dtypes)
print('\nТипы полностью совпадают:', df.dtypes.equals(df_restored.dtypes))