import os
import time
import numpy as np
import pandas as pd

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

df_dept = df.groupby('department', as_index=False).agg(
    emp_count=('id', 'count'),
    avg_salary=('salary', 'mean'),
    avg_age=('age', 'mean'),
)

h5_fixed_path = 'employees_fixed.h5'
t0 = time.perf_counter()
with pd.HDFStore(h5_fixed_path, mode='w') as store:
  store.put('employees', df, format='fixed')
  store.put('dept_summary', df_dept, format='fixed')
h5_fixed_write_ms = (time.perf_counter() - t0) * 1000


t0 = time.perf_counter()
df_only_dept = pd.read_hdf(h5_fixed_path, key='dept_summary')
h5_fixed_read_ms = (time.perf_counter() - t0) * 1000
print(df_only_dept)


h5_table_path = 'lab_table.h5'
t0 = time.perf_counter()
with pd.HDFStore(h5_table_path, mode='w') as store:
  store.put(
      'employees',
      df,
      format='table',
      data_columns=['department', 'salary', 'age'],
  )
  store.put('dept_summary', df_dept, format='table')
h5_table_write_ms = (time.perf_counter() - t0) * 1000

t0 = time.perf_counter()
_ = pd.read_hdf(h5_table_path, key='employees')
h5_table_read_ms = (time.perf_counter() - t0) * 1000


df_filtered = pd.read_hdf(
    h5_table_path,
    key='employees',
    where="department == 'IT' & salary > 180000",
)
print(f'Найдено строк по where-запросу: {len(df_filtered)}')

csv_path = 'employees.csv'
t0 = time.perf_counter()
df.to_csv(csv_path, index=False)
csv_write_ms = (time.perf_counter() - t0) * 1000

t0 = time.perf_counter()
_ = pd.read_csv(csv_path, parse_dates=['hiredate'])
csv_read_ms = (time.perf_counter() - t0) * 1000

print(f'CSV:          {os.path.getsize(csv_path):,} байт')
print(f'HDF5 fixed:   {os.path.getsize(h5_fixed_path):,} байт')
print(f'HDF5 table:   {os.path.getsize(h5_table_path):,} байт')


