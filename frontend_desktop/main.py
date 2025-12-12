import sys
import requests
import datetime
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QLineEdit, 
                             QFileDialog, QStackedWidget, QFrame, QTableWidget, 
                             QTableWidgetItem, QHeaderView, QAbstractItemView, 
                             QMessageBox, QDialog, QSizePolicy)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QIcon, QFont
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
import matplotlib.pyplot as plt

# --- CONFIGURATION ---
API_URL = "https://fossee2k25-wintertask.onrender.com/api/"

# --- THEMES ---
THEMES = {
    "dark": {
        "bg": "#071023", "panel": "#0f1a2a", "card": "#162636",
        "text": "#e6eef6", "accent": "#4fa8ff", "muted": "#92a7c3",
        "border": "rgba(255,255,255,0.1)", "table_head": "#1e293b", "table_hover": "#2563eb",
        "chart_bg": "#0f1a2a", "chart_text": "#e6eef6",
        "icon": "☀" 
    },
    "light": {
        "bg": "#f6f9fc", "panel": "#ffffff", "card": "#f1f5f9",
        "text": "#071425", "accent": "#2563eb", "muted": "#5b6b7a",
        "border": "rgba(7,20,34,0.1)", "table_head": "#e2e8f0", "table_hover": "#bfdbfe",
        "chart_bg": "#ffffff", "chart_text": "#071425",
        "icon": "🌙" 
    }
}

class EquipmentApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.token = None
        self.table_data = []
        self.current_distribution = {}
        self.current_theme = "dark"
        self.current_summary = {}
        
        # Auth State
        self.is_login_mode = True 
        
        self.initUI()
        self.apply_theme()

    def initUI(self):
        self.setWindowTitle("Chemical Equipment Analytics")
        self.setGeometry(100, 100, 1200, 850)

        self.central_stack = QStackedWidget()
        self.setCentralWidget(self.central_stack)

        self.create_login_screen()
        self.create_dashboard_screen()

    def apply_theme(self):
        t = THEMES[self.current_theme]
        
        # Update Matplotlib styles
        plt.rcParams.update({
            'axes.facecolor': t['chart_bg'],
            'figure.facecolor': t['panel'],
            'text.color': t['chart_text'],
            'axes.labelcolor': t['chart_text'],
            'xtick.color': t['muted'],
            'ytick.color': t['muted'],
            'axes.edgecolor': t['muted']
        })
        if hasattr(self, 'figure'):
            self.figure.set_facecolor(t['panel'])
            if self.figure.axes:
                self.figure.axes[0].set_facecolor(t['panel'])
            self.canvas.draw()

        # Update Theme Button Icon
        if hasattr(self, 'theme_btn'):
            self.theme_btn.setText(t['icon'])

        # Application Stylesheet
        self.setStyleSheet(f"""
            QMainWindow {{ background-color: {t['bg']}; }}
            QWidget {{ color: {t['text']}; font-family: 'Segoe UI', sans-serif; font-size: 14px; }}
            
            QLabel#Heading {{ font-size: 24px; font-weight: bold; color: {t['text']}; }}
            QLabel#SubHeading {{ font-size: 14px; color: {t['accent']}; margin-bottom: 15px; }}
            
            QFrame#LoginCard, QFrame#ChartCard {{ background-color: {t['panel']}; border: 1px solid {t['border']}; border-radius: 12px; padding: 20px; }}
            
            QLineEdit {{ background-color: {t['card']}; border: 1px solid {t['border']}; border-radius: 8px; padding: 8px 12px; color: {t['text']}; }}
            QLineEdit:focus {{ border: 1px solid {t['accent']}; }}
            
            QPushButton {{ background-color: {t['accent']}; color: #ffffff; font-weight: bold; border-radius: 8px; padding: 8px 16px; border: none; }}
            QPushButton:hover {{ background-color: {t['accent']}dd; }}
            
            QPushButton#IconBtn {{ background-color: {t['card']}; border: 1px solid {t['border']}; color: {t['text']}; font-size: 18px; padding: 4px; }}
            QPushButton#IconBtn:hover {{ border-color: {t['accent']}; }}
            
            QPushButton#GhostBtn {{ background-color: transparent; border: 1px solid {t['accent']}; color: {t['accent']}; }}
            QPushButton#GhostBtn:hover {{ background-color: {t['accent']}1a; }}

            QTableWidget {{
                background-color: {t['card']};
                gridline-color: {t['border']};
                border: 1px solid {t['border']};
                border-radius: 8px;
                color: {t['text']};
                selection-background-color: {t['table_hover']};
                selection-color: {t['text']};
            }}
            QHeaderView::section {{
                background-color: {t['table_head']};
                color: {t['text']};
                padding: 8px;
                border: none;
                font-weight: bold;
            }}
            QTableCornerButton::section {{ background-color: {t['table_head']}; }}
        """)

    def toggle_theme(self):
        self.current_theme = "light" if self.current_theme == "dark" else "dark"
        self.apply_theme()
        if self.table_data:
            selected_rows = self.table.selectionModel().selectedRows()
            if selected_rows:
                self.on_row_clicked(selected_rows[0])
            else:
                self.plot_distribution(self.current_distribution)
        else:
            self.plot_empty_state()

    # --- SCREENS ---
    def create_login_screen(self):
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignCenter)

        card = QFrame()
        card.setObjectName("LoginCard")
        card.setFixedWidth(400)
        
        card_layout = QVBoxLayout(card)
        card_layout.setSpacing(15)

        # Labels (Saved to self to update text dynamically)
        self.login_title = QLabel("Equipment Visualizer")
        self.login_title.setObjectName("Heading")
        self.login_title.setAlignment(Qt.AlignCenter)
        
        self.login_sub = QLabel("Sign in to access dashboard")
        self.login_sub.setObjectName("SubHeading")
        self.login_sub.setAlignment(Qt.AlignCenter)

        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("Username")
        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Password")
        self.pass_input.setEchoMode(QLineEdit.Password)
        self.pass_input.returnPressed.connect(self.handle_auth)

        # Confirm Password (Hidden by default)
        self.confirm_pass_input = QLineEdit()
        self.confirm_pass_input.setPlaceholderText("Confirm Password")
        self.confirm_pass_input.setEchoMode(QLineEdit.Password)
        self.confirm_pass_input.returnPressed.connect(self.handle_auth)
        self.confirm_pass_input.hide()

        # Action Button
        self.auth_btn = QPushButton("Login")
        self.auth_btn.setCursor(Qt.PointingHandCursor)
        self.auth_btn.clicked.connect(self.handle_auth)
        
        # Toggle Button
        self.toggle_auth_btn = QPushButton("Don't have an account? Sign Up")
        self.toggle_auth_btn.setObjectName("GhostBtn")
        self.toggle_auth_btn.setCursor(Qt.PointingHandCursor)
        self.toggle_auth_btn.clicked.connect(self.toggle_auth_mode)

        self.error_label = QLabel("")
        self.error_label.setStyleSheet("color: #ff5555; font-size: 12px;")
        self.error_label.setAlignment(Qt.AlignCenter)

        card_layout.addWidget(self.login_title)
        card_layout.addWidget(self.login_sub)
        card_layout.addWidget(self.user_input)
        card_layout.addWidget(self.pass_input)
        card_layout.addWidget(self.confirm_pass_input) # Added to layout
        card_layout.addWidget(self.error_label)
        card_layout.addWidget(self.auth_btn)
        card_layout.addWidget(self.toggle_auth_btn)

        layout.addWidget(card)
        self.central_stack.addWidget(page)

    def toggle_auth_mode(self):
        """Switches between Login and Register UI states."""
        self.is_login_mode = not self.is_login_mode
        self.error_label.setText("")
        self.pass_input.clear()
        self.confirm_pass_input.clear()

        if self.is_login_mode:
            self.login_title.setText("Equipment Visualizer")
            self.login_sub.setText("Sign in to access dashboard")
            self.auth_btn.setText("Login")
            self.toggle_auth_btn.setText("Don't have an account? Sign Up")
            self.confirm_pass_input.hide()
        else:
            self.login_title.setText("Create Account")
            self.login_sub.setText("Register to get started")
            self.auth_btn.setText("Sign Up")
            self.toggle_auth_btn.setText("Back to Login")
            self.confirm_pass_input.show()

    def handle_auth(self):
        """Router for Login vs Register logic."""
        if self.is_login_mode:
            self.login()
        else:
            self.register()

    def register(self):
        username = self.user_input.text()
        password = self.pass_input.text()
        confirm = self.confirm_pass_input.text()

        if not username or not password:
            self.error_label.setText("Please fill all fields")
            return

        if password != confirm:
            self.error_label.setText("Passwords do not match")
            return

        try:
            res = requests.post(API_URL + "register/", json={"username": username, "password": password})
            if res.status_code == 201:
                QMessageBox.information(self, "Success", "Account created successfully! Please login.")
                self.toggle_auth_mode() # Switch back to login
            else:
                try:
                    # Try to get specific error
                    err_msg = res.json().get('username', ['Registration failed'])[0]
                    self.error_label.setText(f"Error: {err_msg}")
                except:
                    self.error_label.setText("Registration failed")
        except:
            self.error_label.setText("Server unreachable")

    def login(self):
        username = self.user_input.text()
        password = self.pass_input.text()
        
        if not username or not password:
            self.error_label.setText("Please enter credentials")
            return

        try:
            res = requests.post(API_URL + "token/", json={"username": username, "password": password})
            if res.status_code == 200:
                self.token = res.json()['access']
                self.central_stack.setCurrentWidget(self.dashboard_page)
                self.plot_empty_state()
                self.user_input.clear()
                self.pass_input.clear()
                self.error_label.setText("")
            else:
                self.error_label.setText("Invalid credentials")
        except:
            self.error_label.setText("Server unreachable")

    # ... [Rest of the Dashboard Code remains exactly the same as previous file] ...
    
    def create_dashboard_screen(self):
        self.dashboard_page = QWidget()
        layout = QVBoxLayout(self.dashboard_page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # Header Row
        header_layout = QHBoxLayout()
        
        # Title Section
        title_box = QVBoxLayout()
        title_lbl = QLabel("Analytics Dashboard")
        title_lbl.setObjectName("Heading")
        subtitle_lbl = QLabel("View parameters or search equipment")
        subtitle_lbl.setStyleSheet(f"color: {THEMES['dark']['muted']}")
        title_box.addWidget(title_lbl)
        title_box.addWidget(subtitle_lbl)
        
        # Controls Section
        controls_layout = QHBoxLayout()
        controls_layout.setSpacing(10)

        # Search Bar
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search equipment...")
        self.search_input.setFixedWidth(200)
        self.search_input.textChanged.connect(self.filter_table)
        
        # Theme Toggle Icon
        self.theme_btn = QPushButton(THEMES['dark']['icon'])
        self.theme_btn.setObjectName("IconBtn")
        self.theme_btn.setFixedSize(38, 36)
        self.theme_btn.setCursor(Qt.PointingHandCursor)
        self.theme_btn.clicked.connect(self.toggle_theme)

        # Action Buttons
        self.logout_btn = QPushButton("Logout")
        self.logout_btn.setObjectName("GhostBtn")
        self.logout_btn.setCursor(Qt.PointingHandCursor)
        self.logout_btn.clicked.connect(self.logout)

        self.reset_chart_btn = QPushButton("Show Distribution")
        self.reset_chart_btn.setObjectName("GhostBtn")
        self.reset_chart_btn.setCursor(Qt.PointingHandCursor)
        self.reset_chart_btn.clicked.connect(lambda: self.plot_distribution(self.current_distribution))
        
        self.history_btn = QPushButton("History")
        self.history_btn.setObjectName("GhostBtn")
        self.history_btn.setCursor(Qt.PointingHandCursor)
        self.history_btn.clicked.connect(self.show_history)

        self.pdf_btn = QPushButton("Download PDF")
        self.pdf_btn.setCursor(Qt.PointingHandCursor)
        self.pdf_btn.clicked.connect(self.download_pdf)
        self.pdf_btn.hide() 

        self.upload_btn = QPushButton("Upload CSV")
        self.upload_btn.setCursor(Qt.PointingHandCursor)
        self.upload_btn.clicked.connect(self.upload_csv)

        controls_layout.addWidget(self.search_input)
        controls_layout.addWidget(self.theme_btn)
        controls_layout.addWidget(self.logout_btn)
        controls_layout.addWidget(self.reset_chart_btn)
        controls_layout.addWidget(self.history_btn)
        controls_layout.addWidget(self.pdf_btn)
        controls_layout.addWidget(self.upload_btn)

        header_layout.addLayout(title_box)
        header_layout.addStretch()
        header_layout.addLayout(controls_layout)
        
        layout.addLayout(header_layout)

        # Chart
        self.figure = plt.figure()
        self.canvas = FigureCanvas(self.figure)
        
        chart_frame = QFrame()
        chart_frame.setObjectName("ChartCard")
        
        chart_layout = QVBoxLayout(chart_frame)
        chart_layout.addWidget(self.canvas)
        chart_frame.setFixedHeight(320)
        layout.addWidget(chart_frame)

        # Table
        self.table = QTableWidget()
        self.table.setColumnCount(5)
        self.table.setHorizontalHeaderLabels(["Name", "Type", "Flowrate", "Pressure", "Temperature"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        
        header_font = QFont()
        header_font.setBold(True)
        header_font.setPointSize(11)
        self.table.horizontalHeader().setFont(header_font)
        
        self.table.verticalHeader().setVisible(False)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.itemClicked.connect(self.on_row_clicked)
        layout.addWidget(self.table)

        self.central_stack.addWidget(self.dashboard_page)

    def logout(self):
        self.token = None
        self.table_data = []
        self.current_distribution = {}
        self.current_summary = {}
        
        self.user_input.clear()
        self.pass_input.clear()
        self.error_label.setText("")
        self.table.setRowCount(0)
        self.pdf_btn.hide()
        self.search_input.clear()
        
        # Reset to Login Mode visually
        if not self.is_login_mode:
            self.toggle_auth_mode()

        self.figure.clear()
        self.canvas.draw()
        
        self.central_stack.setCurrentIndex(0)

    def load_data_to_ui(self, data):
        try:
            self.current_summary = data.get('summary', {})
            self.current_distribution = data.get('summary', {}).get('type_distribution', {})
            self.table_data = data.get('table_data', [])
            
            if not self.table_data:
                QMessageBox.warning(self, "Warning", "The loaded record contains no detailed data.")
            
            self.populate_table(self.table_data)
            self.plot_distribution(self.current_distribution)
            self.pdf_btn.show()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to parse data: {str(e)}")

    def upload_csv(self):
        fname, _ = QFileDialog.getOpenFileName(self, 'Open CSV', '', 'CSV Files (*.csv)')
        if fname:
            files = {'file': open(fname, 'rb')}
            headers = {'Authorization': f'Bearer {self.token}'}
            try:
                res = requests.post(API_URL + "upload/", files=files, headers=headers)
                if res.status_code == 201:
                    self.load_data_to_ui(res.json())
                else:
                    QMessageBox.warning(self, "Error", "Upload failed")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def populate_table(self, data):
        self.table.setRowCount(0)
        self.table.setRowCount(len(data))
        
        name_keys = ['Name', 'name', 'Equipment', 'EquipmentName', 'Equipment Name']

        for i, row in enumerate(data):
            name_val = "Unknown"
            for k in name_keys:
                if k in row:
                    name_val = row[k]
                    break
            
            item_name = QTableWidgetItem(str(name_val))
            item_name.setTextAlignment(Qt.AlignCenter)
            self.table.setItem(i, 0, item_name)
            
            vals = [
                str(row.get('Type', row.get('type',''))),
                str(row.get('Flowrate', row.get('flow',''))),
                str(row.get('Pressure', row.get('pressure',''))),
                str(row.get('Temperature', row.get('temp','')))
            ]
            
            for j, val in enumerate(vals):
                item = QTableWidgetItem(val)
                item.setTextAlignment(Qt.AlignCenter)
                self.table.setItem(i, j+1, item)

    def filter_table(self, text):
        text = text.lower()
        for row in range(self.table.rowCount()):
            match = False
            for col in range(self.table.columnCount()):
                item = self.table.item(row, col)
                if item and text in item.text().lower():
                    match = True
                    break
            self.table.setRowHidden(row, not match)

    def show_history(self):
        if not self.token: return
        try:
            res = requests.get(API_URL + "history/", headers={'Authorization': f'Bearer {self.token}'})
            if res.status_code == 200:
                self.open_history_dialog(res.json())
            else:
                QMessageBox.warning(self, "History", "Failed to fetch history")
        except Exception as e:
            print(e)

    def open_history_dialog(self, history_data):
        dlg = QDialog(self)
        dlg.setWindowTitle("Upload History - Double Click to Load")
        dlg.setFixedSize(500, 300)
        
        t = THEMES[self.current_theme]
        dlg.setStyleSheet(f"background-color: {t['bg']}; color: {t['text']};")

        layout = QVBoxLayout(dlg)
        
        table = QTableWidget()
        table.setColumnCount(2)
        table.setHorizontalHeaderLabels(["Uploaded At", "File Name"])
        table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        table.setRowCount(len(history_data))
        table.setSelectionBehavior(QAbstractItemView.SelectRows)
        table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        
        table.setStyleSheet(f"""
            QTableWidget {{ background-color: {t['card']}; gridline-color: {t['border']}; border: none; }}
            QHeaderView::section {{ background-color: {t['table_head']}; color: {t['text']}; border: none; }}
        """)

        for i, item in enumerate(history_data):
            date_str = item['uploaded_at']
            try:
                dt = datetime.datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                date_str = dt.strftime("%Y-%m-%d %H:%M")
            except: pass
            
            d_item = QTableWidgetItem(date_str)
            d_item.setFlags(d_item.flags() & ~Qt.ItemIsEditable)
            table.setItem(i, 0, d_item)
            
            n_item = QTableWidgetItem(item['file_name'])
            n_item.setFlags(n_item.flags() & ~Qt.ItemIsEditable)
            table.setItem(i, 1, n_item)

        def on_history_double_click(item):
            try:
                row = item.row()
                record = history_data[row]
                
                t_data = record.get('table_data')
                
                if t_data is not None:
                    self.load_data_to_ui({
                        'summary': record.get('summary_data', {}),
                        'table_data': t_data
                    })
                    dlg.accept()
                    QMessageBox.information(self, "Loaded", f"Loaded data from {record['file_name']}")
                else:
                    QMessageBox.warning(self, "Error", "Old data format (missing table rows). Please upload new files.")
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Failed to load history item: {str(e)}")

        table.itemDoubleClicked.connect(on_history_double_click)

        layout.addWidget(table)
        
        lbl_hint = QLabel("Double-click a row to load data")
        lbl_hint.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_hint)
        
        close_btn = QPushButton("Close")
        close_btn.clicked.connect(dlg.accept)
        layout.addWidget(close_btn)
        dlg.exec_()

    def download_pdf(self):
        if not self.table_data: 
            QMessageBox.warning(self, "Warning", "No data available to report.")
            return
            
        save_path, _ = QFileDialog.getSaveFileName(self, "Save Report", "report.pdf", "PDF Files (*.pdf)")
        if save_path:
            try:
                payload = {"summary": self.current_summary, "table_data": self.table_data}
                res = requests.post(API_URL + "report/", json=payload, headers={'Authorization': f'Bearer {self.token}'})
                
                if res.status_code == 200:
                    with open(save_path, 'wb') as f: f.write(res.content)
                    QMessageBox.information(self, "Success", "PDF Successfully Downloaded")
                else:
                    try:
                        err_msg = res.json().get('error', 'Unknown Server Error')
                    except:
                        err_msg = f"Server returned status {res.status_code}"
                    QMessageBox.warning(self, "Error", f"PDF Generation Failed: {err_msg}")
                    
            except Exception as e:
                QMessageBox.critical(self, "Error", f"Network or File Error: {str(e)}")

    def plot_empty_state(self):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        t = THEMES[self.current_theme]
        ax.text(0.5, 0.5, 'Upload Data to Visualize', ha='center', va='center', color=t['muted'])
        ax.set_axis_off()
        self.canvas.draw()

    def plot_distribution(self, dist):
        self.figure.clear()
        self.table.clearSelection()
        
        if not dist: return self.plot_empty_state()
        
        ax = self.figure.add_subplot(111)
        t = THEMES[self.current_theme]
        
        bars = ax.bar(dist.keys(), dist.values(), color=t['accent'], alpha=0.8)
        ax.set_title('General Data Overview (Distribution)', color=t['text'])
        
        self._style_chart(ax, t)
        self.canvas.draw()

    def on_row_clicked(self, item):
        row = item.row()
        clicked_name = self.table.item(row, 0).text()
        
        record = None
        for r in self.table_data:
             r_name = "Unknown"
             for k in ['Name', 'name', 'Equipment', 'EquipmentName', 'Equipment Name']:
                 if k in r:
                     r_name = str(r[k])
                     break
             if r_name == clicked_name:
                 record = r
                 break
        
        if record:
            self.plot_details(record)

    def plot_details(self, data):
        self.figure.clear()
        ax = self.figure.add_subplot(111)
        t = THEMES[self.current_theme]

        metrics = ['Flowrate', 'Pressure', 'Temperature']
        vals = [
            float(data.get('Flowrate', data.get('flow', 0))),
            float(data.get('Pressure', data.get('pressure', 0))),
            float(data.get('Temperature', data.get('temp', 0)))
        ]
        
        colors = [t['accent'], '#ff8055', '#22c55e']
        bars = ax.bar(metrics, vals, color=colors)
        
        name = "Unknown"
        for k in ['Name', 'name', 'Equipment', 'EquipmentName', 'Equipment Name']:
            if k in data: name = data[k]; break
            
        ax.set_title(f"Metrics for {name}", color=t['text'])
        
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width()/2., height, f'{height}', 
                    ha='center', va='bottom', color=t['text'])
            
        self._style_chart(ax, t)
        self.canvas.draw()

    def _style_chart(self, ax, t):
        ax.tick_params(axis='x', colors=t['muted'])
        ax.tick_params(axis='y', colors=t['muted'])
        ax.spines['bottom'].set_color(t['muted'])
        ax.spines['left'].set_color(t['muted'])
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    ex = EquipmentApp()
    ex.show()
    sys.exit(app.exec_())