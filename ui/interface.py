# --- START OF FILE ui/interface.py ---
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
    QPushButton, QLabel, QDateEdit, QComboBox, 
    QTableWidget, QHeaderView, QGroupBox, QTabWidget
)
from PyQt6.QtCore import QDate, Qt

# Hacemos una importación segura por si matplotlib no está instalado
try:
    from .widgets.graph_widget import GraphWidget
except (ImportError, ModuleNotFoundError):
    print("ADVERTENCIA: No se pudo importar GraphWidget. Los gráficos no estarán disponibles.")
    GraphWidget = QLabel

# --- HOJA DE ESTILOS - TEMA OSCURO (modernizado) ---
APP_STYLE_DARK = """
    QWidget {
        background-color: #1e1e2e;
        color: #cdd6f4;
        font-family: 'Segoe UI', 'SF Pro Display', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    QMainWindow {
        background-color: #1e1e2e;
        border-radius: 12px;
    }
    QListWidget {
        background-color: #313244;
        border: none;
        border-radius: 12px;
        font-size: 16px;
        padding: 8px;
    }
    QListWidget::item {
        padding: 16px 14px;
        border-radius: 8px;
        margin: 2px 0;
        border: none;
    }
    QListWidget::item:hover {
        background-color: #45475a;
        border: 1px solid #89b4fa;
        box-shadow: 0 2px 8px rgba(137, 180, 250, 0.2);
    }
    QListWidget::item:selected {
        background-color: #89b4fa;
        color: #1e1e2e;
        font-weight: bold;
        border: 1px solid #89b4fa;
        box-shadow: 0 4px 12px rgba(137, 180, 250, 0.4);
    }
    QPushButton {
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #89b4fa, stop:1 #74c7ec);
        color: #1e1e2e;
        padding: 12px 20px;
        border: none;
        border-radius: 8px;
        font-weight: bold;
        font-size: 14px;
        min-height: 16px;
    }
    QPushButton:hover {
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #74c7ec, stop:1 #89b4fa);
        box-shadow: 0 4px 16px rgba(137, 180, 250, 0.3);
        transform: translateY(-1px);
    }
    QPushButton:pressed {
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #89b4fa, stop:1 #74c7ec);
        box-shadow: 0 2px 8px rgba(137, 180, 250, 0.2);
        transform: translateY(0px);
    }
    QLineEdit, QComboBox, QDateEdit {
        background-color: #313244;
        border: 2px solid #45475a;
        padding: 10px 12px;
        border-radius: 8px;
        font-size: 14px;
        color: #cdd6f4;
        selection-background-color: #89b4fa;
    }
    QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
        border-color: #89b4fa;
        box-shadow: 0 0 0 3px rgba(137, 180, 250, 0.1);
    }
    QComboBox::drop-down {
        border: none;
        background-color: #45475a;
        border-radius: 0 6px 6px 0;
    }
    QComboBox::down-arrow {
        image: url(down_arrow.png);
        width: 12px;
        height: 12px;
    }
    QTableWidget {
        background-color: #313244;
        gridline-color: #45475a;
        border-radius: 8px;
        border: 1px solid #45475a;
        color: #cdd6f4;
        selection-background-color: #45475a;
    }
    QTableWidget::item {
        padding: 8px;
        border-bottom: 1px solid #45475a;
    }
    QTableWidget::item:selected {
        background-color: #45475a;
        color: #cdd6f4;
    }
    QHeaderView::section {
        background-color: #1e1e2e;
        padding: 12px 10px;
        border: 1px solid #45475a;
        font-weight: bold;
        font-size: 14px;
        color: #cdd6f4;
        border-radius: 6px;
        margin: 1px;
    }
    QGroupBox {
        font-weight: bold;
        border: 2px solid #45475a;
        border-radius: 12px;
        margin-top: 12px;
        font-size: 16px;
        background-color: #313244;
        padding-top: 8px;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        padding: 8px 16px;
        background-color: #1e1e2e;
        border-radius: 8px;
        color: #cdd6f4;
        left: 12px;
        top: -8px;
    }
    QLabel#valueLabel {
        font-size: 42px;
        font-weight: bold;
        color: #89b4fa;
        text-shadow: 0 2px 4px rgba(137, 180, 250, 0.3);
    }
    QMessageBox {
        background-color: #1e1e2e;
        border-radius: 12px;
        border: 1px solid #45475a;
    }
    QTabWidget::pane {
        border: 2px solid #45475a;
        border-radius: 8px;
        background-color: #313244;
    }
    QTabBar::tab {
        background: #45475a;
        color: #cdd6f4;
        padding: 12px 16px;
        border: none;
        border-radius: 8px 8px 0 0;
        margin-right: 2px;
        font-weight: 500;
    }
    QTabBar::tab:selected {
        background: #89b4fa;
        color: #1e1e2e;
        font-weight: bold;
    }
    QTabBar::tab:hover {
        background: #5c5f77;
    }
"""

