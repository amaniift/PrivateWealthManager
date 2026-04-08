from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivy.properties import StringProperty
from kivy.factory import Factory
from kivy.clock import Clock
from kivy.logger import Logger
from datetime import datetime

# Import UI components from Factory to avoid circular import with main.py
from kivymd.uix.list import TwoLineIconListItem, IconLeftWidget
from kivymd.uix.dialog import MDDialog
from kivymd.uix.button import MDFlatButton, MDRaisedButton, MDIconButton
from kivymd.uix.card import MDCard
from kivymd.uix.label import MDLabel
from kivymd.uix.boxlayout import MDBoxLayout

class LoginScreen(MDScreen):
    def on_enter(self, *args):
        app = MDApp.get_running_app()
        if not app.db:
            return
            
        pin = app.db.get_setting('user_pin')
        if 'login_label' in self.ids:
            if not pin:
                self.ids.login_label.text = "Set a 4-digit PIN for Security"
                self.ids.login_label.theme_text_color = "Custom"
                self.ids.login_label.text_color = app.theme_cls.primary_color

    def verify_pin(self):
        entered_pin = self.ids.pin_field.text
        if len(entered_pin) < 4:
            return
            
        app = MDApp.get_running_app()
        stored_pin = app.db.get_setting('user_pin')
        if not stored_pin:
            app.db.set_setting('user_pin', entered_pin)
            self.manager.current = "main"
        elif entered_pin == stored_pin:
            self.manager.current = "main"
            self.ids.pin_field.text = ""
        else:
            self.ids.login_label.text = "Incorrect PIN. Try again."
            self.ids.login_label.theme_text_color = "Error"
            self.ids.pin_field.text = ""

class DashboardScreen(MDScreen):
    net_worth = StringProperty("₹ 0.00")
    liquid_budget = StringProperty("₹ 0.00")
    monthly_expenses = StringProperty("₹ 0.00")

    def on_enter(self, *args):
        self.load_data()

    def show_adjustment_dialog(self):
        # Use Factory to get the class from main.py without importing main
        content = Factory.AdjustmentDialogContent()
        app = MDApp.get_running_app()
        adj = app.db.get_setting('net_worth_adjustment')
        if adj:
            content.ids.amount.text = str(adj)
            
        self.dialog = MDDialog(
            title="Manual Net Worth Adjustment",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(text="CANCEL", on_release=lambda x: self.dialog.dismiss()),
                MDRaisedButton(text="SAVE", on_release=lambda x: self.save_adjustment(content))
            ],
        )
        self.dialog.open()

    def save_adjustment(self, content):
        amount = content.ids.amount.text
        if amount:
            MDApp.get_running_app().db.set_setting('net_worth_adjustment', float(amount))
            self.dialog.dismiss()
            self.load_data()

    def load_data(self):
        app = MDApp.get_running_app()
        if not app.db: return
        
        stats = app.db.get_dashboard_stats()
        self.net_worth = f"₹ {stats['net_worth']:,.2f}"
        self.liquid_budget = f"₹ {stats['liquid']:,.2f}"
        self.monthly_expenses = f"₹ {stats['expenses']:,.2f}"
        
        if 'recent_spends' in self.ids:
            self.ids.recent_spends.clear_widgets()
            recent = app.db.get_recent_expenses(limit=3)
            for r in recent:
                item = TwoLineIconListItem(
                    text=f"{r['category']} - ₹{r['amount']:,.2f}",
                    secondary_text=f"{r['tx_date']}",
                    divider=None
                )
                item.add_widget(IconLeftWidget(icon="account-cash", theme_text_color="Secondary"))
                self.ids.recent_spends.add_widget(item)

