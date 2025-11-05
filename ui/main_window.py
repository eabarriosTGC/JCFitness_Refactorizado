# --- START OF FILE ui/main_window.py ---
import sys; import os
from PyQt6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QListWidget, QStackedWidget, QMessageBox, QDialog, QFormLayout, QLineEdit, QComboBox, QDialogButtonBox, QTableWidgetItem, QListWidgetItem, QTableWidget, QDateEdit)
from PyQt6.QtCore import Qt, QDate, QSize
from PyQt6.QtGui import QColor, QIcon
from datetime import datetime

# --- IMPORTACIONES DE LA ARQUITECTURA ---
from logic import (member_logic, attendance_logic, payment_logic, statistics_logic, trainer_logic, expense_logic, membership_logic, dashboard_logic)
from logic.exceptions import PaymentRequiredError, AttendanceError, MembershipAlreadyActiveError
from .interface import (DashboardPage, MembersPage, AttendancePage, PaymentsPage, MembershipsPage, EarningsPage, TrainersPage, ExpensesPage, StatisticsPage, APP_STYLE, set_theme)

class GymApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("JCFitness - Administración")
        self.resize(1400, 900)  # Tamaño más adecuado para laptops
        self.setStyleSheet(APP_STYLE)
        self.current_theme = "light"

        main_widget=QWidget(); main_layout=QHBoxLayout(main_widget)
        main_layout.setContentsMargins(0,0,0,0); main_layout.setSpacing(0)
        self.setCentralWidget(main_widget)

        self.nav_menu=QListWidget(); self.nav_menu.setFixedWidth(240); self.nav_menu.setIconSize(QSize(24,24))
        menu_items=[
            {"text": "Dashboard", "icon": "dashboard.png"}, {"text": "Miembros", "icon": "members.png"},
            {"text": "Asistencias", "icon": "attendance.png"}, {"text": "Pagos", "icon": "payment.png"},
            {"text": "Membresías", "icon": "membership.png"}, {"text": "Ganancias", "icon": "earnings.png"},
            {"text": "Entrenadores", "icon": "trainer.png"}, {"text": "Gastos", "icon": "expenses.png"},
            {"text": "Estadísticas", "icon": "stats.png"}
        ]
        
        try: base_path = sys._MEIPASS
        except AttributeError: base_path = os.path.dirname(os.path.abspath(__file__))
        icon_path_prefix=os.path.join(base_path, '..', 'assets', 'icons')

        for item_data in menu_items:
            icon_path = os.path.join(icon_path_prefix, item_data["icon"])
            item = QListWidgetItem(QIcon(icon_path), item_data["text"])
            self.nav_menu.addItem(item)
            
        self.pages=QStackedWidget()
        self.dashboard_page=DashboardPage(self, self); self.members_page=MembersPage(self)
        self.attendance_page=AttendancePage(self); self.payments_page=PaymentsPage(self)
        self.memberships_page=MembershipsPage(self); self.earnings_page=EarningsPage(self)
        self.trainers_page=TrainersPage(self); self.expenses_page=ExpensesPage(self)
        self.statistics_page=StatisticsPage(self)
        
        for page in [
            self.dashboard_page, self.members_page, self.attendance_page, self.payments_page,
            self.memberships_page, self.earnings_page, self.trainers_page,
            self.expenses_page, self.statistics_page
        ]:
            self.pages.addWidget(page)

        main_layout.addWidget(self.nav_menu)
        main_layout.addWidget(self.pages)
        
        self.connect_signals()
        self.nav_menu.currentItemChanged.connect(self.change_page)
        self.nav_menu.setCurrentRow(0)
        
    def connect_signals(self):
        """Conecta todas las señales de la UI a sus manejadores."""
        self.dashboard_page.refresh_button.clicked.connect(self.update_dashboard_ui)
        
        self.members_page.btn_add.clicked.connect(self.add_member_ui)
        self.members_page.btn_edit.clicked.connect(self.edit_member_ui)
        self.members_page.btn_delete.clicked.connect(self.delete_member_ui)
        self.members_page.member_search.textChanged.connect(self.filter_members_table)
        
        self.attendance_page.btn_checkin.clicked.connect(self.register_checkin_ui)
        self.attendance_page.btn_checkout.clicked.connect(self.register_checkout_ui)
        self.attendance_page.btn_load_attendance.clicked.connect(self.load_attendance_records_ui)
        self.attendance_page.search_attendance.textChanged.connect(self.filter_attendance_table)
        
        self.payments_page.btn_daily.clicked.connect(lambda: self.register_payment_ui("Diario"))
        self.payments_page.btn_weekly.clicked.connect(lambda: self.register_payment_ui("Semanal"))
        self.payments_page.btn_biweekly.clicked.connect(lambda: self.register_payment_ui("Quincenal"))
        self.payments_page.btn_monthly.clicked.connect(lambda: self.register_payment_ui("Mensual"))
        self.payments_page.payment_search.textChanged.connect(self.filter_payments_table)
        
        self.memberships_page.btn_refresh.clicked.connect(self.load_active_memberships_ui)
        self.memberships_page.membership_search.textChanged.connect(self.filter_memberships_table)
        
        self.trainers_page.btn_add_trainer.clicked.connect(self.add_trainer_ui)
        self.trainers_page.btn_pay_trainer.clicked.connect(self.pay_trainer_ui)
        self.trainers_page.btn_edit_trainer.clicked.connect(self.edit_trainer_ui)
        
        self.earnings_page.btn_load_daily.clicked.connect(self.load_daily_earnings_ui)
        self.earnings_page.daily_earnings_date.dateChanged.connect(self.load_daily_earnings_ui)
        self.earnings_page.btn_edit_payment.clicked.connect(self.edit_payment_ui)
        self.earnings_page.btn_delete_payment.clicked.connect(self.delete_payment_ui)
        
        self.expenses_page.btn_register_expenses.clicked.connect(self.register_expenses_ui)
        self.expenses_page.btn_load_daily_expenses.clicked.connect(self.load_daily_expenses_details_ui)
        self.expenses_page.daily_general_table.doubleClicked.connect(self.edit_daily_expense_ui)
        self.expenses_page.daily_trainers_table.doubleClicked.connect(self.edit_daily_trainer_payment_ui)
        self.expenses_page.btn_edit_expense.clicked.connect(self.edit_expense_ui)
        self.expenses_page.btn_delete_expense.clicked.connect(self.delete_expense_ui)
        
        self.statistics_page.date_range_combo.currentTextChanged.connect(self.load_statistics_data)
        
    def change_page(self, current_item):
        """Cambia de página y carga los datos necesarios."""
        row = self.nav_menu.row(current_item)
        self.pages.setCurrentIndex(row)
        page_loaders = {
            0: self.update_dashboard_ui, 1: self.load_members, 
            2: self.load_members_for_attendance, 3: self.load_members_for_payments, 
            4: self.load_active_memberships_ui, 5: self.load_monthly_earnings_ui, 
            6: self.load_trainers, 7: self.load_monthly_expenses_ui, 8: self.load_statistics_data
        }
        if row in page_loaders:
            page_loaders[row]()
            
    def showEvent(self, event):
        """Se ejecuta justo antes de que la ventana se muestre."""
        super().showEvent(event)
        if not hasattr(self, '_initial_load_done'):
            self.load_all_data()
            self._initial_load_done = True
            
    def load_all_data(self):
        """Carga todos los datos iniciales necesarios."""
        self.update_dashboard_ui()
        self.load_members()
        self.load_trainers()
    
    # --- MÉTODOS DE FILTRADO ---
    def _filter_table(self, table: QTableWidget, text: str):
        text_lower = text.lower()
        for r in range(table.rowCount()):
            name = table.item(r, 1).text().lower()
            lastname = table.item(r, 2).text().lower() if table.item(r, 2) else ""
            table.setRowHidden(r, text_lower not in f"{name} {lastname}")
            
    def filter_members_table(self, text: str): self._filter_table(self.members_page.members_table, text)
    def filter_attendance_table(self, text: str): self._filter_table(self.attendance_page.attendance_table_reg, text)
    def filter_payments_table(self, text: str): self._filter_table(self.payments_page.payment_member_table, text)
    def filter_memberships_table(self, text: str): self._filter_table(self.memberships_page.memberships_table, text)

    # --- MÉTODOS DE UI ---
    def update_dashboard_ui(self):
        try:
            summary = dashboard_logic.get_dashboard_summary()
            self.dashboard_page.earnings_label.setText(f"${summary['todays_earnings']:,.0f}")
            self.dashboard_page.present_label.setText(str(summary['present_members']))
            self.dashboard_page.active_label.setText(str(summary['active_memberships']))
            self.dashboard_page.expiring_label.setText(str(summary['expiring_memberships']))
        except Exception as e: QMessageBox.critical(self, "Error de Dashboard", f"No se pudo actualizar el resumen: {e}")

    def _load_members_into_table(self, table):
        table.setRowCount(0); members = member_logic.get_all_members()
        for r, member in enumerate(members):
            table.insertRow(r); id_item = QTableWidgetItem(str(member.id)); id_item.setData(Qt.ItemDataRole.UserRole, member.id); table.setItem(r, 0, id_item); table.setItem(r, 1, QTableWidgetItem(member.name)); table.setItem(r, 2, QTableWidgetItem(member.lastname or ""))
            if table.columnCount() > 3: table.setItem(r, 3, QTableWidgetItem(member.gender or "")); table.setItem(r, 4, QTableWidgetItem(member.registration_date.isoformat()))
    
    def load_members(self): self._load_members_into_table(self.members_page.members_table)
    def load_members_for_attendance(self): self._load_members_into_table(self.attendance_page.attendance_table_reg)
    def load_members_for_payments(self): self._load_members_into_table(self.payments_page.payment_member_table)
    
    def add_member_ui(self):
        try:
            if new_member := member_logic.add_member(self.members_page.member_name.text(), self.members_page.member_lastname.text(), self.members_page.member_gender.currentText()):
                QMessageBox.information(self, "Éxito", f"Miembro '{new_member.name}' registrado."); self.members_page.member_name.clear(); self.members_page.member_lastname.clear(); self.load_all_data()
        except ValueError as e: QMessageBox.warning(self, "Datos Inválidos", str(e))
        except Exception as e: QMessageBox.critical(self, "Error", f"No se pudo registrar: {e}")

    def edit_member_ui(self):
        table=self.members_page.members_table; row=table.currentRow()
        if row<0: return QMessageBox.warning(self,"Atención","Seleccione un miembro.")
        member_id=int(table.item(row,0).text()); dlg=QDialog(self); dlg.setWindowTitle("Editar Miembro"); lay=QFormLayout(dlg)
        ne,ae,sc=QLineEdit(table.item(row,1).text()),QLineEdit(table.item(row,2).text()),QComboBox();sc.addItems(["Masculino","Femenino"]); sc.setCurrentText(table.item(row,3).text())
        lay.addRow("Nombre:",ne);lay.addRow("Apellido:",ae);lay.addRow("Sexo:",sc)
        box=QDialogButtonBox(QDialogButtonBox.StandardButton.Ok|QDialogButtonBox.StandardButton.Cancel);box.accepted.connect(dlg.accept);box.rejected.connect(dlg.reject);lay.addRow(box)
        if dlg.exec()==QDialog.DialogCode.Accepted:
            try:
                if member_logic.update_member_info(member_id,ne.text(),ae.text(),sc.currentText()): QMessageBox.information(self,"Éxito","Miembro actualizado."); self.load_all_data()
                else: QMessageBox.warning(self,"Error","No se pudo actualizar.")
            except ValueError as e: QMessageBox.warning(self, "Datos Inválidos",str(e))
            except Exception as e: QMessageBox.critical(self,"Error Inesperado",f"{e}")
            
    def delete_member_ui(self):
        table=self.members_page.members_table; row=table.currentRow()
        if row<0: return QMessageBox.warning(self,"Atención","Seleccione un miembro.")
        mid,mname=int(table.item(row,0).text()),table.item(row,1).text()
        if QMessageBox.question(self,'Confirmar',f'¿Seguro que quieres eliminar a {mname}?',QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No,QMessageBox.StandardButton.No)==QMessageBox.StandardButton.Yes:
            try:
                if member_logic.remove_member(mid): QMessageBox.information(self,"Éxito",f"{mname} ha sido eliminado."); self.load_all_data()
                else: QMessageBox.warning(self,"Error","No se pudo eliminar.")
            except Exception as e: QMessageBox.critical(self,"Error Inesperado",f"{e}")
            
    def register_checkin_ui(self):
        table=self.attendance_page.attendance_table_reg; row=table.currentRow()
        if row<0: return QMessageBox.warning(self,"Atención","Seleccione un miembro.")
        mid=table.item(row,0).data(Qt.ItemDataRole.UserRole)
        try: attendance_logic.register_check_in(mid); QMessageBox.information(self,"Éxito","Entrada registrada."); self.update_dashboard_ui()
        except PaymentRequiredError as e:
            if QMessageBox.question(self,"Pago Requerido",f"{e.message}\n\n¿Ir a la página de pagos?",QMessageBox.StandardButton.Yes|QMessageBox.StandardButton.No)==QMessageBox.StandardButton.Yes: self.nav_menu.setCurrentRow(3)
        except(AttendanceError,ValueError) as e: QMessageBox.warning(self,"Atención",str(e))
        except Exception as e: QMessageBox.critical(self,"Error Inesperado",f"{e}")
        
    def register_checkout_ui(self):
        table=self.attendance_page.attendance_table_reg; row=table.currentRow()
        if row<0: return QMessageBox.warning(self,"Atención","Seleccione un miembro.")
        mid=table.item(row,0).data(Qt.ItemDataRole.UserRole)
        try: attendance_logic.register_check_out(mid); QMessageBox.information(self,"Éxito","Salida registrada.")
        except AttendanceError as e: QMessageBox.warning(self,"Atención",str(e))
        except Exception as e: QMessageBox.critical(self,"Error Inesperado",f"{e}")
        
    def load_attendance_records_ui(self):
        sdate=self.attendance_page.attendance_view_date.date().toPyDate()
        try:
            recs,tbl=attendance_logic.get_attendance_records_for_date(sdate),self.attendance_page.attendance_table_view;tbl.setRowCount(0)
            for r,rec in enumerate(recs): tbl.insertRow(r); tbl.setItem(r,0,QTableWidgetItem(str(rec['id_miembro'])));tbl.setItem(r,1,QTableWidgetItem(rec['nombre']));tbl.setItem(r,2,QTableWidgetItem(rec['apellido'] or""));tbl.setItem(r,3,QTableWidgetItem(rec['hora_entrada'] or""));tbl.setItem(r,4,QTableWidgetItem(rec['hora_salida'] or""));tbl.setItem(r,5,QTableWidgetItem(rec['total_time']))
        except Exception as e: QMessageBox.critical(self,"Error",f"No se pudieron cargar asistencias: {e}")
        
    def register_payment_ui(self, ptype: str):
        table=self.payments_page.payment_member_table; row=table.currentRow()
        if row<0: return QMessageBox.warning(self,"Atención","Seleccione un miembro.")
        mid,mname=table.item(row,0).data(Qt.ItemDataRole.UserRole),table.item(row,1).text()
        try:
            if payment_logic.register_payment(mid,ptype): QMessageBox.information(self,"Éxito",f"Pago {ptype} registrado para {mname}."); self.update_dashboard_ui()
            else: QMessageBox.warning(self,"Error","No se pudo registrar el pago.")
        except MembershipAlreadyActiveError as e: QMessageBox.warning(self,"Membresía Activa",str(e))
        except Exception as e: QMessageBox.critical(self,"Error Inesperado",f"{e}")
        
    def load_trainers(self):
        tbl,cbo=self.trainers_page.trainers_table,self.trainers_page.trainer_combo;tbl.setRowCount(0);cbo.clear()
        for r,t in enumerate(trainer_logic.get_all_trainers()): tbl.insertRow(r); tbl.setItem(r,0,QTableWidgetItem(str(t.id)));tbl.setItem(r,1,QTableWidgetItem(t.name));tbl.setItem(r,2,QTableWidgetItem(t.lastname or"")); cbo.addItem(f"{t.name} {t.lastname or''}".strip(),userData=t.id)
        
    def add_trainer_ui(self):
        try:
            if t:=trainer_logic.add_trainer(self.trainers_page.trainer_name.text(),self.trainers_page.trainer_lastname.text()): QMessageBox.information(self,"Éxito",f"Entrenador '{t.name}' registrado."); self.trainers_page.trainer_name.clear();self.trainers_page.trainer_lastname.clear();self.load_trainers()
        except ValueError as e: QMessageBox.warning(self,"Datos Inválidos",str(e))
        except Exception as e: QMessageBox.critical(self,"Error",f"No se pudo registrar: {e}")
        
    def pay_trainer_ui(self):
        tid,astr=self.trainers_page.trainer_combo.currentData(),self.trainers_page.trainer_amount.text()
        if not tid: return QMessageBox.warning(self,"Atención","Seleccione un entrenador.")
        try:
            if trainer_logic.pay_trainer(tid,float(astr)): QMessageBox.information(self,"Éxito","Pago al entrenador registrado."); self.trainers_page.trainer_amount.clear(); self.update_trainer_payment_total_in_expenses_ui()
            else: QMessageBox.warning(self,"Error","No se pudo registrar el pago.")
        except ValueError as e: QMessageBox.warning(self,"Dato Inválido",str(e))
        except Exception as e: QMessageBox.critical(self,"Error Inesperado",f"{e}")
        
    def load_active_memberships_ui(self):
        tbl=self.memberships_page.memberships_table;tbl.setRowCount(0)
        for r,d in enumerate(membership_logic.get_active_memberships()):
            tbl.insertRow(r); tbl.setItem(r,0,QTableWidgetItem(str(d['member_id'])));tbl.setItem(r,1,QTableWidgetItem(d['name']));tbl.setItem(r,2,QTableWidgetItem(d['lastname'] or''));tbl.setItem(r,3,QTableWidgetItem(d['payment_date'].isoformat()));tbl.setItem(r,4,QTableWidgetItem(d['expiration_date'].isoformat()));
            dl=d['days_left'];di=QTableWidgetItem(str(dl));
            if dl<=1: di.setBackground(QColor(255,100,100))
            elif dl<=5: di.setBackground(QColor(255,220,100))
            tbl.setItem(r,5,di)
            
    def load_monthly_earnings_ui(self):
        tbl=self.earnings_page.monthly_earnings_table; tbl.setRowCount(0)
        earnings_data = payment_logic.get_monthly_earnings_summary()
        expenses_data = expense_logic.get_monthly_expenses_summary()

        for r,d in enumerate(earnings_data):
            month = d['month']
            total_earnings = d['total_earnings']

            # Buscar gastos correspondientes al mes
            total_expenses = 0.0
            for exp in expenses_data:
                if exp['month'] == month:
                    total_expenses = exp['grand_total']
                    break

            net_profit = total_earnings - total_expenses

            tbl.insertRow(r)
            tbl.setItem(r,0,QTableWidgetItem(month))
            tbl.setItem(r,1,QTableWidgetItem(f"${total_earnings:,.2f}"))
            tbl.setItem(r,2,QTableWidgetItem(f"${total_expenses:,.2f}"))
            tbl.setItem(r,3,QTableWidgetItem(f"${net_profit:,.2f}"))

        self.load_daily_earnings_ui()
        
    def load_daily_earnings_ui(self):
        sdate=self.earnings_page.daily_earnings_date.date().toPyDate();tbl=self.earnings_page.daily_earnings_table;tbl.setRowCount(0)
        dets=payment_logic.get_daily_earnings_details(sdate);tot=sum(i['monto'] for i in dets)
        for r,i in enumerate(dets): tbl.insertRow(r);tbl.setItem(r,0,QTableWidgetItem(datetime.strptime(i['fecha_pago'],"%Y-%m-%d %H:%M:%S").strftime('%H:%M')));tbl.setItem(r,1,QTableWidgetItem(f"{i['nombre']} {i['apellido'] or''}"));tbl.setItem(r,2,QTableWidgetItem(f"${i['monto']:,.2f}"));tbl.setItem(r,3,QTableWidgetItem(i.get('tipo_pago', 'Desconocido')))
        self.earnings_page.daily_net_total.setText(f"Total Bruto: ${tot:,.2f}")
        
    def update_trainer_payment_total_in_expenses_ui(self): self.expenses_page.expense_trainers.setText(f"{expense_logic.get_today_trainer_payment_total():,.2f}")
    
    def load_monthly_expenses_ui(self):
        self.update_trainer_payment_total_in_expenses_ui();tbl=self.expenses_page.monthly_expenses_table;tbl.setRowCount(0)
        for r,d in enumerate(expense_logic.get_monthly_expenses_summary()): tbl.insertRow(r);tbl.setItem(r,0,QTableWidgetItem(d['month']));tbl.setItem(r,1,QTableWidgetItem(f"${d['total_admin']:,.2f}"));tbl.setItem(r,2,QTableWidgetItem(f"${d['total_aseo']:,.2f}"));tbl.setItem(r,3,QTableWidgetItem(f"${d['total_entrenadores']:,.2f}"));tbl.setItem(r,4,QTableWidgetItem(f"${d['total_otros']:,.2f}"));tbl.setItem(r,5,QTableWidgetItem(f"${d['grand_total']:,.2f}"))

    def register_expenses_ui(self):
        try:
            aexp=float(self.expenses_page.expense_admin.text() or"0"); cexp=float(self.expenses_page.expense_cleaning.text() or"0"); oexp=float(self.expenses_page.expense_otros.text() or"0"); odesc=self.expenses_page.expense_otros_description.text()
            if expense_logic.register_daily_expenses(aexp,cexp,oexp,odesc): QMessageBox.information(self,"Éxito","Gastos del día registrados."); self.load_monthly_expenses_ui()
            else: QMessageBox.warning(self,"Error","No se pudieron registrar los gastos.")
        except ValueError as e: QMessageBox.warning(self,"Dato Inválido",str(e))
        except Exception as e: QMessageBox.critical(self,"Error Inesperado",f"Ocurrió un error: {e}")
        
    def load_daily_expenses_details_ui(self):
        sdate=self.expenses_page.daily_expenses_date.date().toPyDate(); gtbl,ttbl=self.expenses_page.daily_general_table,self.expenses_page.daily_trainers_table; gtbl.setRowCount(0);ttbl.setRowCount(0); total=0.0
        dets=expense_logic.get_daily_expenses_details(sdate)
        for r,i in enumerate(dets['general']): gtbl.insertRow(r);gtbl.setItem(r,0,QTableWidgetItem(datetime.strptime(i['fecha'],"%Y-%m-%d %H:%M:%S").strftime('%H:%M')));gtbl.setItem(r,1,QTableWidgetItem(f"${i['gasto_admin']:,.2f}"));gtbl.setItem(r,2,QTableWidgetItem(f"${i['gasto_aseo']:,.2f}"));gtbl.setItem(r,3,QTableWidgetItem(f"${i['gasto_otros']:,.2f}"));gtbl.setItem(r,4,QTableWidgetItem(i['descripcion_otros'] or ""));gtbl.setItem(r,5,QTableWidgetItem(f"${i['total_entrenadores']:,.2f}")); total+=i['gasto_admin']+i['gasto_aseo']+i['gasto_otros']+i['total_entrenadores']
        for r,i in enumerate(dets['trainers']): ttbl.insertRow(r);ttbl.setItem(r,0,QTableWidgetItem(datetime.strptime(i['fecha_pago'],"%Y-%m-%d %H:%M:%S").strftime('%H:%M')));ttbl.setItem(r,1,QTableWidgetItem(f"{i['nombre']} {i['apellido'] or''}"));ttbl.setItem(r,2,QTableWidgetItem(f"${i['monto']:,.2f}"))
        self.expenses_page.daily_expenses_total.setText(f"Total del Día: ${total:,.2f}")

    def load_statistics_data(self):
        period=self.statistics_page.date_range_combo.currentText(); start,end=statistics_logic.get_date_range(period)
        self._load_attendance_stats(start,end); self._load_finance_stats(start,end); self._load_expenses_stats(start,end); self._load_membership_stats()
    def _load_attendance_stats(self, start, end):
        trend=statistics_logic.get_attendance_trend(start,end)
        self.statistics_page.attendance_trend_graph.plot_line_chart(x_data=trend["labels"],y_data=trend["counts"],title=f"Tendencia de Asistencias",y_label="N° Asistencias", color='#00d4ff')
        tbl=self.statistics_page.top_members_table;tbl.setRowCount(0)
        for r,d in enumerate(statistics_logic.get_top_attending_members(start,end,limit=10)): tbl.insertRow(r); tbl.setItem(r,0,QTableWidgetItem(d['full_name']));tbl.setItem(r,1,QTableWidgetItem(str(d['count'])))
    def _load_finance_stats(self, start, end):
        monthly=payment_logic.get_monthly_earnings_summary()
        labels=[i['month'] for i in monthly[:6]][::-1]; counts=[i['total_earnings'] for i in monthly[:6]][::-1]
        self.statistics_page.monthly_income_graph.plot_bar_chart(x_data=labels,y_data=counts,title="Ingresos Mensuales Recientes",y_label="Total ($)", color_palette='Blues')
        # Load profit trend
        profit_data = statistics_logic.get_profit_trend(start, end)
        self.statistics_page.profit_trend_graph.plot_dual_axis_chart(
            x_data=profit_data["labels"],
            y1_data=profit_data["earnings"],
            y2_data=profit_data["expenses"],
            title="Tendencia de Ganancias vs Gastos",
            y1_label="Ingresos ($)",
            y2_label="Gastos ($)"
        )
        tbl=self.statistics_page.payments_detail_table;tbl.setRowCount(0)
        for r,d in enumerate(statistics_logic.get_financial_summary(start,end)["payment_details"]):
            t=datetime.strptime(d['date'],"%Y-%m-%d %H:%M:%S"); tbl.insertRow(r); tbl.setItem(r,0,QTableWidgetItem(t.strftime("%Y-%m-%d %H:%M")));tbl.setItem(r,1,QTableWidgetItem(d['member_name']));tbl.setItem(r,2,QTableWidgetItem(f"${d['amount']:,.0f}"))
    def _load_expenses_stats(self, start, end):
        expense_data = statistics_logic.get_expense_breakdown(start, end)
        self.statistics_page.expense_breakdown_graph.plot_pie_chart(
            labels=expense_data["categories"],
            sizes=expense_data["amounts"],
            title="Distribución de Gastos por Categoría"
        )
        tbl=self.statistics_page.expenses_summary_table;tbl.setRowCount(0)
        for r, (category, amount) in enumerate(zip(expense_data["categories"], expense_data["amounts"])):
            tbl.insertRow(r); tbl.setItem(r,0,QTableWidgetItem(category));tbl.setItem(r,1,QTableWidgetItem(f"${amount:,.0f}"))
    def _load_membership_stats(self):
        membership_data = statistics_logic.get_membership_distribution()
        self.statistics_page.membership_distribution_graph.plot_pie_chart(
            labels=membership_data["types"],
            sizes=membership_data["counts"],
            title="Distribución de Tipos de Membresía"
        )
        tbl=self.statistics_page.membership_stats_table;tbl.setRowCount(0)
        for r, (mtype, count) in enumerate(zip(membership_data["types"], membership_data["counts"])):
            tbl.insertRow(r); tbl.setItem(r,0,QTableWidgetItem(mtype));tbl.setItem(r,1,QTableWidgetItem(str(count)))

    def edit_payment_ui(self):
        table = self.earnings_page.daily_earnings_table; row = table.currentRow()
        if row < 0: return QMessageBox.warning(self, "Atención", "Seleccione un pago.")
        # Obtener datos del pago seleccionado
        time_str = table.item(row, 0).text()
        member_name = table.item(row, 1).text()
        amount_str = table.item(row, 2).text().replace('$', '').replace(',', '')
        payment_type = table.item(row, 3).text() if table.columnCount() > 3 else 'Desconocido'

        # Crear diálogo de edición
        dlg = QDialog(self); dlg.setWindowTitle("Editar Pago"); lay = QFormLayout(dlg)
        amount_edit = QLineEdit(amount_str); date_edit = QDateEdit(QDate.currentDate()); date_edit.setCalendarPopup(True)
        time_edit = QLineEdit(time_str); time_edit.setPlaceholderText("HH:MM")

        lay.addRow("Monto:", amount_edit); lay.addRow("Fecha:", date_edit); lay.addRow("Hora:", time_edit)

        box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        box.accepted.connect(dlg.accept); box.rejected.connect(dlg.reject); lay.addRow(box)

        if dlg.exec() == QDialog.DialogCode.Accepted:
            try:
                new_amount = float(amount_edit.text())
                new_date = date_edit.date().toPyDate().isoformat()
                new_time = time_edit.text()
                new_datetime = f"{new_date} {new_time}:00"

                # Obtener la fecha original seleccionada en el date picker
                original_date = self.earnings_page.daily_earnings_date.date().toPyDate().isoformat()

                # Buscar el payment_id usando los detalles originales
                original_amount = float(amount_str)
                payment_id = payment_logic.find_payment_by_details(member_name, original_amount, original_date, time_str)

                if payment_id:
                    # Actualizar el pago
                    if payment_logic.update_payment(payment_id, new_amount, new_datetime):
                        QMessageBox.information(self, "Éxito", "Pago actualizado correctamente.")
                        self.load_daily_earnings_ui()  # Recargar la tabla
                        self.update_dashboard_ui()  # Actualizar dashboard
                    else:
                        QMessageBox.warning(self, "Error", "No se pudo actualizar el pago.")
                else:
                    QMessageBox.warning(self, "Error", "No se pudo encontrar el pago específico para editar.")
            except ValueError as e:
                QMessageBox.warning(self, "Dato Inválido", str(e))
            except Exception as e:
                QMessageBox.critical(self, "Error Inesperado", f"{e}")

    def edit_expense_ui(self):
        table = self.expenses_page.monthly_expenses_table; row = table.currentRow()
        if row < 0: return QMessageBox.warning(self, "Atención", "Seleccione un gasto.")
        # Obtener datos del gasto seleccionado
        month = table.item(row, 0).text()
        admin_str = table.item(row, 1).text().replace('$', '').replace(',', '')
        cleaning_str = table.item(row, 2).text().replace('$', '').replace(',', '')
        trainers_str = table.item(row, 3).text().replace('$', '').replace(',', '')

        # Crear diálogo de edición
        dlg = QDialog(self); dlg.setWindowTitle("Editar Gasto"); lay = QFormLayout(dlg)
        admin_edit = QLineEdit(admin_str); cleaning_edit = QLineEdit(cleaning_str); trainers_edit = QLineEdit(trainers_str)

        lay.addRow("Administración:", admin_edit); lay.addRow("Aseo:", cleaning_edit); lay.addRow("Entrenadores:", trainers_edit)

        box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        box.accepted.connect(dlg.accept); box.rejected.connect(dlg.reject); lay.addRow(box)

        if dlg.exec() == QDialog.DialogCode.Accepted:
            try:
                new_admin = float(admin_edit.text())
                new_cleaning = float(cleaning_edit.text())
                new_trainers = float(trainers_edit.text())

                # Obtener la fecha original del gasto (usando el mes seleccionado)
                # Nota: Para gastos mensuales, necesitamos buscar el gasto específico del mes
                # Por simplicidad, asumimos que editamos el primer gasto del mes
                # En una implementación más robusta, se debería mostrar una lista de gastos diarios del mes
                QMessageBox.information(self, "Funcionalidad Pendiente", "La edición de gastos mensuales requiere selección específica del día. Use la vista diaria para editar gastos individuales.")
            except ValueError as e:
                QMessageBox.warning(self, "Dato Inválido", str(e))
            except Exception as e:
                QMessageBox.critical(self, "Error Inesperado", f"{e}")

    def delete_expense_ui(self):
        table = self.expenses_page.monthly_expenses_table; row = table.currentRow()
        if row < 0: return QMessageBox.warning(self, "Atención", "Seleccione un gasto.")
        # Obtener datos del gasto seleccionado
        month = table.item(row, 0).text()
        admin_str = table.item(row, 1).text().replace('$', '').replace(',', '')
        cleaning_str = table.item(row, 2).text().replace('$', '').replace(',', '')
        trainers_str = table.item(row, 3).text().replace('$', '').replace(',', '')

        # Confirmar eliminación
        reply = QMessageBox.question(self, "Confirmar Eliminación",
                                   f"¿Está seguro de eliminar el gasto del mes {month}?\n\nAdministración: ${admin_str}\nAseo: ${cleaning_str}\nEntrenadores: ${trainers_str}",
                                   QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                   QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Para eliminación mensual, necesitamos una implementación diferente
                # Por simplicidad, mostramos mensaje pendiente
                QMessageBox.information(self, "Funcionalidad Pendiente", "La eliminación de gastos mensuales requiere selección específica del día. Use la vista diaria para eliminar gastos individuales.")
            except Exception as e:
                QMessageBox.critical(self, "Error Inesperado", f"{e}")

    def edit_daily_expense_ui(self):
        table = self.expenses_page.daily_general_table; row = table.currentRow()
        if row < 0: return QMessageBox.warning(self, "Atención", "Seleccione un gasto diario.")
        # Obtener datos del gasto seleccionado
        time_str = table.item(row, 0).text()
        admin_str = table.item(row, 1).text().replace('$', '').replace(',', '')
        cleaning_str = table.item(row, 2).text().replace('$', '').replace(',', '')
        otros_str = table.item(row, 3).text().replace('$', '').replace(',', '')
        descripcion_otros = table.item(row, 4).text()
        trainers_str = table.item(row, 5).text().replace('$', '').replace(',', '')

        # Crear diálogo de edición
        dlg = QDialog(self); dlg.setWindowTitle("Editar Gasto Diario"); lay = QFormLayout(dlg)
        admin_edit = QLineEdit(admin_str); cleaning_edit = QLineEdit(cleaning_str); otros_edit = QLineEdit(otros_str); descripcion_edit = QLineEdit(descripcion_otros); trainers_edit = QLineEdit(trainers_str)

        lay.addRow("Administración:", admin_edit); lay.addRow("Aseo:", cleaning_edit); lay.addRow("Otros:", otros_edit); lay.addRow("Descripción Otros:", descripcion_edit); lay.addRow("Entrenadores:", trainers_edit)

        box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        box.accepted.connect(dlg.accept); box.rejected.connect(dlg.reject); lay.addRow(box)

        if dlg.exec() == QDialog.DialogCode.Accepted:
            try:
                new_admin = float(admin_edit.text())
                new_cleaning = float(cleaning_edit.text())
                new_otros = float(otros_edit.text())
                new_descripcion = descripcion_edit.text()
                new_trainers = float(trainers_edit.text())

                # Obtener la fecha seleccionada en el date picker
                selected_date = self.expenses_page.daily_expenses_date.date().toPyDate().isoformat()

                # Buscar el expense_id usando los detalles originales
                original_admin = float(admin_str)
                original_cleaning = float(cleaning_str)
                original_otros = float(otros_str)
                original_descripcion = descripcion_otros
                expense_id = expense_logic.find_expense_by_details(original_admin, original_cleaning, original_trainers, original_otros, original_descripcion, selected_date)

                if expense_id:
                    # Actualizar el gasto
                    if expense_logic.update_expense(expense_id, new_admin, new_cleaning, new_trainers, new_otros, new_descripcion):
                        QMessageBox.information(self, "Éxito", "Gasto actualizado correctamente.")
                        self.load_daily_expenses_details_ui()  # Recargar la tabla
                        self.load_monthly_expenses_ui()  # Actualizar resumen mensual
                    else:
                        QMessageBox.warning(self, "Error", "No se pudo actualizar el gasto.")
                else:
                    QMessageBox.warning(self, "Error", "No se pudo encontrar el gasto específico para editar.")
            except ValueError as e:
                QMessageBox.warning(self, "Dato Inválido", str(e))
            except Exception as e:
                QMessageBox.critical(self, "Error Inesperado", f"{e}")

    def edit_daily_trainer_payment_ui(self):
        table = self.expenses_page.daily_trainers_table; row = table.currentRow()
        if row < 0: return QMessageBox.warning(self, "Atención", "Seleccione un pago de entrenador.")
        # Obtener datos del pago seleccionado
        time_str = table.item(row, 0).text()
        trainer_name = table.item(row, 1).text()
        amount_str = table.item(row, 2).text().replace('$', '').replace(',', '')

        # Crear diálogo de edición
        dlg = QDialog(self); dlg.setWindowTitle("Editar Pago de Entrenador"); lay = QFormLayout(dlg)
        amount_edit = QLineEdit(amount_str); date_edit = QDateEdit(QDate.currentDate()); date_edit.setCalendarPopup(True)

        lay.addRow("Monto:", amount_edit); lay.addRow("Nueva Fecha:", date_edit)

        box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        box.accepted.connect(dlg.accept); box.rejected.connect(dlg.reject); lay.addRow(box)

        if dlg.exec() == QDialog.DialogCode.Accepted:
            try:
                new_amount = float(amount_edit.text())
                new_date = date_edit.date().toPyDate().isoformat()

                # Obtener la fecha original seleccionada en el date picker
                original_date = self.expenses_page.daily_expenses_date.date().toPyDate().isoformat()

                # Buscar el trainer_id usando el nombre
                from logic.trainer_logic import get_all_trainers
                trainers = get_all_trainers()
                trainer_id = None
                for t in trainers:
                    if f"{t.name} {t.lastname or ''}".strip() == trainer_name:
                        trainer_id = t.id
                        break

                if trainer_id:
                    # Actualizar el pago del entrenador
                    from logic.trainer_logic import update_trainer_payment
                    if update_trainer_payment(trainer_id, new_amount, original_date, new_date):
                        QMessageBox.information(self, "Éxito", "Pago de entrenador actualizado correctamente.")
                        self.load_daily_expenses_details_ui()  # Recargar la tabla
                        self.load_monthly_expenses_ui()  # Actualizar resumen mensual
                        self.update_trainer_payment_total_in_expenses_ui()  # Actualizar total
                    else:
                        QMessageBox.warning(self, "Error", "No se pudo actualizar el pago.")
                else:
                    QMessageBox.warning(self, "Error", "No se pudo encontrar el entrenador.")
            except ValueError as e:
                QMessageBox.warning(self, "Dato Inválido", str(e))
            except Exception as e:
                QMessageBox.critical(self, "Error Inesperado", f"{e}")

    def edit_trainer_ui(self):
        table = self.trainers_page.trainers_table; row = table.currentRow()
        if row < 0: return QMessageBox.warning(self, "Atención", "Seleccione un entrenador.")
        trainer_id = int(table.item(row, 0).text())
        current_name = table.item(row, 1).text()
        current_lastname = table.item(row, 2).text()

        # Crear diálogo de edición
        dlg = QDialog(self); dlg.setWindowTitle("Editar Entrenador"); lay = QFormLayout(dlg)
        name_edit = QLineEdit(current_name); lastname_edit = QLineEdit(current_lastname)

        lay.addRow("Nombre:", name_edit); lay.addRow("Apellido:", lastname_edit)

        box = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok | QDialogButtonBox.StandardButton.Cancel)
        box.accepted.connect(dlg.accept); box.rejected.connect(dlg.reject); lay.addRow(box)

        if dlg.exec() == QDialog.DialogCode.Accepted:
            try:
                new_name = name_edit.text().strip()
                new_lastname = lastname_edit.text().strip()
                if not new_name:
                    QMessageBox.warning(self, "Dato Inválido", "El nombre no puede estar vacío.")
                    return

                # Llamar a la lógica para actualizar
                from logic.trainer_logic import update_trainer_info
                if update_trainer_info(trainer_id, new_name, new_lastname):
                    QMessageBox.information(self, "Éxito", "Entrenador actualizado.")
                    self.load_trainers()
                else:
                    QMessageBox.warning(self, "Error", "No se pudo actualizar el entrenador.")
            except ValueError as e:
                QMessageBox.warning(self, "Dato Inválido", str(e))
            except Exception as e:
                QMessageBox.critical(self, "Error Inesperado", f"{e}")

    def delete_payment_ui(self):
        table = self.earnings_page.daily_earnings_table; row = table.currentRow()
        if row < 0: return QMessageBox.warning(self, "Atención", "Seleccione un pago.")
        # Obtener datos del pago seleccionado
        time_str = table.item(row, 0).text()
        member_name = table.item(row, 1).text()
        amount_str = table.item(row, 2).text().replace('$', '').replace(',', '')
        payment_type = table.item(row, 3).text() if table.columnCount() > 3 else 'Desconocido'

        # Confirmar eliminación
        reply = QMessageBox.question(self, "Confirmar Eliminación",
                                   f"¿Está seguro de eliminar el pago de {member_name} por ${amount_str} ({payment_type})?",
                                   QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
                                   QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            try:
                # Obtener la fecha seleccionada en el date picker
                selected_date = self.earnings_page.daily_earnings_date.date().toPyDate().isoformat()

                # Buscar el payment_id usando los detalles
                amount = float(amount_str)
                payment_id = payment_logic.find_payment_by_details(member_name, amount, selected_date, time_str)

                if payment_id:
                    # Eliminar el pago
                    if payment_logic.delete_payment(payment_id):
                        QMessageBox.information(self, "Éxito", "Pago eliminado correctamente.")
                        self.load_daily_earnings_ui()  # Recargar la tabla
                        self.update_dashboard_ui()  # Actualizar dashboard
                    else:
                        QMessageBox.warning(self, "Error", "No se pudo eliminar el pago.")
                else:
                    QMessageBox.warning(self, "Error", "No se pudo encontrar el pago específico para eliminar.")
            except ValueError as e:
                QMessageBox.warning(self, "Dato Inválido", str(e))
            except Exception as e:
                QMessageBox.critical(self, "Error Inesperado", f"{e}")

    def apply_theme(self, theme: str):
        """Aplica el tema seleccionado a toda la aplicación"""
        self.current_theme = theme
        new_style = set_theme(theme)
        self.setStyleSheet(new_style)

        # Actualizar el estado del botón de tema
        if theme == "dark":
            self.dashboard_page.theme_button.setChecked(True)
            self.dashboard_page.theme_button.setText("☀️ Cambiar a Tema Claro")
        else:
            self.dashboard_page.theme_button.setChecked(False)
            self.dashboard_page.theme_button.setText("🌙 Cambiar a Tema Oscuro")
