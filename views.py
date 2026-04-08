from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivy.properties import StringProperty
from kivy.factory import Factory
from db_manager import DatabaseManager

db = DatabaseManager()

class DashboardScreen(MDScreen):
    net_worth = StringProperty("₹ 0.00")
    liquid_budget = StringProperty("₹ 0.00")
    monthly_expenses = StringProperty("₹ 0.00")

    def on_enter(self, *args):
        self.load_data()

    def load_data(self):
        stats = db.get_dashboard_stats()
        self.net_worth = f"₹ {stats['net_worth']:,.2f}"
        self.liquid_budget = f"₹ {stats['liquid']:,.2f}"
        self.monthly_expenses = f"₹ {stats['expenses']:,.2f}"
        
        # Populate Recent Spends
        if hasattr(self.ids, 'recent_spends'):
            self.ids.recent_spends.clear_widgets()
            recent = db.get_recent_expenses(limit=3)
            from kivymd.uix.list import TwoLineIconListItem, IconLeftWidget
            for r in recent:
                item = TwoLineIconListItem(
                    text=f"{r['category']} - ₹{r['amount']:,.2f}",
                    secondary_text=f"{r['tx_date']}",
                    divider=None
                )
                item.add_widget(IconLeftWidget(icon="account-cash", theme_text_color="Secondary"))
                self.ids.recent_spends.add_widget(item)

from kivymd.uix.list import TwoLineIconListItem, IconLeftWidget
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton, MDRaisedButton
from datetime import datetime

class LedgerScreen(MDScreen):
    dialog = None

    def on_enter(self, *args):
        # Use Clock to avoid race conditions during first launch seed
        from kivy.clock import Clock
        Clock.schedule_once(lambda x: self.load_transactions(), 0.5)

    def load_transactions(self):
        from kivy.logger import Logger
        self.ids.container.clear_widgets()
        transactions = db.get_transactions()
        Logger.info(f"WealthMgr: Ledger loaded {len(transactions)} entries")
        for tx in transactions:
            icon_name = "arrow-up-bold" if tx['tx_type'] == 'income' else "arrow-down-bold"
            icon_color = [0, 0.8, 0, 1] if tx['tx_type'] == 'income' else [0.8, 0, 0, 1]
            
            item = TwoLineIconListItem(
                text=f"{tx['category']} - ₹{tx['amount']:,.2f}",
                secondary_text=f"{tx['tx_date']} | {tx['notes'] or ''}",
                on_release=lambda x, t=tx: self.show_delete_dialog(t)
            )
            item.add_widget(IconLeftWidget(icon=icon_name, theme_text_color="Custom", text_color=icon_color))
            self.ids.container.add_widget(item)

    def show_delete_dialog(self, tx):
        self.dialog = MDDialog(
            title="Delete Transaction?",
            text=f"Are you sure you want to delete '{tx['category']}' worth ₹{tx['amount']}?",
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    on_release=lambda x: self.dialog.dismiss()
                ),
                MDRaisedButton(
                    text="DELETE",
                    on_release=lambda x: self.confirm_delete(tx['id'])
                ),
            ],
        )
        self.dialog.open()

    def confirm_delete(self, tx_id):
        db.delete_transaction(tx_id)
        self.dialog.dismiss()
        self.load_transactions()
        # Refresh dashboard if it exists
        app = MDApp.get_running_app()
        if hasattr(app.root, 'ids'):
            app.root.ids.dashboard_screen.load_data()

    def add_transaction(self, category, amount, tx_type, notes):
        date_str = datetime.now().strftime("%Y-%m-%d")
        db.add_transaction(date_str, category, float(amount), tx_type, notes)
        self.load_transactions()
        # Refresh dashboard
        app = MDApp.get_running_app()
        if hasattr(app.root, 'ids'):
            app.root.ids.dashboard_screen.load_data()

class EquityScreen(MDScreen):
    pass

