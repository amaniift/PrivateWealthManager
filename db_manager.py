import sqlite3
import os
from datetime import datetime
from kivy.logger import Logger

class DatabaseManager:
    def __init__(self, db_name='wealth_manager_v2.db', schema_path='schema.sql'):
        self.db_name = db_name
        self.schema_path = schema_path
        Logger.info(f"WealthMgr: DatabaseManager init with {db_name}")
        self._initialize_db()

    def _initialize_db(self):
        try:
            # Absolute path check for schema
            if os.path.exists(self.schema_path):
                Logger.info(f"WealthMgr: Loading schema from {self.schema_path}")
                with sqlite3.connect(self.db_name) as conn:
                    with open(self.schema_path, 'r') as f:
                        conn.executescript(f.read())
                    # Ensure settings table exists
                    conn.execute("CREATE TABLE IF NOT EXISTS app_settings (key TEXT PRIMARY KEY, value TEXT)")
                    conn.commit()
            else:
                Logger.warning(f"WealthMgr: Schema path {self.schema_path} NOT FOUND. Skipping executescript.")
                # Still ensure settings table
                with sqlite3.connect(self.db_name) as conn:
                    conn.execute("CREATE TABLE IF NOT EXISTS app_settings (key TEXT PRIMARY KEY, value TEXT)")
                    conn.commit()
            
            self.seed_if_empty()
        except Exception as e:
            Logger.error(f"WealthMgr: Error initializing database: {e}")

    def seed_if_empty(self):
        try:
            # 1. Projects
            res_p = self.execute_query("SELECT COUNT(*) as count FROM capital_projects", fetch=True)
            if res_p and res_p[0]['count'] == 0:
                Logger.info("WealthMgr: Seeding Projects...")
                projects = [
                    ('Home Construction', '70 ft x 21 ft plot build', 5000000.0),
                    ('EV Station Plot', 'EV charging station setup', 1200000.0)
                ]
                for p in projects:
                    self.execute_query("INSERT OR IGNORE INTO capital_projects (project_name, description, budget) VALUES (?, ?, ?)", p)

            # 2. Transactions
            res_t = self.execute_query("SELECT COUNT(*) as count FROM transactions", fetch=True)
            if res_t and res_t[0]['count'] == 0:
                Logger.info("WealthMgr: Seeding Ledger...")
                ledger = [
                    ('2026-04-01', 'Monthly Salary', 250000.0, 'income', 'Direct Deposit'),
                    ('2026-04-02', 'Rent Payment', 45000.0, 'expense', 'Flat 302'),
                    ('2026-04-05', 'Stock Dividend', 12500.0, 'income', 'PFC Dividend'),
                    ('2026-04-07', 'Supermarket', 8200.0, 'expense', 'Monthly Groceries')
                ]
                for t in ledger:
                    self.add_transaction(*t)

            # 3. Equities
            res_q = self.execute_query("SELECT COUNT(*) as count FROM equity_portfolio", fetch=True)
            if res_q and res_q[0]['count'] == 0:
                Logger.info("WealthMgr: Seeding Equities...")
                equities = [('PFC', 420.5, 1000), ('REC', 480.2, 500)]
                for e in equities:
                    self.execute_query("INSERT OR IGNORE INTO equity_portfolio (ticker, avg_buy_price, quantity) VALUES (?, ?, ?)", e)
        except Exception as e:
            Logger.error(f"WealthMgr: Seeding failed: {e}")

    def execute_query(self, query, params=(), fetch=False):
        try:
            with sqlite3.connect(self.db_name) as conn:
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute(query, params)
                if fetch:
                    return [dict(row) for row in cursor.fetchall()]
                conn.commit()
                return cursor.lastrowid
        except Exception as e:
            Logger.error(f"WealthMgr: Query failed: {query} Error: {e}")
            return [] if fetch else None
            
    def get_dashboard_stats(self):
        incomes = self.execute_query("SELECT SUM(amount) as total FROM transactions WHERE tx_type='income'", fetch=True)
        expenses = self.execute_query("SELECT SUM(amount) as total FROM transactions WHERE tx_type='expense'", fetch=True)
        
        income_tot = incomes[0]['total'] if incomes and incomes[0]['total'] else 0.0
        expense_tot = expenses[0]['total'] if expenses and expenses[0]['total'] else 0.0
        
        liquid = income_tot - expense_tot
        
        equities = self.execute_query("SELECT SUM(avg_buy_price * quantity) as total FROM equity_portfolio", fetch=True)
        equity_tot = equities[0]['total'] if equities and equities[0]['total'] else 0.0
        
        # Manual adjustment
        adj_val = self.get_setting('net_worth_adjustment')
        adjustment = float(adj_val) if adj_val else 0.0
        
        return {
            'liquid': liquid,
            'expenses': expense_tot,
            'net_worth': liquid + equity_tot + adjustment,
            'adjustment': adjustment
        }
        
    def get_setting(self, key):
        res = self.execute_query("SELECT value FROM app_settings WHERE key = ?", (key,), fetch=True)
        return res[0]['value'] if res else None

    def set_setting(self, key, value):
        return self.execute_query(
            "INSERT OR REPLACE INTO app_settings (key, value) VALUES (?, ?)",
            (key, str(value))
        )
        
    def add_transaction(self, tx_date, category, amount, tx_type, notes):
        return self.execute_query(
            "INSERT INTO transactions (tx_date, category, amount, tx_type, notes) VALUES (?, ?, ?, ?, ?)",
            (tx_date, category, amount, tx_type, notes)
        )
    
    def update_transaction(self, tx_id, tx_date, category, amount, tx_type, notes):
        return self.execute_query(
            "UPDATE transactions SET tx_date = ?, category = ?, amount = ?, tx_type = ?, notes = ? WHERE id = ?",
            (tx_date, category, amount, tx_type, notes, tx_id)
        )
        
    def delete_transaction(self, tx_id):
        return self.execute_query("DELETE FROM transactions WHERE id = ?", (tx_id,))
    
    def get_transactions(self):
        return self.execute_query("SELECT * FROM transactions ORDER BY tx_date DESC LIMIT 50", fetch=True)
        
    def update_equity(self, ticker, avg_buy_price, quantity):
        return self.execute_query(
            "UPDATE equity_portfolio SET avg_buy_price = ?, quantity = ? WHERE ticker = ?",
            (avg_buy_price, quantity, ticker)
        )

    def get_equities(self):
        return self.execute_query("SELECT * FROM equity_portfolio", fetch=True)

    def add_equity(self, ticker, avg_buy_price, quantity):
        return self.execute_query(
            "INSERT INTO equity_portfolio (ticker, avg_buy_price, quantity) VALUES (?, ?, ?)",
            (ticker, avg_buy_price, quantity)
        )

    def delete_equity(self, ticker):
        return self.execute_query("DELETE FROM equity_portfolio WHERE ticker = ?", (ticker,))

    def get_projects(self):
        return self.execute_query("SELECT * FROM capital_projects", fetch=True)
        
    def add_project_expense(self, project_id, category, amount, notes):
        date_str = datetime.now().strftime("%Y-%m-%d")
        return self.execute_query(
            "INSERT INTO project_expenses (project_id, category, amount, expense_date, notes) VALUES (?, ?, ?, ?, ?)",
            (project_id, category, amount, date_str, notes)
        )

    def get_project_total_spending(self, project_id):
        res = self.execute_query("SELECT SUM(amount) as total FROM project_expenses WHERE project_id = ?", (project_id,), fetch=True)
        return res[0]['total'] if res and res[0]['total'] else 0.0

    def get_project_expenses(self, project_id):
        return self.execute_query("SELECT * FROM project_expenses WHERE project_id = ? ORDER BY expense_date DESC", (project_id,), fetch=True)

    def get_recent_expenses(self, limit=3):
        return self.execute_query(
            "SELECT * FROM transactions WHERE tx_type = 'expense' ORDER BY tx_date DESC LIMIT ?", 
            (limit,), fetch=True
        )

    def add_project(self, name, description, budget):
        return self.execute_query(
            "INSERT INTO capital_projects (project_name, description, budget) VALUES (?, ?, ?)",
            (name, description, budget)
        )

    def update_project(self, project_id, name, description, budget):
        return self.execute_query(
            "UPDATE capital_projects SET project_name = ?, description = ?, budget = ? WHERE id = ?",
            (name, description, budget, project_id)
        )

    def delete_project(self, project_id):
        return self.execute_query("DELETE FROM capital_projects WHERE id = ?", (project_id,))
