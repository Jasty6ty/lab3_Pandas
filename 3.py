import numpy as np
import pandas as pd
import os
import time
import json

print("\nЗадача 1")
n = 15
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
    'hiredate': pd.date_range('2018-01-01', periods=n, freq='6h').strftime(
        '%Y-%m-%d'
    ),
    'is_active': rng.choice([True, False], size=n, p=[0.85, 0.15]),
})

print(df)

print("\nЗадача 2")
file_with_idx = 'lab3_index.csv'
file_no_idx = 'lab3.csv'

df.to_csv(file_with_idx)
df.to_csv(file_no_idx, index=False)


df_read = pd.read_csv(file_no_idx)
print('Типы данных при обычном чтении:')
print(df_read.dtypes)

size_with_idx = os.path.getsize(file_with_idx)
size_no_idx = os.path.getsize(file_no_idx)
diff = size_with_idx - size_no_idx
pct = (diff / size_with_idx) * 100

print(f'\nРазмер с индексом: {size_with_idx} байт')
print(f'Размер без индекса: {size_no_idx} байт')
print(f'Экономия без индекса: {diff} байт ({pct:.2f}%)')


t0 = time.perf_counter()
_ = pd.read_csv(file_no_idx)
t_default = (time.perf_counter() - t0) * 1000

t0 = time.perf_counter()
df_opt = pd.read_csv(
    file_no_idx,
    usecols=['id', 'name', 'salary', 'department', 'hiredate', 'is_active'],
    dtype={
        'id': 'int32',
        'name': 'string',
        'salary': 'float32',
        'department': 'category',
        'is_active': 'bool',
    },
    parse_dates=['hiredate'],
)
t_opt = (time.perf_counter() - t0) * 1000

print(f'\nОбычное чтение: {t_default:.2f} мс')
print(f'С usecols + dtype + parse_dates: {t_opt:.2f} мс')
print('\nТипы данных после оптимизации:')
print(df_opt.dtypes)

print("\nЗадача 3")
df_json = pd.DataFrame([
    {
        'id': 1,
        'name': 'Ivan Petrov',
        'department': 'IT',
        'skills': ['Python', 'SQL', 'Docker'],
        'location': {'city': 'Moscow', 'office': 'North'},
    },
    {
        'id': 2,
        'name': 'Anna Smirnova',
        'department': 'Analytics',
        'skills': ['Pandas', 'SQL', 'Tableau'],
        'location': {'city': 'Saint Petersburg', 'office': 'Center'},
    },
    {
        'id': 3,
        'name': 'Pavel Ivanov',
        'department': 'IT',
        'skills': ['Kotlin', 'Flutter', 'Git'],
        'location': {'city': 'Kazan', 'office': 'South'},
    },
])

orientations = ['records', 'columns', 'index', 'split']
for orient in orientations:
  df_json.to_json(f'lab_{orient}.json', orient=orient, indent=2)

for orient in orientations:
  f_name = f'lab_{orient}.json'
  print(f'{f_name}: {os.path.getsize(f_name)} байт')
  with open(f_name, encoding='utf-8') as f:
    print(f.read())

with open('lab_records.json', encoding='utf-8') as f:
  raw_records = json.load(f)

df_norm = pd.json_normalize(raw_records)
print(df_norm.to_string(index=False))

df_exploded = df_norm.explode('skills', ignore_index=True)
print(df_exploded.to_string(index=False))

