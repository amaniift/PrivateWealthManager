import os
import sys
from kivymd.app import MDApp
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.lang import Builder
from kivy.factory import Factory
from kivy.core.window import Window
from kivy.logger import Logger
from db_manager import DatabaseManager

# Fix Android keyboard overlapping inputs
Window.softinput_mode = "below_target"

KV = '''
<DashboardScreen>:
    MDScrollView:
        MDBoxLayout:
            orientation: "vertical"
            padding: "16dp"
            spacing: "16dp"
            adaptive_height: True
            
            MDCard:
                orientation: "horizontal"
                padding: "20dp"
                size_hint_y: None
                height: "140dp"
                elevation: 2
                radius: [24, 24, 24, 24]
                on_release: root.show_adjustment_dialog()
                MDBoxLayout:
                    orientation: "vertical"
                    MDLabel:
                        text: "Total Net Worth"
                        theme_text_color: "Secondary"
                        font_style: "Subtitle2"
                    MDLabel:
                        text: root.net_worth
                        font_style: "H4"
                        bold: True
                MDIcon:
                    icon: "bank"
                    font_size: "48sp"
                    theme_text_color: "Custom"
                    text_color: app.theme_cls.primary_color
                    pos_hint: {"center_y": .5}
                    
            MDCard:
                orientation: "horizontal"
                padding: "20dp"
                size_hint_y: None
                height: "120dp"
                elevation: 2
                radius: [24, 24, 24, 24]
                MDBoxLayout:
                    orientation: "vertical"
                    MDLabel:
                        text: "Liquid Budget (INR)"
                        theme_text_color: "Secondary"
                        font_style: "Subtitle2"
                    MDLabel:
                        text: root.liquid_budget
                        font_style: "H5"
                MDIcon:
                    icon: "cash-multiple"
                    font_size: "42sp"
                    theme_text_color: "Custom"
                    text_color: 0, 0.7, 0, 1
                    pos_hint: {"center_y": .5}
                    
            MDCard:
                orientation: "horizontal"
                padding: "20dp"
                size_hint_y: None
                height: "120dp"
                elevation: 2
                radius: [24, 24, 24, 24]
                MDBoxLayout:
                    orientation: "vertical"
                    MDLabel:
                        text: "Monthly Expenses"
                        theme_text_color: "Secondary"
                        font_style: "Subtitle2"
                    MDLabel:
                        text: root.monthly_expenses
                        font_style: "H5"
                        theme_text_color: "Error"
                MDIcon:
                    icon: "trending-down"
                    font_size: "42sp"
                    theme_text_color: "Error"
                    pos_hint: {"center_y": .5}
                    
            MDLabel:
                text: "Recent Spends"
                font_style: "H6"
                bold: True
                size_hint_y: None
                height: "40dp"
                padding: ["8dp", 0]
                
            MDCard:
                orientation: "vertical"
                elevation: 1
                padding: "4dp"
                radius: [16, 16, 16, 16]
                adaptive_height: True
                MDList:
                    id: recent_spends
                    
            Widget: # Bottom padding
                size_hint_y: None
                height: "80dp"

<LedgerScreen>:
    MDFloatLayout:
        MDBoxLayout:
            orientation: "vertical"
            MDScrollView:
                MDList:
                    id: container

        MDFloatingActionButton:
            icon: "plus"
            md_bg_color: app.theme_cls.primary_color
            pos_hint: {"center_x": .85, "center_y": .12}
            on_release: app.show_add_dialog()

<EquityScreen>:
    MDFloatLayout:
        MDBoxLayout:
            orientation: "vertical"
            padding: "16dp"
            spacing: "8dp"
            MDLabel:
                text: "Equity Portfolio"
                font_style: "H5"
                bold: True
                size_hint_y: None
                height: "50dp"
            
            MDScrollView:
                MDBoxLayout:
                    id: equity_list
                    orientation: "vertical"
                    adaptive_height: True
                    spacing: "12dp"
            
            Widget: # Spacer
            
        MDFloatingActionButton:
            icon: "plus"
            md_bg_color: app.theme_cls.primary_color
            pos_hint: {"center_x": .85, "center_y": .12}
            on_release: root.show_add_equity_dialog()

<LoginScreen>:
    MDBoxLayout:
        orientation: "vertical"
        padding: "48dp"
        spacing: "24dp"
        
        MDIcon:
            icon: "shield-lock"
            halign: "center"
            font_size: "80sp"
            theme_text_color: "Custom"
            text_color: app.theme_cls.primary_color
            
        MDLabel:
            id: login_label
            text: "Enter PIN to Access"
            halign: "center"
            font_style: "H6"
            
        MDTextField:
            id: pin_field
            hint_text: "Four-digit PIN"
            password: True
            input_filter: "int"
            max_text_length: 4
            halign: "center"
            font_size: "24sp"
            on_text_validate: root.verify_pin()
            
        MDRaisedButton:
            text: "UNLOCK"
            pos_hint: {"center_x": .5}
            on_release: root.verify_pin()

<AdjustmentDialogContent>:
    orientation: "vertical"
    spacing: "12dp"
    size_hint_y: None
    height: "120dp"
    
    MDTextField:
        id: amount
        hint_text: "Adjustment Amount (e.g. 50000)"
        helper_text: "Use negative for liabilities"
        helper_text_mode: "on_focus"
        input_filter: "float"

<AddEquityDialogContent>:
    orientation: "vertical"
    spacing: "12dp"
    size_hint_y: None
    height: "220dp"

    MDTextField:
        id: ticker
        hint_text: "Stock Ticker (e.g. REC)"
    
    MDTextField:
        id: buy_price
        hint_text: "Avg Buy Price"
        input_filter: "float"

    MDTextField:
        id: quantity
        hint_text: "Quantity"
        input_filter: "int"

<ProjectsScreen>:
    MDFloatLayout:
        MDBoxLayout:
            orientation: "vertical"
            padding: "16dp"
            spacing: "16dp"
            MDLabel:
                text: "Capital Projects"
                font_style: "H5"
                bold: True
                size_hint_y: None
                height: "50dp"
                
            MDScrollView:
                MDBoxLayout:
                    id: project_list
                    orientation: "vertical"
                    adaptive_height: True
                    spacing: "16dp"
            
            Widget: # Spacer
            
        MDFloatingActionButton:
            icon: "plus"
            md_bg_color: app.theme_cls.primary_color
            pos_hint: {"center_x": .85, "center_y": .12}
            on_release: root.show_add_project_dialog()

<AddProjectExpenseDialogContent>:
    orientation: "vertical"
    spacing: "12dp"
    size_hint_y: None
    height: "220dp"

    MDTextField:
        id: category
        hint_text: "Expense Category (e.g. Cement)"
    
    MDTextField:
        id: amount
        hint_text: "Amount"
        input_filter: "float"

    MDTextField:
        id: notes
        hint_text: "Notes (Optional)"

<AddProjectDialogContent>:
    orientation: "vertical"
    spacing: "12dp"
    size_hint_y: None
    height: "240dp"

    MDTextField:
        id: name
        hint_text: "Project Name"
    
    MDTextField:
        id: description
        hint_text: "Description (Detailed)"

    MDTextField:
        id: budget
        hint_text: "Total Budget"
        input_filter: "float"

<AddTransactionDialogContent>:
    orientation: "vertical"
    spacing: "12dp"
    size_hint_y: None
    height: "280dp"

    MDTextField:
        id: category
        hint_text: "Category (e.g. Coffee)"
    
    MDTextField:
        id: amount
        hint_text: "Amount"
        input_filter: "float"

    MDTextField:
        id: notes
        hint_text: "Notes (Optional)"

    MDBoxLayout:
        adaptive_height: True
        spacing: "8dp"
        MDLabel:
            text: "Type:"
            adaptive_width: True
        MDCheckbox:
            group: "type"
            id: expense_radio
            active: True
            size_hint: None, None
            size: "32dp", "32dp"
        MDLabel:
            text: "Expense"
            adaptive_width: True
        MDCheckbox:
            group: "type"
            id: income_radio
            size_hint: None, None
            size: "32dp", "32dp"
        MDLabel:
            text: "Income"
            adaptive_width: True

MDScreenManager:
    id: screen_manager
    LoginScreen:
        name: "login"
    MDScreen:
        name: "main"
        MDBoxLayout:
            orientation: "vertical"
            
            MDTopAppBar:
                title: "Wealth Manager"
                elevation: 4
                
            MDBottomNavigation:
                panel_color: app.theme_cls.bg_light
                selected_color_background: app.theme_cls.primary_color
                text_color_active: app.theme_cls.primary_color
                
                MDBottomNavigationItem:
                    name: "screen_dashboard"
                    text: "Dashboard"
                    icon: "view-dashboard"
                    on_tab_press: dashboard_screen.load_data()
                    
                    DashboardScreen:
                        id: dashboard_screen
                        
                MDBottomNavigationItem:
                    name: "screen_ledger"
                    text: "Ledger"
                    icon: "book-open-outline"
                    on_tab_press: ledger_screen.load_transactions()
                    
                    LedgerScreen:
                        id: ledger_screen
                        
                MDBottomNavigationItem:
                    name: "screen_equity"
                    text: "Equity"
                    icon: "chart-line"
                    
                    EquityScreen:
                        id: equity_screen
                        
                MDBottomNavigationItem:
                    name: "screen_projects"
                    text: "Projects"
                    icon: "home-city"
                    on_tab_press: projects_screen.load_projects()
                    
                    ProjectsScreen:
                        id: projects_screen
'''