class LedgerScreen(MDScreen):
    dialog = None

    def on_enter(self, *args):
        Clock.schedule_once(lambda x: self.load_transactions(), 0.5)

    def load_transactions(self):
        app = MDApp.get_running_app()
        if not app.db: return
        
        if 'container' in self.ids:
            self.ids.container.clear_widgets()
            transactions = app.db.get_transactions()
            Logger.info(f"WealthMgr: Ledger loaded {len(transactions)} entries")
            for tx in transactions:
                icon_name = "arrow-up-bold" if tx['tx_type'] == 'income' else "arrow-down-bold"
                icon_color = [0, 0.8, 0, 1] if tx['tx_type'] == 'income' else [0.8, 0, 0, 1]
                
                item = TwoLineIconListItem(
                    text=f"{tx['category']} - ₹{tx['amount']:,.2f}",
                    secondary_text=f"{tx['tx_date']} | {tx['notes'] or ''}",
                    on_release=lambda x, t=tx: self.show_record_options(t)
                )
                item.add_widget(IconLeftWidget(icon=icon_name, theme_text_color="Custom", text_color=icon_color))
                self.ids.container.add_widget(item)

    def show_record_options(self, tx):
        self.dialog = MDDialog(
            title="Transaction Actions",
            buttons=[
                MDFlatButton(
                    text="EDIT",
                    on_release=lambda x: [self.dialog.dismiss(), self.show_edit_dialog(tx)]
                ),
                MDRaisedButton(
                    text="DELETE",
                    md_bg_color=[0.8, 0, 0, 1],
                    on_release=lambda x: [self.dialog.dismiss(), self.show_delete_dialog(tx)]
                ),
            ],
        )
        self.dialog.open()

    def show_edit_dialog(self, tx):
        content = Factory.AddTransactionDialogContent()
        content.ids.category.text = str(tx['category'])
        content.ids.amount.text = str(tx['amount'])
        content.ids.notes.text = tx['notes'] if tx['notes'] else ""
        if tx['tx_type'] == 'income':
            content.ids.income_radio.active = True
        else:
            content.ids.expense_radio.active = True
            
        self.dialog = MDDialog(
            title="Edit Transaction",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(text="CANCEL", on_release=lambda x: self.dialog.dismiss()),
                MDRaisedButton(text="SAVE", on_release=lambda x: self.update_transaction(tx['id'], content))
            ],
        )
        self.dialog.open()

    def update_transaction(self, tx_id, content):
        category = content.ids.category.text
        amount = content.ids.amount.text
        notes = content.ids.notes.text
        tx_type = "expense" if content.ids.expense_radio.active else "income"
        if category and amount:
            app = MDApp.get_running_app()
            app.db.update_transaction(tx_id, datetime.now().strftime("%Y-%m-%d"), category, float(amount), tx_type, notes)
            self.dialog.dismiss()
            self.load_transactions()
            if hasattr(app.root, 'ids') and 'dashboard_screen' in app.root.ids:
                app.root.ids.dashboard_screen.load_data()

    def show_delete_dialog(self, tx):
        self.dialog = MDDialog(
            title="Delete Transaction?",
            text=f"Are you sure you want to delete '{tx['category']}'?",
            buttons=[
                MDFlatButton(text="CANCEL", on_release=lambda x: self.dialog.dismiss()),
                MDRaisedButton(text="DELETE", on_release=lambda x: self.confirm_delete(tx['id']))
            ],
        )
        self.dialog.open()

    def confirm_delete(self, tx_id):
        app = MDApp.get_running_app()
        app.db.delete_transaction(tx_id)
        self.dialog.dismiss()
        self.load_transactions()
        if hasattr(app.root, 'ids') and 'dashboard_screen' in app.root.ids:
            app.root.ids.dashboard_screen.load_data()

    def add_transaction(self, category, amount, tx_type, notes):
        app = MDApp.get_running_app()
        date_str = datetime.now().strftime("%Y-%m-%d")
        app.db.add_transaction(date_str, category, float(amount), tx_type, notes)
        self.load_transactions()
        if hasattr(app.root, 'ids') and 'dashboard_screen' in app.root.ids:
            app.root.ids.dashboard_screen.load_data()

