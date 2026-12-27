from data_loader import load_data
from relationships import build_relationships

tables = load_data()

model = build_relationships(tables)

for name, df in model.items():
    print(f"\nTable: {name}")
    print("Rows:", len(df))
    print("Columns Count:", len(df.columns))
    print("Column Names:", df.columns.tolist())
    print("-" * 100)