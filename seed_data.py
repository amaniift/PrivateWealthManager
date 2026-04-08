import sqlite3
from datetime import datetime
import os

db_path = 'wealth_manager.db'
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print(f"Seeding database at {os.path.abspath(db_path)}...")

# Initialize DB if needed
if os.path.exists('schema.sql'):
    with open('schema.sql', 'r') as f:
        cursor.executescript(f.read())
else:
    print("Warning: schema.sql not found!")

# 1. Ensure Projects Exist
projects = [
    ('Home Construction', '70 ft x 21 ft plot build', 5000000.0),
    ('EV Station Plot', 'EV charging station setup', 1200000.0)
]
cursor.executemany("INSERT OR IGNORE INTO capital_projects (project_name, description, budget) VALUES (?, ?, ?)", projects)

# 2. Clean old samples (optional)
cursor.execute("DELETE FROM transactions")
cursor.execute("DELETE FROM project_expenses")

# 3. Add Ledger Entries (4)
ledger = [
    ('2026-04-01', 'Monthly Salary', 250000.0, 'income', 'Direct Deposit'),
    ('2026-04-02', 'Rent Payment', 45000.0, 'expense', 'Flat 302'),
    ('2026-04-05', 'Stock Dividend', 12500.0, 'income', 'PFC Dividend'),
    ('2026-04-07', 'Supermarket', 8200.0, 'expense', 'Monthly Groceries')
]
cursor.executemany("INSERT INTO transactions (tx_date, category, amount, tx_type, notes) VALUES (?, ?, ?, ?, ?)", ledger)

# 4. Add Project Expenses (2)
cursor.execute("SELECT id FROM capital_projects WHERE project_name = 'Home Construction'")
row = cursor.fetchone()
if row:
    home_id = row[0]
    project_expenses = [
        (home_id, 'Cement & Steel', 120000.0, '2026-04-03', 'Batch 1 delivery'),
        (home_id, 'Labor Advance', 25000.0, '2026-04-06', 'April Work')
    ]
    cursor.executemany("INSERT INTO project_expenses (project_id, category, amount, expense_date, notes) VALUES (?, ?, ?, ?, ?)", project_expenses)

# 5. Add Equities (2)
equities = [
    ('PFC', 420.5, 1000),
    ('REC', 480.2, 500)
]
cursor.execute("DELETE FROM equity_portfolio")
cursor.executemany("INSERT INTO equity_portfolio (ticker, avg_buy_price, quantity) VALUES (?, ?, ?)", equities)

conn.commit()
conn.close()
print("✅ Seed data injected successfully! 8 sample entries added.")