from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.boxlayout import MDBoxLayout

class ProjectsScreen(MDScreen):
    dialog = None

    def on_enter(self, *args):
        self.load_projects()

    def load_projects(self):
        from kivymd.uix.progressbar import MDProgressBar
        container = self.ids.project_list
        container.clear_widgets()
        projects = db.get_projects()
        
        for p in projects:
            total_spent = db.get_project_total_spending(p['id'])
            budget = float(p['budget']) if p['budget'] else 1.0 
            progress = min(total_spent / budget, 1.0)
            
            card = MDCard(
                orientation="vertical",
                padding=["16dp", "16dp", "16dp", "16dp"],
                spacing="8dp",
                size_hint_y=None,
                height="180dp",
                elevation=2,
                radius=[24, 24, 24, 24],
                ripple_behavior=True,
                on_release=lambda x, p_id=p['id'], p_name=p['project_name']: self.show_project_dialog(p_id, p_name)
            )
            
            # Header
            header = MDBoxLayout(orientation="horizontal", adaptive_height=True)
            header.add_widget(MDLabel(text=p['project_name'], font_style="H6", bold=True))
            card.add_widget(header)
            
            if p['description']:
                card.add_widget(MDLabel(text=p['description'], theme_text_color="Secondary", font_style="Caption", height="20dp", size_hint_y=None))
            
            # Progress bar
            bar_color = [0, 0.7, 0, 1] if progress < 0.8 else [0.8, 0.6, 0, 1] if progress < 0.95 else [0.8, 0, 0, 1]
            pb = MDProgressBar(value=progress * 100, color=bar_color, size_hint_y=None, height="4dp")
            card.add_widget(pb)
            
            # Stats row
            stats = MDBoxLayout(orientation="horizontal", adaptive_height=True)
            stats.add_widget(MDLabel(text=f"Spent: ₹{total_spent:,.0f}", theme_text_color="Secondary", font_style="Caption"))
            stats.add_widget(MDLabel(text=f"Budget: ₹{budget:,.0f}", theme_text_color="Hint", font_style="Caption", halign="right"))
            card.add_widget(stats)
            
            # Percentage
            card.add_widget(MDLabel(text=f"{progress*100:.1f}% consumed", theme_text_color="Custom", text_color=bar_color, font_style="Overline", bold=True))
            
            container.add_widget(card)

    def show_add_project_dialog(self):
        from kivymd.uix.dialog import MDDialog
        from kivymd.uix.button import MDFlatButton, MDRaisedButton
        from kivy.factory import Factory
        
        content = Factory.AddProjectDialogContent()
        self.dialog = MDDialog(
            title="Create New Project",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(text="CANCEL", on_release=lambda x: self.dialog.dismiss()),
                MDRaisedButton(text="CREATE", on_release=lambda x: self.save_new_project(content))
            ]
        )
        self.dialog.open()

    def save_new_project(self, content):
        name = content.ids.name.text
        description = content.ids.description.text
        budget = content.ids.budget.text
        
        if name and budget:
            try:
                db.add_project(name, description, float(budget))
                self.dialog.dismiss()
                self.load_projects()
            except Exception:
                pass

    def show_project_dialog(self, project_id, project_name):
        app = MDApp.get_running_app()
        app.show_project_expense_dialog(project_id, project_name)

    def add_project_expense(self, project_id, category, amount, notes):
        db.add_project_expense(int(project_id), category, float(amount), notes)
        self.load_projects()
        # Refresh dashboard
        app = MDApp.get_running_app()
        if hasattr(app.root, 'ids'):
            app.root.ids.dashboard_screen.load_data()

# Register classes with Kivy Factory
Factory.register('DashboardScreen', cls=DashboardScreen)
Factory.register('LedgerScreen', cls=LedgerScreen)
Factory.register('EquityScreen', cls=EquityScreen)
Factory.register('ProjectsScreen', cls=ProjectsScreen)