class EquityScreen(MDScreen):
    dialog = None

    def on_enter(self, *args):
        self.load_equities()

    def load_equities(self):
        if 'equity_list' not in self.ids: return
        container = self.ids.equity_list
        container.clear_widgets()
        app = MDApp.get_running_app()
        equities = app.db.get_equities()
        
        for e in equities:
            curr_val = e['avg_buy_price'] * e['quantity']
            card = MDCard(
                orientation="vertical",
                padding="16dp",
                spacing="8dp",
                size_hint_y=None,
                height="120dp",
                elevation=2,
                radius=[24, 24, 24, 24],
                ripple_behavior=True,
                on_release=lambda x, eq=e: self.show_equity_options(eq)
            )
            
            box = MDBoxLayout(orientation="horizontal", adaptive_height=True)
            box.add_widget(MDLabel(text=f"{e['ticker']}", font_style="H6", bold=True))
            box.add_widget(MDLabel(text=f"₹{curr_val:,.2f}", font_style="H6", halign="right", theme_text_color="Primary"))
            card.add_widget(box)
            
            stats_box = MDBoxLayout(orientation="horizontal", adaptive_height=True)
            stats_box.add_widget(MDLabel(text=f"Qty: {e['quantity']}", theme_text_color="Secondary", font_style="Caption"))
            stats_box.add_widget(MDLabel(text=f"Avg: ₹{e['avg_buy_price']:,.2f}", theme_text_color="Hint", font_style="Caption", halign="right"))
            card.add_widget(stats_box)
            
            container.add_widget(card)

    def show_add_equity_dialog(self):
        content = Factory.AddEquityDialogContent()
        self.dialog = MDDialog(
            title="Add Holding",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(text="CANCEL", on_release=lambda x: self.dialog.dismiss()),
                MDRaisedButton(text="ADD", on_release=lambda x: self.save_equity(content))
            ],
        )
        self.dialog.open()

    def save_equity(self, content):
        ticker = content.ids.ticker.text.upper()
        price = content.ids.buy_price.text
        qty = content.ids.quantity.text
        if ticker and price and qty:
            app = MDApp.get_running_app()
            app.db.add_equity(ticker, float(price), int(qty))
            self.dialog.dismiss()
            self.load_equities()
            if hasattr(app.root, 'ids') and 'dashboard_screen' in app.root.ids:
                app.root.ids.dashboard_screen.load_data()

    def show_equity_options(self, e):
        self.dialog = MDDialog(
            title=f"Holdings: {e['ticker']}",
            buttons=[
                MDFlatButton(text="DELETE", on_release=lambda x: self.delete_equity(e['ticker'])),
                MDRaisedButton(text="CLOSE", on_release=lambda x: self.dialog.dismiss()),
            ],
        )
        self.dialog.open()

    def delete_equity(self, ticker):
        app = MDApp.get_running_app()
        app.db.delete_equity(ticker)
        self.dialog.dismiss()
        self.load_equities()
        if hasattr(app.root, 'ids') and 'dashboard_screen' in app.root.ids:
            app.root.ids.dashboard_screen.load_data()