class AdjustmentDialogContent(MDBoxLayout):
    pass

class AddEquityDialogContent(MDBoxLayout):
    pass

class AddProjectDialogContent(MDBoxLayout):
    pass

class AddProjectExpenseDialogContent(MDBoxLayout):
    pass

class AddTransactionDialogContent(MDBoxLayout):
    pass

class WealthManagerApp(MDApp):
    dialog = None
    db = None

    def build(self):
        Logger.info("WealthMgr: Starting build process")
        # Initialize Database in a safe location
        db_path = os.path.join(self.user_data_dir, 'wealth_manager_v2.db')
        source_dir = os.path.dirname(os.path.abspath(__file__))
        schema_path = os.path.join(source_dir, 'schema.sql')
        
        Logger.info(f"WealthMgr: DB Path: {db_path}")
        Logger.info(f"WealthMgr: Schema Path: {schema_path}")
        
        try:
            self.db = DatabaseManager(db_name=db_path, schema_path=schema_path)
        except Exception as e:
            Logger.error(f"WealthMgr: Database initialization failed: {e}")
            # Fallback for desktop testing
            self.db = DatabaseManager(db_name='wealth_manager_v2.db', schema_path='schema.sql')

        self.theme_cls.primary_palette = "Indigo"
        self.theme_cls.theme_style = "Light"
        
        # Delayed import of views to avoid circularity
        import views
        
        return Builder.load_string(KV)

    def on_start(self):
        try:
            pin = self.db.get_setting('user_pin')
            if pin:
                self.root.current = "login"
            else:
                self.root.current = "main"
        except Exception as e:
            Logger.error(f"WealthMgr: on_start failed: {e}")
            self.root.current = "main"

    def show_add_dialog(self):
        from kivymd.uix.button import MDFlatButton, MDRaisedButton
        from kivymd.uix.dialog import MDDialog
        
        content = AddTransactionDialogContent()
        self.dialog = MDDialog(
            title="Add Transaction",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    text_color=self.theme_cls.primary_color,
                    on_release=lambda x: self.dialog.dismiss()
                ),
                MDRaisedButton(
                    text="ADD",
                    on_release=lambda x: self.save_transaction(content)
                ),
            ],
        )
        self.dialog.open()

    def save_transaction(self, content):
        category = content.ids.category.text
        amount = content.ids.amount.text
        notes = content.ids.notes.text
        tx_type = "expense" if content.ids.expense_radio.active else "income"
        
        if category and amount:
            if hasattr(self.root, 'ids') and 'ledger_screen' in self.root.ids:
                self.root.ids.ledger_screen.add_transaction(category, amount, tx_type, notes)
            self.dialog.dismiss()

    def show_project_expense_dialog(self, project_id, project_name):
        from kivymd.uix.button import MDFlatButton, MDRaisedButton
        from kivymd.uix.dialog import MDDialog
        
        content = AddProjectExpenseDialogContent()
        self.dialog = MDDialog(
            title=f"Add Expense: {project_name}",
            type="custom",
            content_cls=content,
            buttons=[
                MDFlatButton(
                    text="CANCEL",
                    on_release=lambda x: self.dialog.dismiss()
                ),
                MDRaisedButton(
                    text="ADD",
                    on_release=lambda x: self.confirm_project_expense(project_id, content)
                ),
            ],
        )
        self.dialog.open()

    def confirm_project_expense(self, project_id, content):
        category = content.ids.category.text
        amount = content.ids.amount.text
        notes = content.ids.notes.text
        
        if category and amount:
            if hasattr(self.root, 'ids') and 'projects_screen' in self.root.ids:
                self.root.ids.projects_screen.add_project_expense(project_id, category, amount, notes)
            self.dialog.dismiss()

if __name__ == "__main__":
    WealthManagerApp().run()
