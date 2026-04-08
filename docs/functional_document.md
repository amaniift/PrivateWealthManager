# Functional Specification - Private Wealth Manager

## Executive Summary
The **Private Wealth Manager** is a premium, offline-only Android application designed for individuals who require high-security, high-fidelity tracking of their financial ecosystem. Unlike cloud-dependent apps, it operates entirely on the local device using SQLite, ensuring total data privacy and offline accessibility.

---

## 🚀 Key Functional Modules

### 1. Dynamic Financial Dashboard
The command center of the application, providing real-time visibility into the user's financial health.
- **Net Worth Tracking**: Aggregated view of all assets and liabilities.
- **Liquid Budgeting**: Immediate visibility into available cash-on-hand.
- **Recent Spends**: A rolling view of the last 3 expense entries for immediate financial awareness.
- **Premium Aesthetics**: Using Material Design 3 cards with soft elevations and modern typography.

### 2. Daily Ledger (Transaction History)
A robust transaction engine for recording income and expenses.
- **Categorization**: Grouping spends by type (e.g., Food, Transport, Rent).
- **Interactive History**: A scrollable list of all activities with custom icons representing income vs. expense directions.
- **Deletion Workflow**: Safe, dialog-based confirmation for record management.

### 3. Capital Projects Manager
Advanced tracking for large-scale investments (e.g., infrastructure, construction).
- **Budget Monitoring**: Visual progress bars (Green/Amber/Red) indicating how much of a project's budget has been consumed.
- **Granular Spending**: Ability to add specific expenses (Cement, Labor, Material) directly to a project.
- **Card-Based UI**: Individual cards for each project showing description, spent vs. budget delta, and percentage consumed.

### 4. Equity Tracking (Phase 2)
Dedicated module for monitoring specialized equity portfolios (e.g., REC, PFC).
- **Projected Feature**: Automated calculation of profit/loss and total portfolio value based on latest market data.

---

## 🎨 UI/UX Design Philosophy
- **Responsive Architecture**: Fluid layouts that adapt to various Android screen sizes via `MDScrollView`.
- **Intuitive Navigation**: A persistent bottom navigation bar for seamless switching between core modules.
- **Feedback Loops**: Real-time card updates when transactions or project expenses are recorded.
- **Micro-Animations**: MDCard ripple effects and smooth tab transitions for a premium feel.

---

## 🛡️ Privacy & Security
- **Local-Only Data**: Data never leaves the device.
- **Zero Cloud Footprint**: No accounts, no API dependencies, no tracking.
- **SQLite Persistence**: Industrial-grade data storage on the local filesystem.


---

## 📊 Data Flow Diagram

```mermaid
graph TD
    User[(User Interactive)] --> |Add Transaction| Ledger[Ledger Engine]
    Ledger --> |Update Stats| DB[(SQLite Database)]
    DB --> |Fetch Recent| Dash[Dashboard UI]
    User --> |Add Project| Projects[Projects Logic]
    Projects --> |Update Progress| DB
    DB --> |Fetch Progress| ProjectUI[Project Card View]
```
