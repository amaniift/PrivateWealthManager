-- schema.sql
CREATE TABLE IF NOT EXISTS transactions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    tx_date DATE NOT NULL,
    category TEXT NOT NULL,
    amount REAL NOT NULL,
    tx_type TEXT NOT NULL CHECK(tx_type IN ('income', 'expense')),
    notes TEXT
);

CREATE TABLE IF NOT EXISTS equity_portfolio (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    ticker TEXT NOT NULL UNIQUE,
    avg_buy_price REAL NOT NULL,
    quantity INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS capital_projects (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_name TEXT NOT NULL UNIQUE,
    description TEXT,
    budget REAL
);

CREATE TABLE IF NOT EXISTS project_expenses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    project_id INTEGER NOT NULL,
    category TEXT NOT NULL,
    amount REAL NOT NULL,
    expense_date DATE NOT NULL,
    notes TEXT,
    FOREIGN KEY(project_id) REFERENCES capital_projects(id)
);

-- schema.sql finished
