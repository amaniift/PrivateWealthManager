# Technical Architecture - Private Wealth Manager

## 🏗️ Technology Stack
- **Language**: Python 3.x
- **UI Framework**: Kivy 2.1.0+ & KivyMD 1.1.0+ (Material Design for Python)
- **Database Engine**: SQLite3
- **Platform Strategy**: Android (cross-compiled via Buildozer/python-for-android)
- **Version Control**: Git & GitHub

---

## 📂 Codebase Structure
The project follows a modular, separation-of-concerns pattern:

| File | Purpose | Key Components |
| :--- | :--- | :--- |
| `main.py` | Application entry point and UI layout. | `WealthManagerApp`, `KV` string definitions. |
| `views.py` | UI logic, event handlers, and screen classes. | `DashboardScreen`, `LedgerScreen`, `ProjectsScreen`. |
| `db_manager.py` | Data access layer (DAL). | `DatabaseManager` class (CRUD & complex queries). |
| `schema.sql` | Database definition. | Table structures and constraints. |
| `seed_data.py` | Utilities for sample data injection. | `seed_sample_entries()`. |

---

## 🗄️ Database Schema Details
The application uses a relational SQLite structure to manage financial state.

### 1. `ledger` Table
Stores all categorical income and expense transactions.
- `id`: INTEGER PRIMARY KEY
- `tx_date`: TEXT (ISO 8601 format)
- `category`: TEXT (User-defined tags)
- `amount`: REAL
- `tx_type`: TEXT ('income' or 'expense')
- `notes`: TEXT (Optional details)

### 2. `capital_projects` Table
Tracks long-term investment projects.
- `project_name`: TEXT PRIMARY KEY
- `description`: TEXT
- `budget`: REAL

### 3. `project_spending` Table
Linking table for granular spending within a project.
- `project_id`: INTEGER (FK)
- `category`: TEXT
- `amount`: REAL
- `notes`: TEXT

---

## 🧩 Architectural Patterns

### Global Database Manager
The `DatabaseManager` is instantiated once in `views.py` and utilized across all screen classes. This ensures a consistent connection state and thread-safe access (within Python's SQLite wrapper).

### Kivy Factory Registration
Screen classes are defined in `views.py` and registered with the `Factory` to allow them to be instantiated dynamically within the `KV` language string in `main.py`. This maintains a clean boundary between UI definition and implementation logic.

---

## ⚙️ Key Logic Implementations

### Recent Spends Algorithm
The dashboard fetches a rolling window of the latest 3 transactions using a specialized query:
```sql
SELECT tx_date, category, amount FROM ledger 
WHERE tx_type = 'expense' 
ORDER BY tx_date DESC LIMIT 3
```

### Budget Consumption Logic
Project progress is calculated in real-time within `views.py`:
1. Fetch total project budget.
2. Query sum of all related `project_spending` entries.
3. Calculate percentage: `(total_spent / budget) * 100`.
4. Apply Material Design colors:
    - `< 80%`: Green `[0, 0.7, 0, 1]`
    - `80-95%`: Yellow/Amber `[0.8, 0.6, 0, 1]`
    - `> 95%`: Red `[0.8, 0, 0, 1]`

---

## 📱 Platform Integration
The application utilizes **Kivy's ScreenManager** for Android-native view transitions. It is packaged into an `.apk` using **Buildozer**, which bundles the Python interpreter and required libraries into a standalone Android binary.