# --- HOJA DE ESTILOS - TEMA CLARO (modernizado) ---
APP_STYLE_LIGHT = """
    QWidget {
        background-color: #fafafa;
        color: #2d3748;
        font-family: 'Segoe UI', 'SF Pro Display', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    QMainWindow {
        background-color: #f7fafc;
        border-radius: 12px;
    }
    QListWidget {
        background-color: #ffffff;
        border: 1px solid #e2e8f0;
        border-radius: 12px;
        font-size: 16px;
        padding: 8px;
    }
    QListWidget::item {
        padding: 16px 14px;
        border-radius: 8px;
        margin: 2px 0;
        border: none;
    }
    QListWidget::item:hover {
        background-color: #edf2f7;
        border: 1px solid #4299e1;
        box-shadow: 0 2px 8px rgba(66, 153, 225, 0.2);
    }
    QListWidget::item:selected {
        background-color: #4299e1;
        color: white;
        font-weight: bold;
        border: 1px solid #4299e1;
        box-shadow: 0 4px 12px rgba(66, 153, 225, 0.4);
    }
    QPushButton {
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #4299e1, stop:1 #3182ce);
        color: white;
        padding: 12px 20px;
        border: none;
        border-radius: 8px;
        font-weight: bold;
        font-size: 14px;
        min-height: 16px;
    }
    QPushButton:hover {
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #3182ce, stop:1 #4299e1);
        box-shadow: 0 4px 16px rgba(66, 153, 225, 0.3);
        transform: translateY(-1px);
    }
    QPushButton:pressed {
        background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 #4299e1, stop:1 #3182ce);
        box-shadow: 0 2px 8px rgba(66, 153, 225, 0.2);
        transform: translateY(0px);
    }
    QLineEdit, QComboBox, QDateEdit {
        background-color: #ffffff;
        border: 2px solid #e2e8f0;
        padding: 10px 12px;
        border-radius: 8px;
        font-size: 14px;
        color: #2d3748;
        selection-background-color: #4299e1;
    }
    QLineEdit:focus, QComboBox:focus, QDateEdit:focus {
        border-color: #4299e1;
        box-shadow: 0 0 0 3px rgba(66, 153, 225, 0.1);
    }
    QComboBox::drop-down {
        border: none;
        background-color: #edf2f7;
        border-radius: 0 6px 6px 0;
    }
    QComboBox::down-arrow {
        image: url(down_arrow.png);
        width: 12px;
        height: 12px;
    }
    QTableWidget {
        background-color: #ffffff;
        gridline-color: #e2e8f0;
        border-radius: 8px;
        border: 1px solid #e2e8f0;
        color: #2d3748;
        selection-background-color: #edf2f7;
        alternate-background-color: #f7fafc;
    }
    QTableWidget::item {
        padding: 8px;
        border-bottom: 1px solid #e2e8f0;
    }
    QTableWidget::item:selected {
        background-color: #edf2f7;
        color: #2d3748;
    }
    QHeaderView::section {
        background-color: #f7fafc;
        padding: 12px 10px;
        border: 1px solid #e2e8f0;
        font-weight: bold;
        font-size: 14px;
        color: #2d3748;
        border-radius: 6px;
        margin: 1px;
    }
    QGroupBox {
        font-weight: bold;
        border: 2px solid #e2e8f0;
        border-radius: 12px;
        margin-top: 12px;
        font-size: 16px;
        background-color: #ffffff;
        padding-top: 8px;
    }
    QGroupBox::title {
        subcontrol-origin: margin;
        padding: 8px 16px;
        background-color: #f7fafc;
        border-radius: 8px;
        color: #2d3748;
        left: 12px;
        top: -8px;
    }
    QLabel#valueLabel {
        font-size: 42px;
        font-weight: bold;
        color: #4299e1;
        text-shadow: 0 2px 4px rgba(66, 153, 225, 0.3);
    }
    QMessageBox {
        background-color: #ffffff;
        border-radius: 12px;
        border: 1px solid #e2e8f0;
    }
    QTabWidget::pane {
        border: 2px solid #e2e8f0;
        border-radius: 8px;
        background-color: #ffffff;
    }
    QTabBar::tab {
        background: #edf2f7;
        color: #2d3748;
        padding: 12px 16px;
        border: none;
        border-radius: 8px 8px 0 0;
        margin-right: 2px;
        font-weight: 500;
    }
    QTabBar::tab:selected {
        background: #4299e1;
        color: white;
        font-weight: bold;
    }
    QTabBar::tab:hover {
        background: #e2e8f0;
    }
"""