class ProjectsScreen(MDScreen):
    dialog = None

    def on_enter(self, *args):
        self.load_projects()

    def load_projects(self):
        if 'project_list' not in self.ids: return
        from kivymd.uix.progressbar import MDProgressBar
        container = self.ids.project_list
        container.clear_widgets()
        app = MDApp.get_running_app()
        projects = app.db.get_projects()
        
        for p in projects:
            total_spent = app.db.get_project_total_spending(p['id'])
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
            
            header = MDBoxLayout(orientation="horizontal", adaptive_height=True)
            header.add_widget(MDLabel(text=p['project_name'], font_style="H6", bold=True))
            
            edit_btn = MDIconButton(
                icon="cog-outline",
                on_release=lambda x, proj=p: self.show_project_options(proj)
            )
            header.add_widget(edit_btn)
            card.add_widget(header)
            
            if p['description']:
                card.add_widget(MDLabel(text=p['description'], theme_text_color="Secondary", font_style="Caption", height="20dp", size_hint_y=None))
            
            bar_color = [0, 0.7, 0, 1] if progress < 0.8 else [0.8, 0.6, 0, 1] if progress < 0.95 else [0.8, 0, 0, 1]
            pb = MDProgressBar(value=progress * 100, color=bar_color, size_hint_y=None, height="4dp")
            card.add_widget(pb)
            
            stats_box = MDBoxLayout(orientation="horizontal", adaptive_height=True)
            stats_box.add_widget(MDLabel(text=f"Spent: ₹{total_spent:,.0f}", theme_text_color="Secondary", font_style="Caption"))
            stats_box.add_widget(MDLabel(text=f"Budget: ₹{budget:,.0f}", theme_text_color="Hint", font_style="Caption", halign="right"))
            card.add_widget(stats_box)
            
            card.add_widget(MDLabel(text=f"{progress*100:.1f}% consumed", theme_text_color="Custom", text_color=bar_color, font_style="Overline", bold=True))
            
            container.add_widget(card)

    def show_project_options(self, p):
        self.dialog = MDDialog(
            title=f"Project: {p['project_name']}",
            buttons=[
                MDFlatButton(text="EDIT", on_release=lambda x: [self.dialog.dismiss(), self.show_edit_project_dialog(p)]),
                MDRaisedButton(text="DELETE", md_bg_color=[0.8, 0, 0, 1], on_release=lambda x: [self.dialog.dismiss(), self.show_delete_project_dialog(p)]),
            ],
        )
        self.dialog.open()

    def show_edit_project_dialog(self, p):
        content = Factory.AddProjectDialogContent()
        content.ids.name.text = p['project_name']
        content.ids.description.text = p['description'] if p['description'] else ""
        content.ids.budget.text = str(p['budget'])
        
        self.dialog = MDDialog(
            title="Edit Project Settings",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(text="CANCEL", on_release=lambda x: self.dialog.dismiss()),
                MDRaisedButton(text="SAVE", on_release=lambda x: self.update_project(p['id'], content))
            ],
        )
        self.dialog.open()

    def update_project(self, project_id, content):
        name = content.ids.name.text
        description = content.ids.description.text
        budget = content.ids.budget.text
        if name and budget:
            app = MDApp.get_running_app()
            app.db.update_project(project_id, name, description, float(budget))
            self.dialog.dismiss()
            self.load_projects()

    def show_delete_project_dialog(self, p):
        self.dialog = MDDialog(
            title="Delete Project?",
            text=f"Are you sure you want to delete '{p['project_name']}'?",
            buttons=[
                MDFlatButton(text="CANCEL", on_release=lambda x: self.dialog.dismiss()),
                MDRaisedButton(text="DELETE", on_release=lambda x: self.confirm_delete_project(p['id']))
            ],
        )
        self.dialog.open()

    def confirm_delete_project(self, project_id):
        app = MDApp.get_running_app()
        app.db.delete_project(project_id)
        self.dialog.dismiss()
        self.load_projects()

    def show_add_project_dialog(self):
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
            app = MDApp.get_running_app()
            try:
                app.db.add_project(name, description, float(budget))
                self.dialog.dismiss()
                self.load_projects()
            except Exception:
                pass

    def show_project_dialog(self, project_id, project_name):
        app = MDApp.get_running_app()
        app.show_project_expense_dialog(project_id, project_name)

    def add_project_expense(self, project_id, category, amount, notes):
        app = MDApp.get_running_app()
        app.db.add_project_expense(int(project_id), category, float(amount), notes)
        self.load_projects()
        if hasattr(app.root, 'ids') and 'dashboard_screen' in app.root.ids:
            app.root.ids.dashboard_screen.load_data()

# Register classes with Kivy Factory
Factory.register('LoginScreen', cls=LoginScreen)
Factory.register('DashboardScreen', cls=DashboardScreen)
Factory.register('LedgerScreen', cls=LedgerScreen)
Factory.register('EquityScreen', cls=EquityScreen)
Factory.register('ProjectsScreen', cls=ProjectsScreen)