# Variable global para el tema actual
CURRENT_THEME = "light"

# Función para cambiar el tema dinámicamente
def set_theme(theme: str):
    global CURRENT_THEME
    CURRENT_THEME = theme
    if theme == "dark":
        return APP_STYLE_DARK
    else:
        return APP_STYLE_LIGHT

# Exportamos el estilo inicial
APP_STYLE = set_theme(CURRENT_THEME)

# --- DEFINICIONES DE TODAS LAS PÁGINAS ---

class DashboardPage(QWidget):
    def __init__(self, parent=None, main_window=None):
        super().__init__(parent)
        self.main_window = main_window  # Referencia a la ventana principal
        layout = QVBoxLayout(self); layout.setAlignment(Qt.AlignmentFlag.AlignTop); title_label = QLabel("Resumen General - JCFitness"); title_label.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 20px;"); layout.addWidget(title_label, alignment=Qt.AlignmentFlag.AlignCenter); summary_layout = QHBoxLayout()
        self.earnings_box = QGroupBox("Ganancias de Hoy"); box1_layout = QVBoxLayout(); self.earnings_label = QLabel("$0"); self.earnings_label.setObjectName("valueLabel"); box1_layout.addWidget(self.earnings_label, alignment=Qt.AlignmentFlag.AlignCenter); self.earnings_box.setLayout(box1_layout)
        self.present_box = QGroupBox("Miembros Presentes"); box2_layout = QVBoxLayout(); self.present_label = QLabel("0"); self.present_label.setObjectName("valueLabel"); box2_layout.addWidget(self.present_label, alignment=Qt.AlignmentFlag.AlignCenter); self.present_box.setLayout(box2_layout)
        self.active_box = QGroupBox("Membresías Activas"); box3_layout = QVBoxLayout(); self.active_label = QLabel("0"); self.active_label.setObjectName("valueLabel"); box3_layout.addWidget(self.active_label, alignment=Qt.AlignmentFlag.AlignCenter); self.active_box.setLayout(box3_layout)
        self.expiring_box = QGroupBox("Por Vencer (7 días)"); box4_layout = QVBoxLayout(); self.expiring_label = QLabel("0"); self.expiring_label.setObjectName("valueLabel"); box4_layout.addWidget(self.expiring_label, alignment=Qt.AlignmentFlag.AlignCenter); self.expiring_box.setLayout(box4_layout)
        for box in [self.earnings_box, self.present_box, self.active_box, self.expiring_box]: summary_layout.addWidget(box)
        layout.addLayout(summary_layout)

        # Botón para cambiar tema
        self.theme_button = QPushButton("🌙 Cambiar a Tema Oscuro")
        self.theme_button.setCheckable(True)
        self.theme_button.clicked.connect(self.toggle_theme)
        layout.addWidget(self.theme_button, alignment=Qt.AlignmentFlag.AlignCenter)

        self.refresh_button = QPushButton("Actualizar Datos"); layout.addWidget(self.refresh_button, alignment=Qt.AlignmentFlag.AlignCenter); layout.addStretch()

    def toggle_theme(self):
        """Cambia entre tema claro y oscuro"""
        try:
            if self.main_window:
                if self.theme_button.isChecked():
                    self.theme_button.setText("☀️ Cambiar a Tema Claro")
                    self.main_window.apply_theme("dark")
                else:
                    self.theme_button.setText("🌙 Cambiar a Tema Oscuro")
                    self.main_window.apply_theme("light")
        except Exception as e:
            print(f"Error al cambiar tema: {e}")

class MembersPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent); layout = QVBoxLayout(self); form = QFormLayout(); self.member_name = QLineEdit(); self.member_lastname = QLineEdit(); self.member_gender = QComboBox(); self.member_gender.addItems(["Masculino", "Femenino"]); form.addRow(QLabel("Nombre:"), self.member_name); form.addRow(QLabel("Apellido:"), self.member_lastname); form.addRow(QLabel("Sexo:"), self.member_gender)
        self.btn_add = QPushButton("Registrar Miembro"); self.members_table = QTableWidget(); self.members_table.setColumnCount(5); self.members_table.setHorizontalHeaderLabels(["ID", "Nombre", "Apellido", "Sexo", "Fecha Registro"]); self.members_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); self.members_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        btn_layout = QHBoxLayout(); self.btn_edit = QPushButton("Editar Miembro"); self.btn_delete = QPushButton("Eliminar Miembro"); btn_layout.addWidget(self.btn_edit); btn_layout.addWidget(self.btn_delete); self.member_search = QLineEdit(); self.member_search.setPlaceholderText("Buscar por nombre o apellido...")
        layout.addLayout(form); layout.addWidget(self.btn_add); layout.addWidget(QLabel("<h3>Buscar Miembros</h3>")); layout.addWidget(self.member_search); layout.addWidget(self.members_table); layout.addLayout(btn_layout)

class AttendancePage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent); layout = QVBoxLayout(self); attendance_tabs = QTabWidget(); reg_tab = QWidget(); reg_layout = QVBoxLayout(reg_tab)
        self.search_attendance = QLineEdit(); self.search_attendance.setPlaceholderText("Buscar por nombre o apellido...")
        self.attendance_table_reg = QTableWidget(); self.attendance_table_reg.setColumnCount(3); self.attendance_table_reg.setHorizontalHeaderLabels(["ID", "Nombre", "Apellido"]); self.attendance_table_reg.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); self.attendance_table_reg.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows); self.attendance_table_reg.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        btn_layout_reg = QHBoxLayout(); self.btn_checkin = QPushButton("Registrar Entrada"); self.btn_checkout = QPushButton("Registrar Salida"); btn_layout_reg.addWidget(self.btn_checkin); btn_layout_reg.addWidget(self.btn_checkout); reg_layout.addWidget(self.search_attendance); reg_layout.addWidget(self.attendance_table_reg); reg_layout.addLayout(btn_layout_reg)
        view_tab = QWidget(); view_layout = QVBoxLayout(view_tab); date_layout = QHBoxLayout(); self.attendance_view_date = QDateEdit(QDate.currentDate()); self.attendance_view_date.setCalendarPopup(True); self.btn_load_attendance = QPushButton("Cargar Asistencias"); date_layout.addWidget(QLabel("Fecha:")); date_layout.addWidget(self.attendance_view_date); date_layout.addWidget(self.btn_load_attendance); date_layout.addStretch()
        self.attendance_table_view = QTableWidget(); self.attendance_table_view.setColumnCount(6); self.attendance_table_view.setHorizontalHeaderLabels(["ID", "Nombre", "Apellido", "Entrada", "Salida", "Tiempo Total"]); self.attendance_table_view.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); view_layout.addLayout(date_layout); view_layout.addWidget(self.attendance_table_view)
        attendance_tabs.addTab(reg_tab, "Registro de Asistencia"); attendance_tabs.addTab(view_tab, "Ver Asistencias por Día"); layout.addWidget(attendance_tabs)

class PaymentsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent); layout = QVBoxLayout(self); form = QFormLayout(); self.payment_search = QLineEdit(); self.payment_search.setPlaceholderText("Buscar por nombre o apellido...")
        self.payment_member_table = QTableWidget(); self.payment_member_table.setColumnCount(3); self.payment_member_table.setHorizontalHeaderLabels(["ID", "Nombre", "Apellido"]); self.payment_member_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); self.payment_member_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows); self.payment_member_table.horizontalHeader().setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        self.payment_date = QDateEdit(QDate.currentDate()); self.payment_date.setCalendarPopup(True); self.payment_date.setDisplayFormat("dd/MM/yyyy")
        form.addRow(QLabel("Buscar Miembro:"), self.payment_search); form.addRow(self.payment_member_table); form.addRow(QLabel("Fecha de Pago:"), self.payment_date)
        payment_buttons = QHBoxLayout(); self.btn_daily = QPushButton("Pago Diario ($4,000)"); self.btn_weekly = QPushButton("Pago Semanal ($20,000)"); self.btn_biweekly = QPushButton("Pago Quincenal ($30,000)"); self.btn_monthly = QPushButton("Pago Mensual ($55,000)"); payment_buttons.addWidget(self.btn_daily); payment_buttons.addWidget(self.btn_weekly); payment_buttons.addWidget(self.btn_biweekly); payment_buttons.addWidget(self.btn_monthly)
        layout.addLayout(form); layout.addLayout(payment_buttons)

class MembershipsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent); layout = QVBoxLayout(self); search_layout = QHBoxLayout(); self.membership_search = QLineEdit(); self.membership_search.setPlaceholderText("Buscar por nombre o apellido..."); self.btn_refresh = QPushButton("Actualizar Lista")
        search_layout.addWidget(QLabel("Buscar:")); search_layout.addWidget(self.membership_search); search_layout.addWidget(self.btn_refresh)
        self.memberships_table = QTableWidget(); self.memberships_table.setColumnCount(6); self.memberships_table.setHorizontalHeaderLabels(["ID", "Nombre", "Apellido", "Fecha Pago", "Vencimiento", "Días Restantes"]); self.memberships_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); self.memberships_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows); layout.addLayout(search_layout); layout.addWidget(self.memberships_table)

class EarningsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent); layout = QVBoxLayout(self); earnings_tabs = QTabWidget()
        monthly_tab = QWidget(); monthly_layout = QVBoxLayout(monthly_tab); self.monthly_earnings_table = QTableWidget(); self.monthly_earnings_table.setColumnCount(5); self.monthly_earnings_table.setHorizontalHeaderLabels(["Mes", "Total Ganancias", "Gastos", "Ganancia Neta", "N° Pagos"]); self.monthly_earnings_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); monthly_layout.addWidget(QLabel("<b>Ganancias Mensuales</b>")); monthly_layout.addWidget(self.monthly_earnings_table)
        daily_tab = QWidget(); daily_layout = QVBoxLayout(daily_tab); top_daily_layout = QHBoxLayout(); self.daily_earnings_date = QDateEdit(QDate.currentDate()); self.daily_earnings_date.setCalendarPopup(True); self.btn_load_daily = QPushButton("Cargar Día"); self.daily_net_total = QLabel("Total Neto: $0.00"); self.daily_net_total.setStyleSheet("font-weight: bold; font-size: 16px;"); top_daily_layout.addWidget(QLabel("Fecha:")); top_daily_layout.addWidget(self.daily_earnings_date); top_daily_layout.addWidget(self.btn_load_daily); top_daily_layout.addStretch(); top_daily_layout.addWidget(self.daily_net_total)
        self.daily_earnings_table = QTableWidget(); self.daily_earnings_table.setColumnCount(4); self.daily_earnings_table.setHorizontalHeaderLabels(["Hora", "Miembro", "Monto", "Tipo"]); self.daily_earnings_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); self.daily_earnings_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows); btn_layout = QHBoxLayout(); self.btn_edit_payment = QPushButton("Editar Pago"); self.btn_delete_payment = QPushButton("Eliminar Pago"); btn_layout.addWidget(self.btn_edit_payment); btn_layout.addWidget(self.btn_delete_payment); btn_layout.addStretch(); daily_layout.addWidget(QLabel("<b>Ganancias Diarias</b>")); daily_layout.addLayout(top_daily_layout); daily_layout.addWidget(self.daily_earnings_table); daily_layout.addLayout(btn_layout); earnings_tabs.addTab(monthly_tab, "Resumen Mensual"); earnings_tabs.addTab(daily_tab, "Detalle Diario"); layout.addWidget(earnings_tabs)

class TrainersPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent); layout = QVBoxLayout(self); reg_group = QGroupBox("Registrar Nuevo Entrenador"); form_new = QFormLayout(reg_group); self.trainer_name = QLineEdit(); self.trainer_lastname = QLineEdit(); self.btn_add_trainer = QPushButton("Registrar Entrenador"); form_new.addRow(QLabel("Nombre:"), self.trainer_name); form_new.addRow(QLabel("Apellido:"), self.trainer_lastname); form_new.addRow(self.btn_add_trainer)
        payment_group = QGroupBox("Registrar Pago a Entrenador"); form_payment = QFormLayout(payment_group); self.trainer_combo = QComboBox(); self.trainer_amount = QLineEdit(); self.trainer_date = QDateEdit(QDate.currentDate()); self.trainer_date.setCalendarPopup(True); self.btn_pay_trainer = QPushButton("Registrar Pago"); form_payment.addRow(QLabel("Entrenador:"), self.trainer_combo); form_payment.addRow(QLabel("Monto:"), self.trainer_amount); form_payment.addRow(QLabel("Fecha:"), self.trainer_date); form_payment.addRow(self.btn_pay_trainer)
        self.trainers_table = QTableWidget(); self.trainers_table.setColumnCount(3); self.trainers_table.setHorizontalHeaderLabels(["ID", "Nombre", "Apellido"]); self.trainers_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); self.trainers_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows); btn_layout = QHBoxLayout(); self.btn_edit_trainer = QPushButton("Editar Entrenador"); btn_layout.addWidget(self.btn_edit_trainer); btn_layout.addStretch(); layout.addWidget(reg_group); layout.addWidget(payment_group); layout.addWidget(QLabel("<h3>Entrenadores Registrados</h3>")); layout.addWidget(self.trainers_table); layout.addLayout(btn_layout)

class ExpensesPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent); layout = QVBoxLayout(self); expenses_tabs = QTabWidget()
        self.monthly_expenses_table = QTableWidget(); self.monthly_expenses_table.setColumnCount(6); self.monthly_expenses_table.setHorizontalHeaderLabels(["Mes", "Administración", "Aseo", "Entrenadores", "Otros", "Total"]); self.monthly_expenses_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); self.monthly_expenses_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        daily_reg_tab = QWidget(); daily_reg_layout = QVBoxLayout(daily_reg_tab); form = QFormLayout(); self.expense_admin = QLineEdit("0"); self.expense_cleaning = QLineEdit("0"); self.expense_otros = QLineEdit("0"); self.expense_otros_description = QLineEdit(); self.expense_otros_description.setPlaceholderText("Descripción del gasto (ej: Insumos de limpieza, una pieza...)"); self.expense_trainers = QLineEdit("0"); self.expense_trainers.setReadOnly(True); self.btn_register_expenses = QPushButton("Registrar Gastos de Hoy"); form.addRow(QLabel("Gasto Administración:"), self.expense_admin); form.addRow(QLabel("Gasto Aseo:"), self.expense_cleaning); form.addRow(QLabel("Gasto Otros:"), self.expense_otros); form.addRow(QLabel("Descripción Otros:"), self.expense_otros_description); form.addRow(QLabel("Total Entrenadores (Automático):"), self.expense_trainers)
        btn_layout = QHBoxLayout(); self.btn_edit_expense = QPushButton("Editar Gasto"); self.btn_delete_expense = QPushButton("Eliminar Gasto"); btn_layout.addWidget(self.btn_edit_expense); btn_layout.addWidget(self.btn_delete_expense); btn_layout.addStretch(); daily_reg_layout.addLayout(form); daily_reg_layout.addWidget(self.btn_register_expenses); daily_reg_layout.addWidget(QLabel("<hr><b>Resumen Mensual de Gastos</b>")); daily_reg_layout.addWidget(self.monthly_expenses_table); daily_reg_layout.addLayout(btn_layout); expenses_tabs.addTab(daily_reg_tab, "Registro y Resumen Mensual")
        daily_view_tab = QWidget(); daily_view_layout = QVBoxLayout(daily_view_tab); top_layout = QHBoxLayout(); self.daily_expenses_date = QDateEdit(QDate.currentDate()); self.daily_expenses_date.setCalendarPopup(True); self.btn_load_daily_expenses = QPushButton("Cargar Gastos del Día"); self.daily_expenses_total = QLabel("Total del Día: $0.00"); self.daily_expenses_total.setStyleSheet("font-size: 16px; font-weight: bold;"); top_layout.addWidget(QLabel("Fecha:")); top_layout.addWidget(self.daily_expenses_date); top_layout.addWidget(self.btn_load_daily_expenses); top_layout.addStretch(); top_layout.addWidget(self.daily_expenses_total)
        general_group = QGroupBox("Gastos Generales"); general_layout = QVBoxLayout(general_group); self.daily_general_table = QTableWidget(); self.daily_general_table.setColumnCount(6); self.daily_general_table.setHorizontalHeaderLabels(["Hora", "Administración", "Aseo", "Otros", "Descripción Otros", "Total Entrenadores"]); self.daily_general_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); self.daily_general_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows); general_layout.addWidget(self.daily_general_table)
        trainers_group = QGroupBox("Pagos Detallados a Entrenadores"); trainers_layout = QVBoxLayout(trainers_group); self.daily_trainers_table = QTableWidget(); self.daily_trainers_table.setColumnCount(4); self.daily_trainers_table.setHorizontalHeaderLabels(["Hora", "Entrenador", "Monto", "Concepto"]); self.daily_trainers_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); self.daily_trainers_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows); trainers_layout.addWidget(self.daily_trainers_table); daily_view_layout.addLayout(top_layout); daily_view_layout.addWidget(general_group); daily_view_layout.addWidget(trainers_group); expenses_tabs.addTab(daily_view_tab, "Detalle de Gastos por Día")
        layout.addWidget(expenses_tabs)

class StatisticsPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent); layout = QVBoxLayout(self); layout.setContentsMargins(20, 20, 20, 20)
        top_layout = QHBoxLayout(); title_label = QLabel("Métricas y Estadísticas"); title_label.setStyleSheet("font-size: 24px; font-weight: bold;"); top_layout.addWidget(title_label); top_layout.addStretch(); top_layout.addWidget(QLabel("Mostrar período:"))
        self.date_range_combo = QComboBox(); self.date_range_combo.addItems(["Últimos 7 días", "Últimos 30 días", "Este Mes", "Mes Pasado"]); top_layout.addWidget(self.date_range_combo); layout.addLayout(top_layout)
        self.stats_tabs = QTabWidget(); layout.addWidget(self.stats_tabs)

        # 📈 Asistencias Tab
        attendance_tab = QWidget(); attendance_layout = QVBoxLayout(attendance_tab)
        if GraphWidget == QLabel: attendance_layout.addWidget(QLabel("Gráfico no disponible. Instale 'matplotlib'."))
        else: self.attendance_trend_graph = GraphWidget(); attendance_layout.addWidget(self.attendance_trend_graph)
        self.top_members_table = QTableWidget(); self.top_members_table.setColumnCount(2); self.top_members_table.setHorizontalHeaderLabels(["Miembro", "N° de Asistencias"]); self.top_members_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); top_members_group = QGroupBox("Top Miembros con Más Asistencias (en el período)"); top_members_group_layout = QVBoxLayout(top_members_group); top_members_group_layout.addWidget(self.top_members_table); attendance_layout.addWidget(top_members_group); self.stats_tabs.addTab(attendance_tab, "📈 Asistencias")

        # 💰 Finanzas Tab - Reorganizado para mejor visualización en laptops
        finance_tab = QWidget(); finance_layout = QVBoxLayout(finance_tab)
        if GraphWidget == QLabel: finance_layout.addWidget(QLabel("Gráfico no disponible. Instale 'matplotlib'."))
        else:
            # Layout horizontal para los gráficos de finanzas
            graphs_layout = QHBoxLayout()
            self.monthly_income_graph = GraphWidget(); graphs_layout.addWidget(self.monthly_income_graph)
            self.profit_trend_graph = GraphWidget(); graphs_layout.addWidget(self.profit_trend_graph)
            finance_layout.addLayout(graphs_layout)
        self.payments_detail_table = QTableWidget(); self.payments_detail_table.setColumnCount(3); self.payments_detail_table.setHorizontalHeaderLabels(["Fecha", "Miembro", "Monto"]); self.payments_detail_table.horizontalHeader().setStretchLastSection(True); payments_detail_group = QGroupBox("Detalle de Pagos en el Período"); payments_detail_layout = QVBoxLayout(payments_detail_group); payments_detail_layout.addWidget(self.payments_detail_table); finance_layout.addWidget(payments_detail_group); self.stats_tabs.addTab(finance_tab, "💰 Finanzas")

        # 💸 Gastos Tab
        expenses_tab = QWidget(); expenses_layout = QVBoxLayout(expenses_tab)
        if GraphWidget == QLabel: expenses_layout.addWidget(QLabel("Gráfico no disponible. Instale 'matplotlib'."))
        else: self.expense_breakdown_graph = GraphWidget(); expenses_layout.addWidget(self.expense_breakdown_graph)
        self.expenses_summary_table = QTableWidget(); self.expenses_summary_table.setColumnCount(2); self.expenses_summary_table.setHorizontalHeaderLabels(["Categoría", "Total"]); self.expenses_summary_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); expenses_summary_group = QGroupBox("Resumen de Gastos por Categoría"); expenses_summary_layout = QVBoxLayout(expenses_summary_group); expenses_summary_layout.addWidget(self.expenses_summary_table); expenses_layout.addWidget(expenses_summary_group); self.stats_tabs.addTab(expenses_tab, "💸 Gastos")

        # 👥 Membresías Tab
        memberships_tab = QWidget(); memberships_layout = QVBoxLayout(memberships_tab)
        if GraphWidget == QLabel: memberships_layout.addWidget(QLabel("Gráfico no disponible. Instale 'matplotlib'."))
        else: self.membership_distribution_graph = GraphWidget(); memberships_layout.addWidget(self.membership_distribution_graph)
        self.membership_stats_table = QTableWidget(); self.membership_stats_table.setColumnCount(2); self.membership_stats_table.setHorizontalHeaderLabels(["Tipo", "Cantidad"]); self.membership_stats_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch); membership_stats_group = QGroupBox("Distribución de Membresías Activas"); membership_stats_layout = QVBoxLayout(membership_stats_group); membership_stats_layout.addWidget(self.membership_stats_table); memberships_layout.addWidget(membership_stats_group); self.stats_tabs.addTab(memberships_tab, "👥 Membresías")
